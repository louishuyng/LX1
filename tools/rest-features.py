#!/usr/bin/env python3
"""Run the panel's headless trials without adding a heap probe to LX1."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

METRICS = ("open heap bytes", "left heap bytes", "opening frame ns", "open payload bytes", "left payload bytes")


def trial():
    with tempfile.TemporaryDirectory(dir="build", prefix="rest-") as tmp:
        root = Path(tmp)
        shutil.copytree("src", root / "src")
        shutil.copytree(".blood/pkgs", root / ".blood/pkgs")
        shutil.copy("package.lock", root)
        # The package compiles the native code that it names in there.
        shutil.copytree("app", root / "app")
        package = Path("package.blood").read_text()
        (root / "package.blood").write_text(package.replace("symbols: [", 'symbols: ["malloc_zone_statistics",', 1))
        shutil.copy(Path(__file__).with_suffix(".blood"), root / "src")
        result = subprocess.run([os.getenv("BLOOD", "blood"), "test", ".", "-k", "feature rest limits",
                                 "--show-output"], cwd=root, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                env={**os.environ, "BLOOD_NO_VERDICT_CACHE": "1"})
    if result.returncode:
        sys.exit(result.stdout)
    return result.stdout


def rows(lines):
    out = {}
    for line in lines:
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        name, *values = fields
        if name in out or len(values) != len(METRICS):
            raise ValueError(f"{name}: duplicate or incomplete row")
        out[name] = [None if v == "missing" else int(v) for v in values]
    if not out:
        raise ValueError("no feature measurements or limits")
    return out


def check(limits, actual):
    ok = True
    for name in sorted(limits.keys() | actual.keys()):
        if name not in limits or name not in actual:
            print(f"{name}: missing {'limits' if name not in limits else 'measurements'}")
            ok = False
            continue
        for metric, value, limit in zip(METRICS, actual[name], limits[name]):
            if value is None and limit is None:
                continue
            if value is None or limit is None or value > limit:
                print(f"{name}: {metric} {value if value is not None else 'missing'}, limit {limit if limit is not None else 'missing'}")
                ok = False
    return ok


def main():
    limits = rows(Path("bench/features.txt").read_text().splitlines())
    output = trial()
    if "rest-case " not in output:
        sys.exit("No feature measurements:\n" + output)
    print("Headless p95: process heap delta open/left (bytes), opening frame (ns of CPU), feature payload open/left (bytes)")
    samples = [line[len("rest-case "):] for line in output.splitlines() if line.startswith("rest-case ")]
    print("\n".join(samples))
    print("The same opening frame by the wall clock, which counts what else the Mac does. No limit:")
    print("\n".join(line[len("rest-wall "):] for line in output.splitlines() if line.startswith("rest-wall ")))
    return 0 if check(limits, rows(samples)) else 1


if __name__ == "__main__":
    sys.exit(main())
