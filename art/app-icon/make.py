"""Usage: python3 art/app-icon/make.py OUT (requires rsvg-convert and iconutil).

Build the app icons from the masks: one SVG, runtime tile and ICNS per mascot, and the copies for the docs and the site.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PUNK = Path(__file__).resolve().parent.parent / "punk"
BACKGROUND = "#141414"
# The widest and highest that each mask may be, so that all five look the same size. The tile is 200 on a side.
ROOM = {"M66": (178, 158), "M67": (178, 140), "M68": (178, 148), "M69": (176, 150), "M70": (178, 158)}
TILE = "M0 -100C50 -100 66 -100 83 -83S100 -50 100 0S100 66 83 83S50 100 0 100S-66 100 -83 83S-100 50 -100 0S-100 -66 -83 -83S-50 -100 0 -100Z"


def draw(name):
    source = (PUNK / f"{name}-mask.svg").read_text()
    x, y, w, h = map(float, re.search(r'viewBox="([^"]+)"', source).group(1).split())
    mask = source[source.index(">", source.index("<svg")) + 1:source.rindex("</svg>")]
    scale = min(ROOM[name][0] / w, ROOM[name][1] / h)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="-125 -125 250 250">
<defs><linearGradient id="rim" x2="0" y2="1"><stop stop-color="white" stop-opacity=".34"/><stop offset="1" stop-color="white" stop-opacity=".12"/></linearGradient></defs>
<path d="{TILE}" fill="{BACKGROUND}" stroke="url(#rim)" stroke-width="1.6"/>
<g transform="scale({scale:.4f}) translate({-x - w / 2:g} {-y - h / 2:g})">{mask.strip()}</g></svg>
'''


def render(source, px, to):
    subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), "-o", to, source], check=True)


def build(name, out):
    source = out / f"{name}-app.svg"
    source.write_text(draw(name))
    render(source, 192, out / f"{name}-app.png")
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d) / f"{name}.iconset"
        folder.mkdir()
        for points in (16, 32, 128, 256, 512):
            for scale in (1, 2):
                render(source, points * scale, folder / f"icon_{points}x{points}{'@2x' if scale == 2 else ''}.png")
        subprocess.run(["iconutil", "-c", "icns", folder, "-o", out / f"{name}.icns"], check=True)
        if name == "M70":
            shutil.copyfile(folder / "icon_512x512.png", out / "icon.png")
            shutil.copyfile(out / "M70.icns", out / "AppIcon.icns")
            render(source, 180, out / "site-icon.png")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in ROOM:
        build(name, out)
