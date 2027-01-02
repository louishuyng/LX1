#!/usr/bin/env python3
"""Checks one feature: its own tests, those that call it directly and the rules of every screen.

Use `make check-feature id=notes` only while editing. The proximity heuristic missed 10 of 21 real Monitor entries.
Before every handoff use `make check-feature` without an id. The candidate and CI run `make check`.
Blood gives each test a hash of all code it can reach. A test whose hash passed before is not run again, in any
worktree. A change outside the feature widens the run to every test that reaches it.
"""
import ctypes
import datetime
import fcntl
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

JOBS = os.environ.get("BLOOD_JOBS", "4")
# The compiler alone takes 3.3 GB for this app, and 5.3 GB with every test.
MOST_MEMORY = int(os.environ.get("LX1_MOST_MEMORY", "6144"))
BLOOD = os.environ.get("BLOOD", "blood")
PROVEN = Path(f"/private/tmp/muoi-check-{os.getuid()}")
KEPT_DAYS = 7
# One heavy run at a time on this Mac, the same file that `lockf` takes, and one light run beside it.
HEAVY = "/private/tmp/muoi-heavy.lock"
LIGHT = "/private/tmp/muoi-check.lock"
MOST_LIGHT = 200
# All tests in one run took over 6 GB. A group also keeps what passed when a later one is stopped.
AT_ONCE = 350
SHARED = {"look", "text", "system", "panel"}
# What holds for every screen, so for the screen of this feature too.
CONTRACTS = {f"src/panel/{name}.blood" for name in (
    "leave_tests", "footer_tests", "list_keys_tests", "nested_keys_tests", "window_keys_tests")} | {"src/outside_tests.blood"}
NATIVE = {
    "check-translate": ["tools/test-translate-cancel.py"],
    "check-uninstall": ["tools/test-uninstall.py"],
    "check-storage": ["tools/test-storage.py"],
    "check-entitlements": ["tools/test-entitlements.py"],
    "check-windows": ["tools/panel-focus.m", "tools/test-notify.m"],
    "check-system": [f"tools/test-{name}.m" for name in ("awake", "wireless", "lx1-sound", "lx1-desktop", "eject", "logo", "paper", "sampler", "sharp-sides", "source-keys")],
}

system = ctypes.CDLL(None)


class Usage(ctypes.Structure):
    """rusage_info_v2"""
    _fields_ = [("uuid", ctypes.c_uint8 * 16)] + [(name, ctypes.c_uint64) for name in (
        "user system idle_wakes wakes pageins wired resident footprint start exit child_user child_system "
        "child_idle_wakes child_wakes child_pageins child_elapsed read written").split()]


class Stop(Exception):
    """Ends the run with a message and a code: 1 for a failure, 2 when nothing could be checked."""
    def __init__(self, words, code=1):
        super().__init__(words)
        self.code = code


def family(pid):
    """The process and all that it started."""
    out, todo = [], [pid]
    while todo:
        out.append(todo.pop())
        children = (ctypes.c_int * 4096)()
        todo += children[:max(system.proc_listchildpids(out[-1], children, ctypes.sizeof(children)), 0)]
    return out


def footprint(pids):
    total = 0
    for pid in pids:
        usage = Usage()
        if system.proc_pid_rusage(pid, 2, ctypes.byref(usage)) == 0:
            total += usage.footprint
    return total // 2**20


def end(pids):
    for pid in pids:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


class Limits:
    """Runs programs with a cap on jobs and memory, and remembers the most they took."""
    def __init__(self, most=MOST_MEMORY):
        self.most, self.peak = most, 0

    def run(self, *command):
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            child = subprocess.Popen(command, stdout=out, stderr=err, start_new_session=True, env={**os.environ, "BLOOD_JOBS": JOBS})
            try:
                while True:
                    pids = family(child.pid)
                    held = footprint(pids)
                    self.peak = max(self.peak, held)
                    if held > self.most:
                        raise Stop(f"Stopped: {command[0]} took {held} MB, and {self.most} MB is the most. Set LX1_MOST_MEMORY to allow more.", 2)
                    try:
                        child.wait(0.1)
                        break
                    except subprocess.TimeoutExpired:
                        pass
            finally:
                if child.returncode is None:
                    end(family(child.pid))
                    child.wait()
            out.seek(0), err.seek(0)
            return child.returncode, out.read().decode(errors="replace"), err.read().decode(errors="replace")

    def must(self, *command):
        code, out, err = self.run(*command)
        if code:
            raise Stop(f"{out}{err}\n{' '.join(command)} failed")
        return out

    def blood(self, *args):
        code, out, err = self.run(BLOOD, "test", *args, "--json")
        try:
            return json.loads(out)
        except ValueError:
            raise Stop(f"{out}{err}\nblood test failed with {code}") from None


