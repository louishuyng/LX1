#!/usr/bin/env python3
"""What LX1 costs while nobody looks at it: CPU, memory and its highest memory.

Starts a copy of the app with a bundle id, a home and settings of its own, so nothing of the user is read or
changed. It gives it large pictures to list, opens and closes a floating note with a shortcut, and measures each
rest. The terminal needs the Accessibility permission to press that shortcut.
"""
import argparse
import ctypes
import json
import os
import plistlib
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

ID = "sh.lx1.app.trial"
MIB = 1024 * 1024
# One core is 100. A number is raised only with the maintainer's yes, as in bench/budget.txt.
MOST_CPU = 1.0
MOST_LAUNCHER_CPU = 0.5
MOST_LAUNCHER_WAKES = 15
MOST_MEMORY = 64
# The highest while hidden, which is what reading the pictures costs.
MOST_PEAK = 64
# The highest once a window has drawn. Most of it is graphics memory that macOS takes back after two seconds.
MOST_DRAWN = 300
PICTURES = 12
# What opening and leaving every screen may add once the first rounds have warmed up macOS's own caches.
MOST_GROWTH = 8
# macOS keeps freed blocks for the next use, and what it keeps levels off only after some twenty rounds.
WARM_ROUNDS = 25
# With every screen, a note and the settings opened many times. 121 and 132 MiB were measured after 45 rounds.
MOST_VISITED = 140
ROUNDS = 20
# The screens with the digit of their shortcut and its key code. Improve and Translate read the app in front.
SCREENS = (("monitor", 1, 18), ("clipboard", 2, 19), ("ask", 3, 20), ("links", 4, 21), ("extensions", 5, 23),
           ("functions", 6, 22), ("snippets", 7, 26), ("emoji", 8, 28))
# The app lets go of a hidden note window after ten seconds.
NOTE_REST = 13
# No shortcut at all, so that a key of the person at this Mac never reaches the trial. Translate goes off for its ⌥T.
QUIET_KEYS = "(" + ",".join(f'"{name}=none"' for name in ("monitor", "force-quit", "clipboard", "google", "improve", "links", "ask", "ask-this", "notes",
                            "extensions", "functions", "files-all", "snippets", "emoji")) + ")"
# The Mask with its room is at most 110 points, and a note or the launcher at least 220.
MASK_SIDE = 160

system = ctypes.CDLL(None)
graphics = ctypes.CDLL("/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices")
graphics.CGEventCreateKeyboardEvent.restype = ctypes.c_void_p
graphics.CGEventCreateKeyboardEvent.argtypes = [ctypes.c_void_p, ctypes.c_uint16, ctypes.c_bool]
graphics.CGEventSetFlags.argtypes = [ctypes.c_void_p, ctypes.c_uint64]
graphics.CGEventPost.argtypes = [ctypes.c_uint32, ctypes.c_void_p]
graphics.CGEventPostToPid.argtypes = [ctypes.c_int32, ctypes.c_void_p]


class Usage(ctypes.Structure):
    """rusage_info_v4"""
    _fields_ = [("uuid", ctypes.c_uint8 * 16)] + [(name, ctypes.c_uint64) for name in (
        "user system idle_wakes wakes pageins wired resident footprint start exit child_user child_system "
        "child_idle_wakes child_wakes child_pageins child_elapsed read written qos_default qos_maintenance "
        "qos_background qos_utility qos_legacy qos_initiated qos_interactive billed_system serviced_system "
        "logical_writes peak instructions cycles billed_energy serviced_energy interval_peak runnable").split()]


class Timebase(ctypes.Structure):
    _fields_ = [("numer", ctypes.c_uint32), ("denom", ctypes.c_uint32)]


def usage(pid):
    out = Usage()
    if system.proc_pid_rusage(pid, 4, ctypes.byref(out)) != 0:
        raise RuntimeError("LX1 is not running any more")
    return out


