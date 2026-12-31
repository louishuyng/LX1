"""Run the patched app with a private profile and synthetic panel messages."""
import argparse
import csv
import shutil
import statistics
import subprocess
import tempfile
from pathlib import Path

MIB = 1024 * 1024


def trial(root, solid, compact, monitor):
    name = ("Solid" if solid else "Glass") + (" Compact" if compact else " Full")
    home = root / name
    home.mkdir()
    app = root / "build/Muoi.app/Contents/MacOS/Muoi"
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), CFFIXED_USER_HOME=str(home),
               TMPDIR=str(home) + "/", COMPACT=str(compact), SOLID=str(solid), TRIAL_COUNT="180",
               MONITOR_TRIAL=str(int(monitor)), FOCUS_TRIAL=str(int(args.monitor_focus)),
               SPACE_TRIAL=str(int(args.spaces)))
    if monitor:
        print(name, "Carbon with focus transfers" if args.monitor_focus else "Carbon launcher only")
    if args.spaces:
        print("Two-minute manual Spaces trial. Wait for the launcher shortcut confirmation.", flush=True)
    keys = ['"leader=ctrl+opt+shift+cmd+"']
    if args.spaces:
        keys.append('"open=ctrl+opt+shift+cmd+9"')
    if monitor:
        keys.append('"monitor=opt+m"')
    result = subprocess.run(
        ["/bin/sh", "-c", 'export TRIAL_PID=$$; exec "$@"', "trial", str(app),
         "trial", "0", "hide", "-start", "(over)", "-keys",
         "(" + ",".join(keys) + ")",
         "-features", '("clipboard=off","files=off")',
         "-lookPlus", f'("schema=1","mascot-place={args.mascot}","mascot-size={args.size}")'],
        env=env, stderr=subprocess.PIPE, text=True, timeout=300 if monitor or args.spaces else 120)
    if result.returncode:
        raise RuntimeError(f"{name} failed ({result.returncode})")
    rows = list(csv.reader(result.stderr.splitlines()))
    if args.spaces:
        for row in rows:
            if row and row[0] in ("space", "key", "hotkey", "keydown", "orderOut", "reveal", "present"):
                print(",".join(row))
        if not any(r and r[0] == "space" for r in rows):
            raise RuntimeError("No active Space change observed")
        return True
    samples = [r for r in rows if r and r[0] == "sample"]
    focus = {int(r[1]): r[2:] for r in rows if r and r[0] == "focus"}
    windows = {int(r[1]): r[2:] for r in rows if r and r[0] == "window"}
    idle, = [r for r in rows if r and r[0] == "idle"]
    if [int(r[1]) for r in samples] != list(range(1081)) or int(idle[1]) <= 0:
        raise RuntimeError("Incomplete panel or memory samples")
    print(name, "first open loop ms", int(samples[1][3]) / 1e6)
    print(f"MiB before open={int(samples[0][6])/MIB:.2f} "
          f"active median={statistics.median(int(r[6]) for r in samples if r[4] == 'true')/MIB:.2f}")
    for state, label in (("true", "Latin"), ("false", "restore")):
        ms = sorted(int(r[2]) / 1e6 for r in rows if r[:2] == ["input", state])
        if ms:
            print(f"{label} n={len(ms)} ms median={statistics.median(ms):.3f} "
                  f"p95={ms[(95 * len(ms) - 1) // 100]:.3f} max={max(ms):.3f}")
    native = {}
    seq = 0
    panels = {}
    generation = 0
    for row in rows:
        if row and row[0] == "sample":
            seq = int(row[1]) + 1
        elif row and row[0] in ("orderOut", "drawable", "key", "reveal", "panels", "hotkey", "input", "space"):
            generation += row[0] == "reveal"
            native.setdefault(seq, []).append([generation, *row])
            if row[0] == "panels":
                panels[seq] = row[2:]
    if set(panels) != set(range(len(samples))):
        raise RuntimeError("Missing AppKit window snapshots")
    for tag in ("orderOut", "drawable", "present"):
        values = [float(r[1]) for r in rows if r and r[0] == tag]
        ms = sorted(v for v in values if v >= 0)
        if not ms:
            raise RuntimeError(f"No {tag} timings")
        print(f"{tag} n={len(ms)} ms p95={ms[(95 * len(ms) - 1) // 100]:.2f} "
              f"max={max(ms):.2f} unavailable={len(values)-len(ms)}")
    def cpu(first, last):
        ns = (int(last[1]) - int(first[1])) * int(samples[0][14]) / int(samples[0][15])
        return 100 * ns / (int(last[0]) - int(first[0]))

    active = cpu(samples[1][12:14], samples[-1][12:14])
    hidden = cpu(samples[-1][12:14], idle[4:6])
    elapsed = {int(r[1]): int(r[2]) / 1e6 for r in rows if r and r[0] == "work"}
    if set(elapsed) != set(range(1, len(samples))):
        raise RuntimeError("Missing panel work samples")
    work = sorted(elapsed.values())
    for r in sorted(samples[1:], key=lambda r: int(r[3]), reverse=True)[:3]:
        app_ms = elapsed[int(r[1])]
        print(f"{r[2]} #{r[1]} app={app_ms:.2f} ms runner={int(r[3])/1e6-app_ms:.2f} ms")
        print("native calls:", native.get(int(r[1]), []))
    print(f"CPU % of one core: stress={active:.2f} hidden={hidden:.2f}; "
          f"work ms p95={work[(95 * len(work) - 1) // 100]:.2f} max={max(work):.2f}")
    ok = 0 <= hidden < 2 and int(idle[1]) <= 64 * MIB
    if not ok:
        print("Hidden CPU must stay below 2% of one core and footprint at or below 64 MiB")
    mismatch = False
    if monitor:
        pairs = [int(r[1]) for r in samples if r[2] == "pair"]
        print("Pairs with key window but no focus latch:",
              sum(windows[k][0] == "3" and focus[k][0] == "false" for k in pairs))
        print("Pairs starting during sampling:", sum(windows[k - 1][1] == "true" for k in pairs))
    for cycle in range(90):
        batch = samples[1 + cycle * 12:13 + cycle * 12]
        target = "monitor" if cycle % 3 == 2 else "open"
        for step, row in enumerate(batch):
            expected = "emoji" if cycle % 3 == 1 and step > 0 else target
            hidden_step = step == 11
            if monitor:
                hidden_step = step in (1, 4, 6, 11)
                expected = "open" if step == 3 else "monitor"
                if step == 8:
                    expected = ("emoji", "clipboard", "notes")[cycle % 3]
            seq = int(row[1])
            launcher, visible, key, peer, peer_visible, peer_key, owner = panels[seq]
            transfer = args.monitor_focus and (step == 6 or (step == 11 and cycle % 2 == 0))
            peer_state = "1" if transfer else "0"
            if (row[4] != ("false" if hidden_step else "true") or
                    windows[seq][0] != ("0" if hidden_step else "3") or
                    (not args.monitor_focus and peer != "0") or
                    peer_visible != peer_state or peer_key != peer_state or
                    (not hidden_step and row[5] != expected)):
                if not mismatch:
                    print(f"wrong panel cycle={cycle} step={step} shown={row[4]} view={row[5]} expected={expected}")
                    print(f"launcher={launcher}:{visible}/{key} peer={peer}:{peer_visible}/{peer_key} "
                          f"app key={owner} (0 means no local key window)")
                    print("visible + 2*key, pending sample:", [windows[k] for k in range(seq - step, seq + 1)])
                    print("focus, done, wanted, next:", [focus[k] for k in range(max(0, seq - 2), seq + 1)])
                    print("generation and native calls:", [native.get(k, []) for k in range(max(0, seq - step - 1), seq + 1)])
                    mismatch = True
                ok = False
                break
    phases = ("escape", "switch", "pair") if monitor else ("type", "clear", "emoji", "find", "scroll")
    for phase in ("open", "close", *phases):
        turns = [r for r in samples[2:] if r[2] == phase]
        ms = sorted(int(r[3]) / 1e6 for r in turns)
        p95 = ms[(95 * len(ms) - 1) // 100]
        print(f"{phase} n={len(ms)} ms median={statistics.median(ms):.2f} p95={p95:.2f} max={max(ms):.2f}")
        if phase in ("open", "close", "pair"):
            ok &= max(ms) < 250 and p95 < 100
            ok &= all(r[4] == ("false" if phase == "close" else "true") for r in turns)
    # Compare settled batches, not the cold renderer with a warmed glyph cache.
    rss = [int(r[7]) for r in samples[12::12]]
    growth = (statistics.median(rss[-15:]) - statistics.median(rss[15:30])) / MIB
    print(f"MiB idle={int(idle[1])/MIB:.2f} peak={int(idle[3])/MIB:.2f} RSS={int(idle[2])/MIB:.2f} warm RSS change={growth:.2f}")
    print(f"Hidden footprint {int(idle[1])/1e6:.2f} MB (target <=50 MB)")
    return ok and len(rss) == 90 and growth < 8


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--build-only", action="store_true", help="compile the trial without starting it")
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--monitor", action="store_true", help="send process-local Carbon shortcuts with only the launcher")
mode.add_argument("--monitor-focus", action="store_true", help="repeat the Monitor trial with a second panel taking focus")
mode.add_argument("--spaces", action="store_true", help="record timings during manual Space changes for two minutes")
parser.add_argument("--mascot", default="corner", choices=("corner", "in bar", "hidden"), help="where the mascot is")
parser.add_argument("--size", default="medium", choices=("small", "medium", "large"), help="how big the mascot is")
args = parser.parse_args()
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for path in ("src", "app", "art/icons", "art/punk"):
        shutil.copytree(path, root / path)
    for name in ("blood-rush", "homebrew", "ports"):
        icon = Path("extensions") / name / "icon.png"
        (root / icon.parent).mkdir(parents=True)
        shutil.copy(icon, root / icon)
    (root / "tools").mkdir()
    for path in ("package.blood", "package.lock", "Makefile", "tools/build-panel.sh", "tools/blood-0.0.22.patch", "tools/test-entitlements.py"):
        shutil.copy(path, root / path)
    subprocess.run(["git", "apply", str(Path("tools/panel-trial.patch").resolve())], cwd=root, check=True)
    subprocess.run(["make", "app", "SIGN_AS=-"], cwd=root, check=True)
    if args.spaces and not args.build_only:
        trial(root, 0, 0, False)
    elif not args.build_only and not all([trial(root, solid, compact, args.monitor or args.monitor_focus)
                                          for compact in (1, 0) for solid in (0, 1)]):
        raise SystemExit("Panel timing, visibility, CPU or memory regression")