def git(*args, ends="\0"):
    done = subprocess.run(["git", *args], capture_output=True, text=True)
    return done.stdout.split(ends)[:-1] if done.returncode == 0 else None


def changed_files():
    """What differs from main, committed or not, or None when main is not known."""
    base = git("merge-base", "HEAD", "origin/main", ends="\n")
    changed = git("diff", "--name-only", "--no-renames", "-z", base[0]) if base else None
    return None if changed is None else set(changed) | set(git("ls-files", "--others", "--exclude-standard", "-z") or [])


def digest(paths):
    out = hashlib.sha256()
    for path in sorted(paths):
        out.update(f"{path}\0".encode() + hashlib.sha256(Path(path).read_bytes()).digest())
    return out.hexdigest()


def tests_in(sources):
    """The file of each test, by the name that Blood gives it."""
    out = {}
    for path, text in sources.items():
        space = re.search(r"^namespace ([\w.]+)", text, re.M)
        for name in re.findall(r'^(?:@\w+\([^)]*\)\s*)*test "((?:[^"\\]|\\.)*)"', text, re.M):
            out[f"{space[1] if space else 'lx1'}.{name.replace('$$', '$').replace(chr(92) + chr(34), chr(34))}"] = path
    return out


def read_by_tests(sources):
    """The files outside src/ that the code names, such as app/emoji.tsv. No hash of Blood covers them."""
    names = {name for text in sources.values() for name in re.findall(r'"((?:app|art|bench|extensions|functions)/[^"$]*)', text)}
    files = git("ls-files", "--cached", "--others", "--exclude-standard", "-z", "app", "art", "bench", "extensions", "functions") or []
    return {f for f in files if any(f.startswith(name) for name in names) and Path(f).is_file()} | {"package.blood", "package.lock"}


def folder(path):
    return path.split("/")[1] if path.count("/") > 1 else path


def digests():
    """One digest for each folder of src/."""
    paths = [str(p) for p in Path("src").rglob("*.blood")]
    return {name: digest(p for p in paths if folder(p) == name) for name in {folder(p) for p in paths}}


class Ledger:
    """What passed on this Mac, for one compiler, one macOS and one set of files that tests read."""
    def __init__(self, world, place=PROVEN):
        self.place = place
        place.mkdir(mode=0o700, exist_ok=True)
        about = place.lstat()
        if place.is_symlink() or about.st_uid != os.getuid() or about.st_mode & 0o077:
            raise Stop(f"{place} is not a folder that only you can open. Move it away.", 2)
        today = datetime.date.today()
        self.file = place / f"{world[:24]}-{today.isoformat()}.txt"
        self.lines = set()
        for file in place.glob("*.txt"):
            day = datetime.date.fromisoformat(file.stem[-10:])
            if (today - day).days >= KEPT_DAYS:
                file.unlink(missing_ok=True)
            elif file.name.startswith(world[:24]):
                self.lines.update(file.read_text().splitlines())

    def add(self, lines):
        self.lines.update(lines)
        with self.file.open("a") as out:
            out.write("".join(f"{line}\n" for line in lines))

    def knows_around(self, own, folders):
        """Whether all tests passed with these files around the feature, whatever the feature itself was."""
        now = {k: v for k, v in folders.items() if k not in own}
        return any({k: v for k, v in json.loads(line[5:]).items() if k not in own} == now for line in self.lines if line.startswith("tree "))


def line_of(test):
    return f"{test['cone']} {test['name']}"


def holds_lock():
    """Whether this runs inside `lockf` already, as in `lockf … make check-feature`."""
    pid = os.getppid()
    while pid > 1:
        name = ctypes.create_string_buffer(64)
        system.proc_name(pid, name, 64)
        if name.value == b"lockf":
            return True
        about = (ctypes.c_uint32 * 64)()
        # PROC_PIDT_SHORTBSDINFO: the process, then its parent.
        if system.proc_pidinfo(pid, 13, 0, about, ctypes.sizeof(about)) <= 0:
            return False
        pid = about[1]
    return False


