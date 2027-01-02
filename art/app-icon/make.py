"""python3 art/app-icon/make.py OUT writes the Finder and Dock icon to OUT/AppIcon.icns.

Keep silver.svg and its approved 1024 px export silver.png together. Scale the
export so the icon doesn't depend on how macOS renders the SVG gradients.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def build(out):
    source = Path(__file__).with_name("silver.png")
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as d:
        folder = Path(d) / "AppIcon.iconset"
        folder.mkdir()
        for points in (16, 32, 128, 256, 512):
            for scale in (1, 2):
                px = points * scale
                icon = folder / f"icon_{points}x{points}{'@2x' if scale == 2 else ''}.png"
                if px == 1024:
                    shutil.copyfile(source, icon)
                else:
                    subprocess.run(["sips", "-Z", str(px), source, "--out", icon], check=True)
        subprocess.run(["iconutil", "-c", "icns", folder, "-o", out / "AppIcon.icns"], check=True)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
