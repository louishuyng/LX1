"""Write src/look/page_art.blood from the masters here and from art/app-icon: python3 art/pages/make.py"""

from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
NAMES = {"landscape": "LANDSCAPE", "play": "PLAY", "restart": "RESTART"}
ICONS = ("blood-rush", "color-picker", "homebrew", "ports", "unix-time")


def paths(name):
    art = (HERE / (name + ".svg")).read_text().strip()
    art = re.sub(r"^<svg[^>]*>|</svg>$", "", art)
    art = re.sub(r' (class|data-start|style)="[^"]*"', "", art)
    return re.sub(r"></(path|rect|circle)>", "/>", art)


def quoted(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$") + '"'


def rounded(art, ground, side):
    """Blood draws no clipPath. The ground takes the shape of the edge itself, and the line on the edge moves inside."""
    clip = re.search(r'<clipPath id="\w+"><path d="([^"]+)".*?</clipPath>', art)
    edge = clip[1]
    art = art.replace(clip[0], "")
    fill = re.search(re.escape(ground) + r' fill="(url\(#\w+\))"/>', art)
    art = art.replace(fill[0], "", 1)
    art, n = re.subn(r'<g clip-path="[^"]*">', f'<g><path d="{edge}" fill="{fill[1]}"/>', art)
    line = re.search(r'<path d="' + re.escape(edge) + r'" fill="none" stroke="[^"]+" stroke-width="([\d.]+)"[^>]*/>', art)
    seen = float(line[1]) / 2
    k, mid = round((side - seen) / side, 5), 50 if side < 100 else side / 2
    moved = line[0].replace(f'stroke-width="{line[1]}"', f'stroke-width="{seen:g}"')
    art = art.replace(line[0], f'<g transform="translate({mid:g} {mid:g}) scale({k}) translate(-{mid:g} -{mid:g})">{moved}</g>')
    assert n == 1 and "clip" not in art
    return art


def main():
    out = ["/// The drawings of the pages that show a scene. Made by art/pages/make.py, do not edit the paths by hand.", "namespace lx1", ""]
    for name, const in NAMES.items():
        art = paths(name)
        if name == "restart":
            turn = re.search(r"<g>(.*?)</g>", art)
            art = art.replace(turn[0], "%turn")
            out.append("/// The arc of `RESTART_ART`, which turns around 32, 29 of 64.")
            out.append(f"const RESTART_ARC: str = {quoted(turn[1])}")
        out.append(f"const {const}_ART: str = {quoted(art)}")
    app = re.sub(r"^<svg[^>]*>|</svg>$", "", (HERE.parent / "app-icon/silver.svg").read_text().strip())
    app = rounded(app, '<path d="M0 0H100V100H0Z"', 82)
    used = set(re.findall(r"url\(#(\w+)\)", app))
    app = re.sub(r'<(linearGradient) id="(\w+)".*?</\1>', lambda m: m[0] if m[2] in used else "", app)
    out += ["/// The icon of the app, on 100 by 100.", f"const APP_ART: str = {quoted(app)}"]
    out += ["", "/// Five extensions of the store, each on 128 by 128."]
    icons = []
    for i, name in enumerate(ICONS):
        # One file holds all five, so their gradients need names of their own.
        art = rounded(paths(name), '<rect x="0" y="0" width="128" height="128" rx="0"', 128)
        for key in set(re.findall(r'id="([^"]+)"', art)):
            art = art.replace(f'id="{key}"', f'id="{key}{i}"').replace(f"url(#{key})", f"url(#{key}{i})")
        icons.append(quoted(art))
    out.append(f"const STORE_ICONS: [str; {len(icons)}] = [\n    " + "\n    ".join(icons) + "\n]")
    (HERE.parents[1] / "src/look/page_art.blood").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