def take(path):
    """Waits for the lock. macOS lets go of it when this process ends, however it ends."""
    lock = os.open(path, os.O_RDWR | os.O_CREAT, 0o666)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print(f"Waiting: a different check runs on this Mac ({path})", flush=True)
        fcntl.flock(lock, fcntl.LOCK_EX)
    return lock


def native_checks(changed):
    """The checks of app/ that a changed file needs, each with its files, and the changed code no check names."""
    parts = {p.name: p for p in Path("app").iterdir() if p.suffix in (".m", ".h", ".swift", ".plist", ".c")}
    def named(path):
        return {n for n in re.findall(r"[\w-]+\.(?:m|h|swift|plist|c)\b", path.read_text(errors="replace")) if n in parts}
    needed, covered = {}, set()
    for target, tests in NATIVE.items():
        names, todo = set(), [n for t in tests for n in named(Path(t))]
        while todo:
            name = todo.pop()
            if name not in names:
                names.add(name)
                todo += named(parts[name])
        files = {str(parts[n]) for n in names} | set(tests)
        covered |= files
        if files & changed:
            needed[target] = files
    return needed, sorted(f for f in changed if f.startswith("app/") and Path(f).name in parts and f not in covered)


def choose(tests, files, own, wide, ledger):
    """The tests to run, why, and how many more reach the change."""
    def mine(t): return folder(files.get(t["name"], "")) in own
    groups = {"of its own": [], "that call it directly": [], "for every screen": [], "further away": []}
    for t in tests:
        path = files.get(t["name"])
        groups["of its own" if mine(t) else "for every screen" if path in CONTRACTS or path is None
               else "that call it directly" if t["depth"] <= 1 else "further away"].append(t)
    far = [] if wide else groups.pop("further away")
    picked = tests if wide else [t for group in groups.values() for t in group]
    return ([t for t in picked if line_of(t) not in ledger.lines], picked, {k: len(v) for k, v in groups.items()},
            sum(line_of(t) not in ledger.lines for t in far))


