"""Run the patched app with a private profile and synthetic panel messages."""
import csv
import shutil
import statistics
import subprocess
import tempfile
from pathlib import Path

MIB = 1024 * 1024


def trial(root, solid):
    name = "Solid" if solid else "Glass"
    home = root / name
    home.mkdir()
    app = root / "build/Muoi.app/Contents/MacOS/Muoi"
    env = dict(PATH="/usr/bin:/bin", HOME=str(home), CFFIXED_USER_HOME=str(home),
               TMPDIR=str(home) + "/", SOLID=str(solid), TRIAL_COUNT="180")
    result = subprocess.run(
        ["/bin/sh", "-c", 'export TRIAL_PID=$$; exec "$@"', "trial", str(app),
         "trial", "0", "hide", "-start", "(over)", "-keys", '("leader=ctrl+opt+shift+cmd+")',
         "-features", '("clipboard=off","files=off")'],
        env=env, stderr=subprocess.PIPE, text=True, check=True, timeout=120)
    rows = list(csv.reader(result.stderr.splitlines()))
    samples = [r for r in rows if r and r[0] == "sample"]
    idle, = [r for r in rows if r and r[0] == "idle"]
    if len(samples) != 1081 or int(idle[1]) <= 0:
        raise RuntimeError("Incomplete panel or memory samples")
    print(name, "cold open ms", int(samples[1][3]) / 1e6)
    ok = True
    for phase in ("open", "close", "type", "clear", "settings", "keys", "scroll"):
        turns = [r for r in samples[2:] if r[2] == phase]
        ms = sorted(int(r[3]) / 1e6 for r in turns)
        p95 = ms[(95 * len(ms) - 1) // 100]
        print(f"{phase} n={len(ms)} ms median={statistics.median(ms):.2f} p95={p95:.2f} max={max(ms):.2f}")
        if phase in ("open", "close"):
            ok &= max(ms) < 1000 and p95 < 100
            ok &= all(r[4] == ("true" if phase == "open" else "false") for r in turns)
    # Compare settled batches, not the cold renderer with a warmed glyph cache.
    rss = [int(r[7]) for r in samples if r[2] == "close"]
    growth = (statistics.median(rss[-15:]) - statistics.median(rss[15:30])) / MIB
    print(f"MiB idle={int(idle[1])/MIB:.2f} peak={int(idle[3])/MIB:.2f} RSS={int(idle[2])/MIB:.2f} warm RSS change={growth:.2f}")
    return ok and len(rss) == 90 and growth < 8


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for path in ("src", "app"):
        shutil.copytree(path, root / path)
    (root / "tools").mkdir()
    for path in ("package.blood", "package.lock", "Makefile", "tools/build-panel.sh", "tools/blood-0.0.22.patch"):
        shutil.copy(path, root / path)
    subprocess.run(["git", "apply", str(Path("tools/panel-trial.patch").resolve())], cwd=root, check=True)
    subprocess.run(["make", "app", "SIGN_AS=-"], cwd=root, check=True)
    if not all([trial(root, 0), trial(root, 1)]):
        raise SystemExit("Panel timing, visibility or warm memory regression")
