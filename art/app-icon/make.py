"""Usage: python3 art/app-icon/make.py OUT (requires rsvg-convert and iconutil).

Build the runtime tiles and transparent stickers, ICNS exports and icon.png for the docs.
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PUNK = Path(__file__).resolve().parent.parent / "punk"


def build(name, out):
    for part, size, top in (("head", "72", "8"), ("body", "192", "16.5")):
        subprocess.run(["rsvg-convert", "-w", size, "--page-width", size, "--page-height", size,
                        "--top", top, "-o", out / f"{name}-{part}.png", PUNK / f"{name}-{part}.svg"], check=True)
    source = PUNK / f"{name}-app.svg"
    subprocess.run(["rsvg-convert", "-w", "192", "-h", "192", "-o", out / f"{name}-app.png", source], check=True)
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d) / f"{name}.iconset"
        folder.mkdir()
        for points in (16, 32, 128, 256, 512):
            for scale in (1, 2):
                px = str(points * scale)
                png = folder / f"icon_{points}x{points}{'@2x' if scale == 2 else ''}.png"
                subprocess.run(["rsvg-convert", "-w", px, "-h", px, "-o", png, source], check=True)
        subprocess.run(["iconutil", "-c", "icns", folder, "-o", out / f"{name}.icns"], check=True)
        if name == "M70":
            shutil.copyfile(folder / "icon_512x512.png", out / "icon.png")
            shutil.copyfile(out / "M70.icns", out / "AppIcon.icns")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in ("M66", "M67", "M68", "M69", "M70"):
        build(name, out)