def check(own, limits):
    sources = {str(p): p.read_text() for p in Path("src").rglob("*.blood")}
    unknown = own - {folder(p) for p in sources}
    if unknown:
        raise Stop(f"There is no src/{sorted(unknown)[0]}. Add id=notes, or a different folder of src/.", 2)
    inputs = read_by_tests(sources)
    changed = changed_files()
    compiler = limits.must(BLOOD, "--version")
    macos = subprocess.run(["sw_vers", "-buildVersion"], capture_output=True, text=True).stdout
    ledger = Ledger(hashlib.sha256(f"{compiler}{macos}{digest(inputs)}".encode()).hexdigest())
    folders = digests()

    # Main passed its checks. So did a tree whose files around this feature are the same as now.
    around = sorted(f for f in changed or () if f in inputs or f.startswith("src/") and folder(f) not in own)
    wide = not own or bool(own & SHARED) or (changed is None or bool(around)) and not ledger.knows_around(own, folders)
    if own and wide:
        why = "main is not known here" if changed is None else f"{', '.join((around or sorted(own & SHARED))[:6])}{' and more' if len(around) > 6 else ''} changed"
        print(f"Wider than {', '.join(sorted(own))}: {why}, and each feature can depend on that.", flush=True)
    light = take(LIGHT)
    # The tree that is checked can be older than this tool.
    def make(target): limits.must("make", "-f", str(Path(__file__).resolve().parents[1] / "Makefile"), target, f"BLOOD={BLOOD}")

    print("Types and ownership", flush=True)
    limits.must(BLOOD, "check", "--all-errors", ".")
    print("Rules", flush=True)
    make("rules")
    needed, bare = native_checks(changed or set())
    for target, paths in needed.items():
        line = f"{digest(paths)} {target}"
        if line not in ledger.lines:
            print(target, flush=True)
            make(target)
            ledger.add([line])
    for path in bare:
        print(f"No check here reads {path}. `make app` compiles it.")
    if "update" in own or any(f.startswith(("proofs/", "src/update/")) for f in changed or ()):
        print("Proof of the update", flush=True)
        make("proofs")

    files = tests_in(sources)
    scope = ["."] if wide else ["--all-reaching", *(p for p in sources if folder(p) in own)]
    listed = limits.blood("--list", *scope)
    if not listed["ok"] or not listed["choices"]:
        raise Stop("\n".join(r["why"] for r in listed["refusals"]) or "Blood listed no tests", 2)
    tests = listed["choices"]
    unstable = set()
    monitor = not wide and own == {"monitor"}
    if monitor:
        import door_trace
        absent = door_trace.absent(tests, unstable=unstable)
        # Include every local test even when it calls only a private helper.
        tests = [t for t in tests if t["name"] not in absent or t["name"] not in files
                 or folder(files[t["name"]]) == "monitor"]
        print(f"Monitor: {len(tests)} of {len(listed['choices'])} in reach. "
              f"{'Stable non-entries omitted for this daily check.' if absent else 'No matching trace. Using static reach.'}")
    run, picked, groups, far = choose(tests, files, own, wide or monitor, ledger)
    if unstable:
        run = [t for t in picked if t["name"] in unstable or line_of(t) not in ledger.lines]
    about = "all tests" if wide else ", ".join(f"{n} {words}" for words, n in groups.items())
    print(f"{len(picked)} tests: {about}. {len(picked) - len(run)} of them passed before with the same code.", flush=True)
    failed, same = [], True
    if run:
        if len(run) > MOST_LIGHT and not holds_lock():
            # Let go of the light one first, or every small check waits for this big one.
            os.close(light)
            take(HEAVY)
        hashes = {t["name"]: t for t in run}
        for start in range(0, len(run), AT_ONCE):
            names = [t["name"] for t in run[start:start + AT_ONCE]]
            done = limits.blood(".", "--exact", *(a for name in names for a in ("-k", name)))
            good = [t for t in done["choices"] if (t["observation"] or {}).get("stop") == "Complete"]
            bad = [t for t in done["choices"] if t not in good]
            if {t["name"] for t in done["choices"]} != set(names) or done["ok"] != (not bad):
                raise Stop("\n".join(r["why"] for r in done["refusals"]) or "Blood did not run every test it was asked for", 2)
            failed += bad
            # The run hashes a test in a way of its own, so what counts is the hash in the list, for the same code.
            same = same and done["evaluated"] == listed["evaluated"]
            if same:
                ledger.add([line_of(hashes[t["name"]]) for t in good])
            if len(run) > AT_ONCE:
                print(f"{start + len(names)} of {len(run)}", flush=True)
        for t in failed:
            seen = t["observation"] or {}
            print(f"\n✗ {t['name']}\n  {files.get(t['name'])}\n{seen.get('detail', t['refusal'])}{seen.get('stdout', '')}{seen.get('stderr', '')}  {seen.get('rerun', '')}")
    if failed:
        boxed = " This shell is sandboxed, where tests of the clipboard, icons and windows always fail: run it outside." if system.sandbox_check(os.getpid(), None, 0) else ""
        raise Stop(f"{len(failed)} of {len(run)} tests failed.{boxed}")
    # A file saved during the run was perhaps not in it.
    if wide and same and folders == digests():
        ledger.add(["tree " + json.dumps(folders, sort_keys=True)])
    tree = f"head {listed['evaluated']}"
    if not run and tree not in ledger.lines:
        print("No test reaches what changed since the last run. Try it by hand, or add a test.")
    if same:
        ledger.add([tree])
    print(f"Passed: ran {len(run)} tests.{'' if same else ' A file was saved meanwhile, so the next run starts over.'}")
    if far:
        print(f"Not run: {far} tests that reach this code by a longer way. `make check-feature` without an id runs them.")


def main():
    os.chdir((git("rev-parse", "--show-toplevel", ends="\n") or ["."])[0])
    own = {name for name in (sys.argv[1] if len(sys.argv) > 1 else "").split(",") if name}
    limits, started, code = Limits(), time.time(), 0
    try:
        check(own, limits)
    except Stop as stop:
        print(stop, file=sys.stderr)
        code = stop.code
    print(f"{time.time() - started:.0f} s with the wait, at most {limits.peak} MB and {JOBS} jobs")
    return code


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    sys.exit(main())
