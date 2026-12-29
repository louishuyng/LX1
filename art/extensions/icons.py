"""Render store icons: python3 art/extensions/icons.py OUT [--razor-only].

The three Razor SVG masters need only rsvg-convert. The template and
settings sign also use ../icons/shape.py.
"""
import re
import subprocess
import sys
from pathlib import Path

TILE, EDGE, IVORY, BLOOD = "#0d0c0b", "#34312d", "#f2ede4", "#e8324c"


def render(out, name, svg):
    folder = out / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "icon.svg").write_bytes(svg)
    subprocess.run(["rsvg-convert", "-w", "512", "-h", "512", str(folder / "icon.svg"), "-o", str(folder / "icon.png")], check=True)


def store():
    top = box(2.4, 2.6, 21.6, 9.4, 2.2)
    scallops = union(circle(5.55, 9.2, 3.05), circle(12, 9.2, 3.05), circle(18.45, 9.2, 3.05))
    awning = union(both(top, Y - 9.3), both(scallops, 9.1 - Y))
    house = both(box(4.0, 8, 20.0, 22, 2.8), 14.1 - Y, k=0.6)
    door = both(box(9.2, 15.4, 14.8, 26, 2.8), Y - 22)
    return fill(awning) + fill(cut(house, grow(door, 1.1))) + red(door)


def tile(art, side=17.2):
    k, o = side / 24, (24 - side) / 2
    art = art.replace("currentColor", IVORY).replace("var(--red)", BLOOD)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="512" height="512"><rect x=".35" y=".35" width="23.3" height="23.3" rx="5.4" fill="{TILE}" stroke="{EDGE}" stroke-width=".5"/>'
            f'<g transform="translate({o:.2f} {o:.2f}) scale({k:.4f})">{art}</g></svg>\n')


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for name in ("ports", "blood-rush", "homebrew"):
        render(out, name, Path(__file__).with_name(name + ".svg").read_bytes())
    if sys.argv[2:] == ["--razor-only"]:
        sys.exit(0)

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "icons"))
    from shape import box, circle, cut, drop, fill, grow, red, ring, union, both, Y
    frame = cut(ring(box(3.3, 3.3, 20.7, 20.7, 4.4), 1.3), box(9.3, -2, 14.7, 26, 0), box(-2, 9.3, 26, 14.7, 0))
    render(out, "_template", tile(fill(frame) + red(drop(12, 13.9, 3.3, 2.2))).encode())
    art = store()
    (out / "store.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" color="{IVORY}">{art.replace("var(--red)", BLOOD)}</svg>\n')
    (out / "store.blood").write_text('const ART_STORE: str = "' + art.replace('"', '\\"') + '"\n')
    assert re.fullmatch(r'(<path fill="(currentColor|var\(--red\))" fill-rule="evenodd" d="[MCZ0-9. -]+"/>)+', art)
