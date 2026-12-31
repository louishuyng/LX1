"""The parts of Muỗi's windows that the clips show, as SVG. Colours and sizes are those of src/look, stickers.json holds the app's own icons.

A look of the app that changes is changed here: `mask` is the mascot on the corner of the launcher and of a note.
"""
from html import escape
import json
from pathlib import Path

STICKERS = json.loads(Path(__file__).with_name("stickers.json").read_text())
SIZE = 23  # The app's 13 pt text, at the size a reader of the README can read.
EM = SIZE * 0.6
K = SIZE / 13
ACCENT = {70: "#ff3838", 66: "#324359", 67: "#ffc16a", 69: "#49e65c", 68: "#bca6ff"}
# The mask on the corner of the medium window, in pt from that corner: x, y, width and height.
MASK = {66: (-15, -7, 70, 48), 68: (-11, -11, 62.5, 56), 69: (-15, -8, 70, 50), 70: (-15, -8, 70, 50)}
PICKED = {70: "#34191c", 66: "#e3e4e6", 67: "#292926", 69: "#182f1b", 68: "#292732"}
# The colours of the places in Storage, on dark and on light.
PLACES = {"developer": ("#cdb6ff", "#63227a"), "downloads": ("#88dbb2", "#105637"), "papers": ("#e8e2a0", "#5b5200"),
          "media": ("#90d4de", "#064959"), "library": ("#f4c776", "#713c00")}


def rgb(colour):
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def mix(a, b, part):
    return "#" + "".join(f"{round(x + (y - x) * part):02x}" for x, y in zip(rgb(a), rgb(b)))


def text(x, y, words, colour, size=SIZE, bold=False, slant=False, anchor="start"):
    weight = 'font-weight="700"' if bold else 'font-weight="400"'
    return (f'<text x="{x:g}" y="{y:g}" font-family="JetBrains Mono" {weight}{" font-style=\"italic\"" if slant else ""} '
            f'font-size="{size:g}" fill="{colour}" text-anchor="{anchor}" xml:space="preserve">{escape(words)}</text>')


def rect(x, y, w, h, fill, radius=0, more=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius:g}" fill="{fill}" {more}/>'


def icon(name, x, y, side, colour="#fff", opacity=1):
    return (f'<g transform="translate({x:g} {y:g}) scale({side / 24:g})" color="{colour}" '
            f'opacity="{opacity:g}">{STICKERS[name]}</g>')


