"""The icons of the extension store, and the store's own sign for the settings. Usage: icons.py OUT  (writes into the folder OUT; needs rsvg-convert)

They are drawn with ../icons/shape.py, so they belong to the icons of the app: solid, with a bite taken out and blood in the bite.
An extension's icon brings its own dark tile, because the file cannot follow the theme. The store's sign follows it, like every icon of the app.
"""
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "icons"))
from shape import box, circle, cut, drop, fill, grow, red, ring, seg, union, both, Y  # noqa: E402

TILE, EDGE, IVORY, BLOOD = "#0d0c0b", "#34312d", "#f2ede4", "#e8324c"


def bitten(body, blood, gap=1.1):
    return fill(cut(body, grow(blood, gap), k=0.5)) + red(blood)


def icons():
    top = box(5.0, 1.6, 19.0, 16.6, 3.4)
    key = union(top, cut(box(1.6, 3.2, 22.4, 22.4, 5.0), grow(top, 1.15), box(0, 0, 24, 5.4)))
    plate = box(3.0, 1.6, 21.0, 22.4, 4.6)
    slots = union(box(7.0, 5.0, 9.3, 11.0, 0.5), box(14.7, 5.9, 17.0, 11.0, 0.5))
    foam = union(circle(6.0, 5.9, 2.9), circle(10.4, 4.7, 3.1), circle(14.6, 5.9, 2.8), seg(5.2, 7.0, 15.2, 7.0, 1.7), k=0.5)
    mug = union(box(4.0, 10.1, 16.4, 22, 2.6), cut(ring(box(12.0, 11.4, 21.0, 19.4, 3.6), 1.25), box(0, 0, 15, 24)))
    frame = cut(ring(box(3.3, 3.3, 20.7, 20.7, 4.4), 1.3), box(9.3, -2, 14.7, 26, 0), box(-2, 9.3, 26, 14.7, 0))
    return {
        "blood-rush": bitten(key, drop(12, 11.0, 2.7, 2.3), 1.05),
        "ports": bitten(cut(plate, slots), drop(12, 17.6, 2.1, 2.1)),
        "homebrew": fill(foam) + bitten(mug, drop(10.2, 17.4, 2.0, 2.3)),
        "_template": fill(frame) + red(drop(12, 13.9, 3.3, 2.2)),
    }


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
    for name, art in icons().items():
        (out / name).mkdir(parents=True, exist_ok=True)
        (out / name / "icon.svg").write_text(tile(art))
        subprocess.run(["rsvg-convert", "-w", "512", "-h", "512", str(out / name / "icon.svg"), "-o", str(out / name / "icon.png")], check=True)
    art = store()
    (out / "store.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" color="{IVORY}">{art.replace("var(--red)", BLOOD)}</svg>\n')
    (out / "store.blood").write_text('const ART_STORE: str = "' + art.replace('"', '\\"') + '"\n')
    assert re.fullmatch(r'(<path fill="(currentColor|var\(--red\))" fill-rule="evenodd" d="[MCZ0-9. -]+"/>)+', art)
