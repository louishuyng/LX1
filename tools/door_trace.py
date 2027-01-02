#!/usr/bin/env python3
"""Measure the static Monitor tests in a disposable copy. Never instrument the app."""
import collections
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

# The four unmoved folders have no common door yet. These are proxies.
DOORS = {
    "monitor": "on rows draw run leave held usage_row",
    "notes": "on_notes note_list draw_page_note draw_note_window run_notes stop_notes",
    "storage": "on_disk draw_storage run_disk leave_disk",
    "extensions": "in_ext ext_rows draw_ext run_extensions close_extension",
    "settings": "open_settings on_settings page_items draw_settings run_settings close_settings",
}


# Restrict the first trial to edits that cannot add a definition, a new
# call or a side effect before a probe. Constructors run outside the six doors.
DOOR_FILE = "src/monitor/monitor.blood"
BODY = re.compile(r"^(?:pub )?fn (on|rows|draw|run|leave|held|reading|passes|tag_of|usage_band|measure|usage_of)\(.*\{$")
VALUE = re.compile(r"(?<![\w.])\d+(?:\.\d+)?\b|>=?|<=?|==|!=|\b(?:true|false)\b")


def surface(text):
    """Keep every byte except simple values/comparisons in known function bodies."""
    inside = False
    lines = []
    for line in text.splitlines(keepends=True):
        if not line.startswith((" ", "\n")):
            inside = bool(BODY.fullmatch(line.rstrip("\n")))
        elif inside and '"' not in line and "//" not in line:
            line = VALUE.sub("?", line)
        lines.append(line)
    return "".join(lines)


def context(root):
    digest = hashlib.sha256()
    for folder in ("src", "app", "art", "bench", "functions", "extensions"):
        for path in sorted((root / folder).rglob("*")):
            if not path.is_file():
                continue
            name = str(path.relative_to(root))
            data = surface(path.read_text()).encode() if name == DOOR_FILE else path.read_bytes()
            digest.update(name.encode() + b"\0" + hashlib.sha256(data).digest())
    for name in ("package.blood", "package.lock"):
        digest.update((root / name).read_bytes())
    digest.update(subprocess.check_output([os.environ.get("BLOOD", "blood"), "--version"]))
    digest.update(subprocess.check_output(["sw_vers", "-buildVersion"]))
    return digest.hexdigest()


def absent(tests, root=Path("."), *, unstable=None):
    """A stable non-entry is evidence for the daily check, never a release verdict."""
    try:
        trace = json.loads((root / "build/monitor-doors.json").read_text())
        if not isinstance(trace, dict) or trace.get("context") != context(root):
            return set()
        runs = trace["runs"]
        if not isinstance(runs, list) or len(runs) < 3 or len({r["jobs"] for r in runs}) < 2:
            return set()
        names = {t["name"] for t in tests}
        if any(not isinstance(r["tests"], dict) or set(r["tests"]) != names for r in runs):
            return set()
        skip = set()
        for test in tests:
            name = test["name"]
            if test.get("process", True) and name not in trace["reviewed"]:
                continue
            rows = [r["tests"][name] for r in runs]
            if any(row["passed"] is not True or row["cached"] is not False
                   or not isinstance(row["entries"], list) or row["process"] != test["process"] for row in rows):
                continue
            if any(row["entries"] != rows[0]["entries"] for row in rows):
                if unstable is not None:
                    unstable.add(name)
                print(f"Changing doors, keep: {name}")
            elif not any(entry.startswith("DOOR:monitor:") for entry in rows[0]["entries"]):
                skip.add(name)
        return skip
    except (OSError, KeyError, ValueError, TypeError, AttributeError, subprocess.CalledProcessError):
        return set()


def prepare(root):
    for name in ("src", "app", "art", "bench", "functions", "extensions"):
        shutil.copytree(name, root / name)
    for name in ("package.blood", "package.lock"):
        shutil.copy(name, root)
    before = context(root)
    for feature, names in DOORS.items():
        seen = collections.Counter()
        def trace(match):
            name = match[1]
            if name not in names.split():
                return match[0]
            seen[name] += 1
            return match[0] + f'\n    dbg("DOOR:{feature}:{name}")'
        for path in (root / "src" / feature).glob("*.blood"):
            source = path.read_text()
            changed = re.sub(r"^(?:pub )?fn (\w+)\([^\n]*\{(?=\n)", trace, source, flags=re.M)
            if changed != source:
                path.write_text(changed)
        if seen != collections.Counter(names.split()):
            raise ValueError(f"Check {feature} entry points: {seen}")
    subprocess.run(["blood", "pkg", "fetch"], cwd=root, check=True)
    return before


def record(root, jobs):
    started = time.monotonic()
    result = subprocess.run(["blood", "test", "--all-reaching", *sorted(str(p.relative_to(root)) for p in
                             (root / "src/monitor").glob("*.blood")), "--show-output", "--json"],
                            env={**os.environ, "BLOOD_NO_VERDICT_CACHE": "1", "BLOOD_JOBS": str(jobs)},
                            cwd=root, capture_output=True, text=True)
    if not result.stdout:
        raise RuntimeError(result.stderr[:800])
    report = json.loads(result.stdout)
    rows = {}
    for test in report["choices"]:
        obs = test["observation"] or {}
        entries = sorted(set(re.findall(r"DOOR:\w+:\w+", obs.get("stderr", ""))))
        rows[test["name"]] = dict(entries=entries, tier=test["tier"], process=test["process"],
                                  passed=obs.get("stop") == "Complete", cached=test["cached"])
    out = root / f"entries-{time.time_ns()}.json"
    out.write_text(json.dumps(rows, indent=2))
    print(f"{len(rows)} tests in {time.monotonic() - started:.1f} s. {out}")
    for feature in DOORS:
        counts = collections.Counter(e for row in rows.values() for e in row["entries"] if e.startswith(f"DOOR:{feature}:"))
        print(feature, sum(any(e in counts for e in row["entries"]) for row in rows.values()), dict(counts))
    if result.returncode or not report["ok"] or not any("DOOR:monitor:draw" in row["entries"] for row in rows.values()):
        print([name for name, row in rows.items() if not row["passed"]][:12])
        print(str(report["refusals"])[:800])
        raise SystemExit("Incomplete measurements. Do not use for selection.")
    return {"jobs": jobs, "tests": rows}


def save(root, before, runs, reviewed=()):
    if before != context(Path(".")):
        raise SystemExit("Sources changed during the measurement")
    profile = {"context": before, "runs": runs, "reviewed": sorted(reviewed)}
    path = root / "profile.json"
    path.write_text(json.dumps(profile))
    path.replace("build/monitor-doors.json")


if __name__ == "__main__":
    Path("build").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir="build", prefix="doors-") as tmp:
        root = Path(tmp).resolve()
        before = prepare(root)
        runs = [record(root, jobs) for jobs in (4, 2, 4)]
        # Child processes cannot report through the parent's stderr.
        save(root, before, runs)
        print("Saved build/monitor-doors.json. Keep process tests until their launch sites are reviewed.")