def worker_cpu(pid, workers):
    """CPU in ns of each thread, by the name that main.blood gives the worker, such as `lx1.notes`. The rest of a feature runs in `main`."""
    ids = (ctypes.c_uint64 * 512)()
    size = system.proc_pidinfo(pid, 6, ctypes.c_uint64(0), ids, ctypes.sizeof(ids))  # PROC_PIDLISTTHREADIDS
    if size <= 0:
        raise RuntimeError("macOS gave no threads")
    found = {}
    for n in range(size // 8):
        info = ctypes.create_string_buffer(112)
        if system.proc_pidinfo(pid, 5, ctypes.c_uint64(ids[n]), info, 112) != 112:  # PROC_PIDTHREADINFO
            continue
        name = info.raw[48:112].split(b"\0")[0].decode(errors="replace")
        name = name.partition(".")[2]
        name = name if name in workers else "shared"
        found[name] = found.get(name, 0) + sum(struct.unpack("QQ", info.raw[:16]))
    return found


def check_workers(pid, seconds):
    """Hidden CPU of each feature's workers against bench/workers.txt. `shared`: the main loop, macOS and helper threads."""
    most = {}
    for line in Path(__file__).parent.parent.joinpath("bench/workers.txt").read_text().splitlines():
        fields = line.partition("#")[0].split()
        if fields:
            most[fields[0]] = float(fields[1])
    first, began = worker_cpu(pid, most), time.monotonic()
    time.sleep(seconds)
    last, took = worker_cpu(pid, most), time.monotonic() - began
    ok = first.keys() == last.keys() == most.keys()
    if not ok:
        print(f"The workers and bench/workers.txt differ: {sorted(last.keys() ^ most.keys())}")
    for name in sorted(last):
        cpu = 100 * (last[name] - first.get(name, 0)) / 1e9 / took
        print(f"worker {name:<12} CPU {cpu:7.4f}%   most {most.get(name, 'missing')}")
        ok = ok and cpu <= most[name]
    return ok


def rest(pid, name, seconds):
    base = Timebase()
    system.mach_timebase_info(ctypes.byref(base))
    first, began = usage(pid), time.monotonic()
    time.sleep(seconds)
    last, took = usage(pid), time.monotonic() - began
    ns = (last.user + last.system - first.user - first.system) * base.numer / base.denom
    cpu = 100 * ns / 1e9 / took
    wakes = (last.wakes - first.wakes) / took
    print(f"{name:<34} CPU {cpu:5.2f}%   memory {last.footprint / MIB:5.1f} MiB   highest {last.peak / MIB:5.1f} MiB   interrupt wakes/s {wakes:5.1f}")
    return cpu, last.footprint / MIB, last.peak / MIB, wakes


def press_shortcut(code=25):
    """⌃⌥⇧⌘ and a digit, 9 unless another is given"""
    for down in (True, False):
        key = graphics.CGEventCreateKeyboardEvent(None, code, down)
        graphics.CGEventSetFlags(key, 0x1E0000)
        graphics.CGEventPost(0, key)
        time.sleep(0.03)


def press_command(pid, code):
    """⌘ and a key, for the trial copy alone"""
    for down in (True, False):
        key = graphics.CGEventCreateKeyboardEvent(None, code, down)
        graphics.CGEventSetFlags(key, 0x100000)
        graphics.CGEventPostToPid(pid, key)
        time.sleep(0.03)


def turn(app, press, shown, name, window="launcher"):
    """Presses until `window` is the only one there, or gone too. `name`: what it shows. A click in a different app
    closes the launcher, so a press that a person working on this Mac got between is repeated."""
    level = 0 if window == "settings" else 3
    want = [window] if shown else []
    for _ in range(3):
        if on_screen(app.pid, level) == want:
            return
        press()
        for _ in range(60):
            time.sleep(0.05)
            if on_screen(app.pid, level) == want:
                time.sleep(0.25)
                return
    raise RuntimeError(f"{name} did not {'open' if shown else 'close'}, {on_screen(app.pid, level)} is there. May this terminal control the Mac (Accessibility)?")


def visit_screens(app, rounds):
    """Opens and leaves every screen, a floating note and the settings, `rounds` times."""
    def settings():
        turn(app, lambda: app.send_signal(signal.SIGUSR1), 1, "launcher")
        press_command(app.pid, 43)

    for _ in range(rounds):
        for name, _, code in SCREENS + (("note", 9, 25),):
            for shown in (1, 0):
                turn(app, lambda: press_shortcut(code), shown, name, "note" if name == "note" else "launcher")
        turn(app, settings, 1, "settings", "settings")
        time.sleep(0.5)
        turn(app, lambda: press_command(app.pid, 13), 0, "settings", "settings")


def trial_windows(pid, level=3):
    """The windows of this process as (number, what it is, on screen): panels float at level 3, the settings are at 0.

    Titles need the Screen Recording permission, so the rest tells them apart. The window of the launcher is made
    first and stays, and every later large one is a note. The Mask is small and lies over the corner of the launcher.
    macOS adds a small one of its own, a TUINSWindow that shows the input language beside the text cursor."""
    foundation = ctypes.CDLL("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
    foundation.CFArrayGetCount.argtypes = [ctypes.c_void_p]
    foundation.CFArrayGetValueAtIndex.restype = ctypes.c_void_p
    foundation.CFArrayGetValueAtIndex.argtypes = [ctypes.c_void_p, ctypes.c_long]
    foundation.CFDictionaryGetValue.restype = ctypes.c_void_p
    foundation.CFDictionaryGetValue.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    foundation.CFNumberGetValue.argtypes = [ctypes.c_void_p, ctypes.c_long, ctypes.c_void_p]
    foundation.CFRelease.argtypes = [ctypes.c_void_p]
    graphics.CGWindowListCopyWindowInfo.restype = ctypes.c_void_p
    graphics.CGRectMakeWithDictionaryRepresentation.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    owner, layer, number, bounds = (ctypes.c_void_p.in_dll(graphics, f"kCGWindow{name}")
                                    for name in ("OwnerPID", "Layer", "Number", "Bounds"))

    def find(option):
        """The number and the frame of each."""
        windows = graphics.CGWindowListCopyWindowInfo(option, 0)
        found = {}
        for i in range(foundation.CFArrayGetCount(windows)):
            window = foundation.CFArrayGetValueAtIndex(windows, i)
            values = []
            for key in (owner, layer, number):
                value = ctypes.c_int32(-1)
                held = foundation.CFDictionaryGetValue(window, key)
                if held:
                    foundation.CFNumberGetValue(held, 3, ctypes.byref(value))
                values.append(value.value)
            if values[:2] == [pid, level]:
                frame = (ctypes.c_double * 4)()
                graphics.CGRectMakeWithDictionaryRepresentation(foundation.CFDictionaryGetValue(window, bounds), frame)
                found[values[2]] = tuple(frame)
        foundation.CFRelease(windows)
        return found

    made, shown = find(0), find(1)
    made.update(shown)
    large = sorted(n for n, frame in made.items() if max(frame[2:]) > MASK_SIDE)

    def kind(n):
        if n not in large:
            x, y, w, h = made[n]
            left, top = made[large[0]][:2] if large else (0, 0)
            return "mask" if large and x < left < x + w and y < top < y + h else "macOS"
        return "settings" if level == 0 else "launcher" if n == large[0] else "note"

    return [(n, kind(n), n in shown) for n in sorted(made)]


def on_screen(pid, level=3):
    """What is there, sorted. The Mask counts as a part of the launcher, and is told when it is there alone or twice."""
    there = sorted(kind for _, kind, shown in trial_windows(pid, level) if shown and kind != "macOS")
    if there.count("launcher") == 1 and there.count("mask") == 1:
        there.remove("mask")
    return there


def check_mask(pid, place):
    """Neither logo placement may leave a detached window."""
    masks = sum(kind == "mask" for _, kind, _ in trial_windows(pid))
    if masks:
        raise RuntimeError(f"{masks} windows of the Mask are there with the logo set to {place}")


def picture(seed, width=6016, height=3384):
    """A PNG as large as the screenshot of a 6K display."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    row = b"\0" + bytes((x * seed) % 251 for x in range(width * 4))
    head = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(row * height, 1)) + chunk(b"IEND", b"")


def seed_pictures(folder):
    folder.mkdir(parents=True)
    folder.chmod(0o700)
    rows = []
    for i in range(1, PICTURES + 1):
        data = picture(i)
        (folder / f"clip-{i}.png").write_bytes(data)
        rows.append({"id": i, "kind": "Image", "title": "Invented", "head": "", "bytes": len(data), "width": 6016,
                     "height": 3384, "from": "", "at": int(time.time()) - i, "pinned": False})
    (folder / "index.json").write_text(json.dumps({"version": 1, "list": rows}))


def copy_app(app, root):
    copy = root / "LX1.app"
    shutil.copytree(app, copy, symlinks=True)
    info = copy / "Contents/Info.plist"
    values = plistlib.loads(info.read_bytes())
    values["CFBundleIdentifier"] = ID
    info.write_bytes(plistlib.dumps(values))
    subprocess.run(["codesign", "--force", "--deep", "--sign", "-", str(copy)], check=True, capture_output=True)
    return copy / "Contents/MacOS/LX1"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", nargs="?", default="build/LX1.app", type=Path)
    parser.add_argument("--screens", action="store_true", help="open and leave every screen, and measure what stays")
    parser.add_argument("--workers", action="store_true", help="only the CPU of each hidden worker, with no window and no shortcut. --screens opens every screen twice first")
    parser.add_argument("--no-note", action="store_true", help="press no shortcut")
    parser.add_argument("--no-history", action="store_true", help="measure idle Translate without clipboard history")
    parser.add_argument("--logo", default="in bar", choices=("in bar", "hidden"), help="where the logo is")
    args = parser.parse_args()
    quiet = args.workers and not args.screens
    # A separately supplied app may not match the sources in this checkout.
    if args.screens and not args.workers and args.app == Path("build/LX1.app"):
        result = subprocess.run([sys.executable, str(Path(__file__).with_name("rest-features.py"))])
        if result.returncode:
            return result.returncode
    root = Path(tempfile.mkdtemp(prefix="lx1-rest-"))
    app = None
    try:
        program = copy_app(args.app, root)
        home = root / "home"
        clips = home / "Library/Application Support/sh.lx1.app/clipboard"
        if not args.no_history:
            seed_pictures(clips)
        env = dict(PATH="/usr/bin:/bin", HOME=str(home), CFFIXED_USER_HOME=str(home), TMPDIR=str(root) + "/")
        app = subprocess.Popen([
            str(program), "trial", "0", "hide", "-start", "(over)", "-clipboard", '("keep=off")' if args.no_history else '("keep=on")',
            # Exercise startup with the separate tab counts saved by 1.5.1.
            "-tabs", '("google=5","ask=2")',
            "-keys", "(" + ",".join(f'"{name}=ctrl+opt+shift+cmd+{digit}"' for name, digit, _ in (("notes", 9, 25),) + SCREENS) + ',"leader=ctrl+opt+shift+cmd+")' if not quiet else QUIET_KEYS,
            "-choices", '("notes-as=1","sound=0","files-asked=1")', "-features", '("files=off","translate=off")' if quiet else '("files=off")',
            "-lookPlus", f'("schema=1","mascot-place={args.logo}")',
        ], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not args.no_history:
            for _ in range(300):
                if len(list(clips.glob("clip-*.rgb"))) == PICTURES:
                    break
                time.sleep(0.1)
            else:
                raise RuntimeError(f"LX1 made {len(list(clips.glob('clip-*.rgb')))} of {PICTURES} small pictures")
        time.sleep(3)
        if args.workers:
            if args.screens:
                visit_screens(app, 2)
                time.sleep(NOTE_REST)
            time.sleep(5)
            return 0 if check_workers(app.pid, 20) else 1
        if args.screens:
            visit_screens(app, WARM_ROUNDS)
            check_mask(app.pid, args.logo)
            time.sleep(NOTE_REST)
            before = rest(app.pid, f"after {WARM_ROUNDS} rounds of every screen", 5)[1]
            visit_screens(app, ROUNDS)
            time.sleep(NOTE_REST)
            after = rest(app.pid, f"after {ROUNDS} more", 5)[1]
            ok = check_workers(app.pid, 20) and after - before <= MOST_GROWTH and after <= MOST_VISITED
            print(f"{'ok' if ok else 'TOO MUCH'}: {after - before:+.1f} MiB in {ROUNDS} rounds of {len(SCREENS) + 2} screens, at most {MOST_GROWTH}, and at most {MOST_VISITED} MiB hidden")
            return 0 if ok else 1
        rests = [rest(app.pid, "at rest, history off" if args.no_history else f"at rest, {PICTURES} large pictures", 5)]
        if not args.no_note:
            press_shortcut()
            time.sleep(1)
            if on_screen(app.pid) != ["note"]:
                raise RuntimeError("The note did not open. May this terminal control the Mac (Accessibility)?")
            rest(app.pid, "a floating note is open", 3)
            press_shortcut()
            time.sleep(NOTE_REST)
            made = sum(kind == "note" for _, kind, _ in trial_windows(app.pid))
            if on_screen(app.pid):
                raise RuntimeError("The note did not close")
            rests.append(rest(app.pid, f"{NOTE_REST} s after it closed", 5))
            if made:
                print(f"{made} hidden note window is left")
        cpu, memory = (max(r[i] for r in rests) for i in range(2))
        ok = cpu <= MOST_CPU and memory <= MOST_MEMORY and rests[0][2] <= MOST_PEAK and rests[-1][2] <= MOST_DRAWN
        app.send_signal(signal.SIGUSR1)
        time.sleep(3)
        if on_screen(app.pid) != ["launcher"]:
            raise RuntimeError(f"The launcher did not open, {on_screen(app.pid)} is there")
        check_mask(app.pid, args.logo)
        cpu, _, peak, wakes = rest(app.pid, "idle launcher, empty folders", 5)
        if on_screen(app.pid) != ["launcher"]:
            raise RuntimeError("The launcher closed during the sample")
        ok = ok and cpu <= MOST_LAUNCHER_CPU and wakes <= MOST_LAUNCHER_WAKES and peak <= MOST_DRAWN
        print(f"{'ok' if ok else 'TOO MUCH'}: hidden ≤ {MOST_CPU}% CPU and {MOST_MEMORY} MiB, peak ≤ {MOST_PEAK} MiB hidden and {MOST_DRAWN} MiB drawn")
        print(f"Idle launcher: ≤ {MOST_LAUNCHER_CPU}% CPU and {MOST_LAUNCHER_WAKES} interrupt wakes/s")
        return 0 if ok else 1
    finally:
        if app:
            app.terminate()
            try:
                app.wait(5)
            except subprocess.TimeoutExpired:
                app.kill()
        subprocess.run(["defaults", "delete", ID], capture_output=True)
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