class App:
    """Draws in the theme of one mascot. x and y are pixels of the clip."""

    def __init__(self, mascot):
        self.mascot = mascot
        self.light = mascot == 66
        self.accent, self.picked = ACCENT[mascot], PICKED[mascot]
        self.bg, self.ink, self.muted, self.divider, self.success = (
            ("#f7f7f5", "#182233", "#444957", "#bcb3a7", "#105637") if self.light
            else ("#101113", "#f2f3f5", "#a6abb6", "#38393d", "#88dbb2"))

    def tint(self, part, colour=None):
        return mix(self.bg, colour or self.ink, part)

    def window(self, x, y, w, h):
        return rect(x + .75, y + .75, w - 1.5, h - 1.5, self.bg, 9, f'stroke="{self.tint(.2)}" stroke-width="1.5"')

    def line(self, x, y, w):
        return rect(x, y, w, 1.5, self.divider)

    def mask(self, x, y, k=1.08):
        """The sticker on the corner of a window, which is at x and y. `k`: pixels per pt, which fits it to a bar this high."""
        left, top, w, h = (v * k for v in MASK[self.mascot])
        return STICKERS[f"mask-{self.mascot}"].replace("<svg ", f'<svg x="{x + left:.2f}" y="{y + top:.2f}" width="{w:.2f}" height="{h:.2f}" ', 1)

    def bar(self, x, y, w, page="", typed="", hint="", caret=True):
        """The line at the top of the launcher, 52 px high. The launcher begins 20 px left of x. Without a search it has no `caret`."""
        out, at = [], x + 52
        base = y + 34
        if page:
            out.append(text(at, base, page, self.accent, bold=True))
            at += len(page) * EM + 10
            out.append(text(at, base, "›", self.muted))
            at += EM + 12
        if typed:
            out.append(text(at, base, typed, self.ink))
            at += len(typed) * EM
        if caret:
            out.append(rect(at + 1, y + 12, 2.5, 30, self.accent))
        if hint:
            out.append(text(at + 7, base, hint, self.muted))
        return "".join(out) + self.line(x, y + 51, w) + self.mask(x - 20, y)

    def row(self, x, y, w, h, name, about="", edge="", sticker=None, on=False, edge_colour=None, tick=None, hit=0):
        """One row of a list. `hit`: how many letters of its name match what is typed."""
        out = []
        base = y + h / 2 + 8
        if on:
            out.append(rect(x, y + 1, w, h - 2, self.tint(.16), 10))
        at = x + 10
        if tick is not None:
            out.append(self.tick(at, y + h / 2 - 12.5, tick))
            at += 36
        if sticker:
            side = 34
            out.append(icon(sticker, at, y + (h - side) / 2, side))
            at += side + 12
        if hit:
            out.append(rect(at - 1, base - 20, hit * EM + 2, 27, self.accent, 2) + text(at, base, name[:hit], self.bg, bold=on))
        out.append(text(at + hit * EM, base, name[hit:], self.ink, bold=on))
        if about:
            out.append(text(at + (len(name) + 1) * EM, base, about, self.ink if on else self.muted, slant=True))
        if edge:
            out.append(text(x + w - 10, base, edge, edge_colour or (self.ink if on else self.muted), anchor="end"))
        return "".join(out)

    def tick(self, x, y, on):
        """The box of a row or a tile. `on`: ticked, not, or "part" for a folder with something ticked in it."""
        k = 25 / 14
        edge = self.accent if on else self.tint(.4)
        sign = "M4.4 7H9.6" if on == "part" else "M3.8 7.3L6.1 9.7L10.3 4.8"
        mark = f'<path d="{sign}" stroke="{self.accent if on == "part" else self.ink}" stroke-width="1.7"/>' if on else ""
        return (f'<g transform="translate({x:g} {y:g}) scale({k:g})" fill="none" stroke-linecap="round" stroke-linejoin="round">'
                f'<path d="M3 .8H11L13.2 3V11L11 13.2H3L.8 11V3Z" stroke="{edge}" stroke-width="1.2"/>{mark}</g>')

    def cap(self, x, y, sign, h=36, lit=False, down=0, last=True):
        """One key. `down`: how many pixels it is pressed."""
        w = self.cap_w(sign, h)
        size = SIZE * h / 36 * .9
        edge = self.tint(.75 if last else .2, self.accent if last else None)
        face = self.accent if lit else self.picked if last else self.tint(.1)
        ink = self.bg if lit else self.ink if last else self.muted
        lip = max(0, h * .08 - down)
        out = rect(x, y + down, w, h - down, edge, h * .11) + rect(x + 1.5, y + 1.5 + down, w - 3, h - 3 - down - lip, face, h * .08)
        if sign in SIGNS:
            side = h * .66
            out += icon(SIGNS[sign], x + (w - side) / 2, y + down + (h - lip - down - side) / 2, side, ink)
        else:
            out += text(x + w / 2, y + down + (h - lip - down) / 2 + size * .34, sign, ink, size, anchor="middle")
        return out

    @staticmethod
    def cap_w(sign, h=36):
        return h if len(sign) == 1 else len(sign) * EM * h / 36 * .9 + h * .6

    def keys(self, right, y, signs, h=36):
        """Keys that end at `right`, and where they begin."""
        x, out = right, []
        for i, sign in enumerate(reversed(signs)):
            x -= self.cap_w(sign, h)
            out.append(self.cap(x, y, sign, h, last=not i))
            x -= 5
        return "".join(out), x + 5

    def button(self, x, y, label, signs=(), lit=False, h=40, down=0, size=19):
        w = self.button_w(label, signs, size)
        edge = self.tint(.69, self.accent) if lit else self.tint(.2)
        face = mix(self.picked, self.accent, .12) if lit else self.tint(.1)
        ink = self.ink if lit else self.muted
        out = rect(x, y + down, w, h - down, edge, 4) + rect(x + 1.5, y + 1.5 + down, w - 3, h - 5 - down, face, 3)
        at = x + 14
        for sign in signs:
            out += icon(SIGNS[sign], at, y + down + (h - 24) / 2 - 1, 24, ink)
            at += 27
        at += 5 if signs else 0
        return out + text(at, y + down + h / 2 + 6, label, ink, size)

    @staticmethod
    def button_w(label, signs=(), size=19):
        return 28 + (27 * len(signs) + 5 if signs else 0) + len(label) * size * .6

    def foot(self, x, y, w, count="", words="", act="Open", sign="↵", pressed=False):
        """The line at the bottom, 46 px high: how many there are, and what Return does."""
        out = [self.line(x, y, w)]
        if count:
            wide = len(count) * EM + 22
            out.append(rect(x, y + 9, wide, 28, self.accent, 3) + text(x + wide / 2, y + 31, count, self.bg, anchor="middle"))
            out.append(text(x + wide + 10, y + 31, words, self.muted))
        elif words:
            out.append(text(x, y + 31, words, self.muted))
        at = x + w - self.cap_w(sign)
        out.append(self.cap(at, y + 6, sign, lit=pressed, down=3 if pressed else 0) + text(at - 12, y + 31, act, self.ink, bold=True, anchor="end"))
        return "".join(out)


SIGNS = {"⌘": "command", "⌫": "erase", "↵": "return"}


def fill_strips(sizes, strips, w, h):
    """`fill_strips` of src/storage/disk_tiles.blood. A strip is how many tiles it has, and whether they stand one below the other."""
    out, i, x, y, wide, high = [], 0, 0, 0, w, h
    whole = sum(sizes)
    for k, (n, col) in enumerate(strips):
        some = sizes[i:i + n]
        side, room = (high, wide) if col else (wide, high)
        deep = room if k + 1 == len(strips) else min(room, sum(some) / whole * w * h / max(side, .01))
        at = 0
        for size in some:
            long = size / sum(some) * side if sum(some) else 0
            out.append((x, y + at, deep, long) if col else (x + at, y, long, deep))
            at += long
        if col:
            x, wide = x + deep, wide - deep
        else:
            y, high = y + deep, high - deep
        i += n
    return out
