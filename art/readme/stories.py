"""Render the README clips that tell a story. Usage: python3 stories.py OUT [name ...] [--frames]

cards.py makes the clips of one gesture. These run one way for six to eight seconds and end where they begin.
Each story draws one moment: `t` is the time of the frame, for the app and all words, and `m` the time of what moves.
Within a frame only `m` goes on, so moving art is blurred and words never are. The mascots keep still and use the beak,
which moves few pixels: that keeps a clip as light as the short ones. --frames also keeps the frames.
Needs rsvg-convert, webpmux, and numpy and pillow for Python.
"""
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
from math import pi, sin
from pathlib import Path
import re
from subprocess import run
import sys
import tempfile

import numpy as np
from PIL import Image

from app import EM, PLACES, SIZE, App, fill_strips, icon, mix, rect, text

PUNK = Path(__file__).resolve().parents[1] / "punk"
GROUND = "#100e16"
COLOUR = {70: "#ff4354", 66: "#ff61bd", 67: "#ff8951", 69: "#74fa62", 68: "#4cecff"}
PAPER = "#fff9ee"
W, H, FPS = 800, 340, 60
SHUTTER, STEPS = .5, 8
MELT = 6  # Frames in which the end of a story becomes its beginning, if they differ.
HOME = (5, 26, 288)
TIP = (271.3, 192.6)  # The point of the beak while the mascot is at home.
WX, WY, WW, WH = 312, 14, 476, 312  # The window of the app, and what is in it.
IX, IW = WX + 20, WW - 40


def part(t, a, b):
    return min(1, max(0, (t - a) / (b - a)))


def ease(x):
    return x * x * (3 - 2 * x)


def out(x):
    return 1 - (1 - x) ** 3


def between(a, b, x):
    return a + (b - a) * x


def reach(m, *stops):
    """Where the point of the beak is. Each stop is when it gets there, where that is, and how long it is on the way."""
    at = TIP
    for when, spot, takes in stops:
        go = part(m, when - takes, when)
        at = (between(at[0], spot[0], ease(go)), between(at[1], spot[1], ease(go)))
    return at


def mascot(number, beak=TIP, dy=0, lump=None):
    """The sticker, with its beak at a point of the clip. `lump`: how far along the beak something is that he drank."""
    x, y, side = HOME
    if abs(beak[0] - TIP[0]) + abs(beak[1] - TIP[1]) < .01 and not dy and lump is None:
        return f'<image x="{x}" y="{y}" width="{side}" height="{side}" xlink:href="M{number}.png"/>'
    if dy:
        return f'<image x="{x}" y="{y + dy:.2f}" width="{side}" height="{side}" xlink:href="M{number}.png"/>'
    bx, by = beak
    blade = f'M185.4 163.1L{bx:.2f} {by:.2f}L182 171.7Z'
    glint = [between(195, bx, .02), between(168.5, by, .02), between(195, bx, .5), between(168.5, by, .5)]
    white, black = "", ""
    if lump is not None:
        lx, ly = between(188, bx, lump), between(168, by, lump)
        r = between(11, 7, lump)
        white, black = f'<circle cx="{lx:.2f}" cy="{ly:.2f}" r="{r + 5:.2f}" fill="white"/>', f'<circle cx="{lx:.2f}" cy="{ly:.2f}" r="{r:.2f}" fill="#09080e"/>'
    return (f'<path d="{blade}" stroke="white" stroke-width="12.1" stroke-linejoin="round" fill="white"/>{white}'
            f'<image x="{x}" y="{y}" width="{side}" height="{side}" xlink:href="M{number}-bare.png"/>'
            f'<path d="{blade}" stroke="#09080e" stroke-width="2.6" stroke-linejoin="round" fill="#09080e"/>{black}'
            f'<path d="M{glint[0]:.2f} {glint[1]:.2f}L{glint[2]:.2f} {glint[3]:.2f}" stroke="#fff9ee" stroke-width="1.6" stroke-linecap="round"/>')


def label(x, y, words, size=36, fill=PAPER, anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Menlo" font-weight="bold" '
            f'font-size="{size}" fill="{fill}">{words}</text>')


def lights(t):
    return f"fn-light{int(t / .33) % 3 + 1}"


def pressed(t, old, new):
    """The board of a function goes down and comes up with the next face, in the steps of fn_face.blood."""
    turned, board = [(0, 1), (0, 2), (1, 2), (1, 1), (1, 0), (1, 3), (1, 3), (1, 0)][min(7, int(t / .038))]
    return f"fn-{new if turned else old}" + (f"-{board}" if board else "")


def background(t, m):
    """Esc Artist presses esc and is gone. The work is not, and he is back for the applause."""
    app = App(68)
    ink = COLOUR[68]
    back, leaves, large, done, strip, notice, returns, click = .95, 1.12, 1.6, 2.95, 3.5, 4.4, 4.8, 5.4
    parts = []
    name = "Sync Songs"

    if t < back + .08:
        parts.append(app.window(WX, WY, WW, WH) + app.bar(IX, WY, IW, hint="Find anything"))
        parts.append(text(IX + 10, WY + 80, "Suggestions", app.ink, bold=True))
        for i, (row, sticker) in enumerate((("Notes", "notes"), ("Clipboard", "clipboard"))):
            parts.append(app.row(IX, WY + 94 + 52 * i, IW, 52, row, sticker=sticker, on=not i))
        parts.append(app.line(IX, WY + 208, IW) + icon(lights(t), IX + 10, WY + 220, 36))
        parts.append(text(IX + 58, WY + 246, f"{name} is running", app.ink, bold=True))
        parts.append(app.keys(IX + IW, WY + 220, "⌘B")[0] + app.foot(IX, WY + 264, IW))
    elif t < click + .08:
        # The launcher is closed. Its sticker goes on, at a size that fills the stage.
        up = ease(part(m, leaves, large))
        shrink = ease(part(m, strip - .28, strip))
        side = between(between(36, 138, up), 36, shrink)
        x = between(between(IX + 10, 550 - 69, up), 356, shrink)
        y = between(between(WY + 220, 62, up), 74, shrink)
        face = lights(t) if t < done else pressed(t - done, "light3", "done")
        if t < strip:
            count = min(240, 96 + int(144 * part(t, large, done)))
            parts.append(icon(face, x, y, side))
            if large <= t < strip - .28:
                parts.append(text(550, 244, f"{count} of 240 songs", app.muted, 26, anchor="middle"))
        elif t < notice:
            parts.append(rect(332, 62, 436, 60, app.bg, 30, f'stroke="{app.tint(.2)}" stroke-width="1.5"') + icon("fn-done", 356, 74, 36))
            parts.append(text(404, 100, name, app.muted) + text(404 + 11 * EM, 100, "240 songs", app.success))
            parts.append(text(748, 100, "Open", app.ink, bold=True, anchor="end"))
        else:
            slide = 480 * (1 - out(part(m, notice, notice + .2)))
            push = 5 * sin(pi * part(m, click - .02, click + .1))
            parts.append(f'<g transform="translate({slide + push:.2f} 0)">' + rect(330, 40, 456, 110, "#26252d", 22, 'stroke="#4a4852" stroke-width="1.5"')
                         + '<image x="346" y="63" width="64" height="64" xlink:href="M68-app.svg"/>'
                         + text(424, 78, f"{name} is done", PAPER, bold=True) + text(424, 106, "240 songs", "#c9c6d2", 21)
                         + text(424, 133, "It took 42 s.", "#c9c6d2", 21) + icon("fn-done", 730, 74, 42) + "</g>")
        words = "Closed. Still working." if t < strip - .28 else "Done while closed." if strip <= t else ""
        if t >= large and words:
            parts.append(label(550, 298, words, 32, ink))
    else:
        parts.append(app.window(WX, WY, WW, WH) + app.bar(IX, WY, IW, page=name))
        for i, words in enumerate(("24 new songs", "216 already here", "240 songs")):
            parts.append(text(IX + 6, WY + 92 + 38 * i, words, app.ink))
        parts.append(app.foot(IX, WY + 264, IW, words="Done in 42 s", act="Run again"))
    if t < back + .08:
        # The key he presses, on top of everything.
        down = 6 if t >= back else 0
        if t >= .5:
            parts.append(app.cap(WX + 8, 264, "esc", 58, lit=down > 0, down=down))
    # He ducks, comes up at the notification and touches it.
    dy = 0
    if leaves <= m < returns:
        dy = 330 * part(m, leaves, leaves + .16) ** 2
    elif m < returns + .24:
        dy = 0 if m < leaves else 330 * (1 - part(m, returns, returns + .16)) ** 2 - 9 * sin(pi * part(m, returns + .13, returns + .24))
    if dy < 320:
        beak = reach(m, (back, (WX + 24, 292), .1), (back + .16, TIP, .12), (click, (346, 96), .12), (click + .22, TIP, .16))
        # Behind the notification that comes in, in front of everything he touches.
        parts.append(mascot(68, beak, dy))
    return "".join(parts)


# What is in each folder: its name, colour, sticker, size and tick. And the strips that the app cuts the map into for them.
CLOSED = 36.0
LEVELS = [("Disk", [("Code", "developer", "functions", 48.9, "part"), ("Library", "library", "files", 31.0, None), ("Movies", "media", "diskmedia", 28.4, False),
                    ("Downloads", "downloads", "diskdown", 17.0, False), ("Documents", "papers", "files", 13.1, False)], ((1, True), (1, True), (1, False), (1, True), (1, False))),
          ("Code", [("web", "developer", "files", 35.8, "part"), ("rocket-game", "developer", "files", 13.1, False)], ((1, True), (1, False))),
          ("web", [("shop-app", "developer", "files", 20.3, "part"), ("docs", "developer", "files", 15.5, False)], ((1, True), (1, True))),
          ("shop-app", [("demo.mov", "developer", "diskmedia", 10.6, False), ("node_modules", "developer", "functions", 6.1, True),
                        ("hero.psd", "developer", "diskmedia", 2.2, False), ("photos.zip", "developer", "files", 1.4, False)], ((1, True), (1, True), (1, False), (1, True)))]
ABOUT = ["~/Code", "2 items", "Changed 2 days ago", "Changed 1 year ago"]
# What the scan has found at each beat, and where it reads until the next.
FOUND = [(9, 5, 0, 0, 0), (20, 13, 7, 0, 0), (35, 22, 18, 8, 0), tuple(x[3] for x in LEVELS[0][1])]
NEAR = ["~/Movies", "~/Downloads", "~/Documents"]
START, BEAT = .05, .4
SCAN, SLID = START + 3 * BEAT, START + 3 * BEAT + .36
POKES = [1.95, 2.65, 3.35, 4.1]
MX, MY, MW, MH = IX, WY + 82, IW, 150
GAP, LIP = 4, 5


def shares(sizes):
    """Whole percentages that make a hundred."""
    parts = [100 * x / sum(sizes) for x in sizes]
    found = [int(x) for x in parts]
    for i in sorted(range(len(parts)), key=lambda i: found[i] - parts[i])[:100 - sum(found)]:
        found[i] += 1
    return found


def placed(box):
    x, y, w, h = box
    return MX + x + GAP, MY + y + GAP, max(1, w - GAP), max(1, h - GAP)


def boxes(sizes, level, w=MW - GAP):
    return [placed(x) for x in fill_strips(sizes, LEVELS[level][2], w, MH - GAP)]


def tile_box(app, box, place, on=False, dim=0, bare=False, down=0, ticked=0):
    """`ticked`: how much of it is, from 0 to 1, which the lower edge shows."""
    x, y, w, h = box
    hue = PLACES[place][app.light]
    much = .3 if bare else .42 if on else .27 - .13 * min(1, dim)
    radius = min(9, w / 3, h / 3)
    lip = 0 if down else LIP
    svg = rect(x, y + down, w, max(1, h - down), mix(app.bg, hue, .75 if on else .62), radius)
    if ticked and lip:
        svg += rect(x, y, max(2 * radius, w * ticked), h, app.accent, radius)
    svg += rect(x, y + down, w, max(1, h - lip - down), mix(app.bg, hue, much), radius)
    if on:
        svg += rect(x + 1.25, y + 1.25, max(1, w - 2.5), max(1, h - 2.5), "none", radius, f'stroke="{app.ink}" stroke-width="2.5"')
    return svg


def tile_words(app, box, item, share, on=False, shown=1, lip=LIP):
    """`words_on` of disk_tiles.blood: the name over the share, or the share beside the icon, or the icon. No word is cut."""
    x, y, w, h = box
    h -= lip
    name, _, sticker, size, ticked = item
    side = 28
    if shown <= .02 or w < side + 7 or h < side + 5:
        return ""
    pad = 16 if w > 170 else 12
    inner, share = w - 2 * pad, f"{share}%"
    wide, tall = len(share) * 18, h >= 85
    svg = ""
    if wide > (inner if tall else inner - side - 10):
        svg = icon(sticker, x + (w - side) / 2, y + (h - side) / 2, side)
    elif not tall:
        svg = icon(sticker, x + pad, y + (h - side) / 2, side) + text(x + pad + side + 10, y + h / 2 + 11, share, app.ink, 30, bold=True)
    else:
        used = side + 10 + len(name) * 12.6
        svg = icon(sticker, x + pad, y + 12, side) + text(x + pad, y + h - 14, share, app.ink, 30, bold=True)
        if used <= inner:
            svg += text(x + pad + side + 10, y + 33, name, app.ink, 21, bold=on)
            if wide + 14 + 7 * 11.4 <= inner:
                svg += text(x + pad + wide + 12, y + h - 14, f"{size:.1f} GB", app.muted, 19)
        else:
            used = side
        if ticked is not None and used + 48 <= inner:
            svg += app.tick(x + w - pad - 25, y + 13, ticked)
    return f'<g opacity="{shown:.3f}">{svg}</g>'


def unread(app, box):
    """What is not read: a pattern and no colour, so that it is never taken for something that can go."""
    x, y, w, h = box
    return (rect(x, y, w, h, app.tint(.04), 9) + f'<clipPath id="unread"><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="9"/></clipPath>'
            f'<path clip-path="url(#unread)" d="{"".join(f"M{x + n * 17.5:g} {y:g}l{-h:g} {h:g}" for n in range(1, int((w + h) / 17.5) + 1))}" stroke="{app.tint(.3, app.muted)}" stroke-width="1.8"/>')


def disk_map(app, t, m, ticked):
    """The map as disk_tiles.blood moves it: it is full from the first moment, its tiles make room for each other, and one after the other opens."""
    depth = bisect_right(POKES[:3], t)
    whole = placed((0, 0, MW - GAP, MH - GAP))

    def still(level):
        items = [(*x[:4], True if ticked and x[0] == "demo.mov" else x[4]) for x in LEVELS[level][1]]
        sizes = [x[3] for x in items]
        return items, boxes(sizes, level, MW - GAP if level else read), shares(sizes if level else [*sizes, CLOSED])

    def lit(item):
        return {"part": 6.1 / item[3], True: 1}.get(item[4], 0)

    read = (MW - GAP) * (1 - CLOSED / (CLOSED + sum(FOUND[-1])))
    rest = placed((read, 0, MW - GAP - read, MH - GAP))
    closed = ("Not read", None, "lockscreen", CLOSED, None)
    if t < SLID:
        beat = min(2, max(0, int((t - START) / BEAT + 1e-6)))

        def seen(when):
            go = part(when, START + BEAT * beat, START + BEAT * (beat + 1))
            sizes = [between(a, b, go) for a, b in zip(FOUND[beat], FOUND[beat + 1])]
            return sizes, boxes(sizes, 0, between(MW - GAP, read, out(part(when, SCAN, SLID))))

        items, now, words = LEVELS[0][1], seen(m)[1], seen(t)
        percent = shares(FOUND[beat + 1] if t < SCAN else [*FOUND[-1], CLOSED])
        parts = []
        if t >= SCAN:
            left = max(b[0] + b[2] for b in now) + GAP
            box = (left, MY + GAP, max(1, MX + MW - GAP - left), MH - GAP * 2)
            parts.append(unread(app, box) + tile_words(app, box, closed, percent[-1], lip=0))
        for i, item in enumerate(items):
            if words[0][i] > .01:
                item = (*item[:3], FOUND[beat + 1][i], None)
                parts.append(tile_box(app, now[i], item[1], not i, i / 6) + tile_words(app, words[1][i], item, percent[i], not i))
        return "".join(parts)

    since = t - POKES[depth - 1] if depth else 9
    if since < .3:
        items, at, percent = still(depth - 1)
        parts = [tile_box(app, at[i], item[1], dim=i / len(at), ticked=lit(item)) + tile_words(app, at[i], item, percent[i]) for i, item in enumerate(items)]
        if depth == 1:
            parts.append(unread(app, rest) + tile_words(app, rest, closed, percent[-1], lip=0))
        grow = out(part(m - POKES[depth - 1], .07, .3))
        parts.append(tile_box(app, [between(a, b, grow) for a, b in zip(at[0], whole)], "developer", bare=True, down=4 if since < .07 else 0))
        return "".join(parts)
    items, at, percent = still(depth)
    parts = []
    if not depth:
        parts.append(unread(app, rest) + tile_words(app, rest, closed, percent[-1], lip=0))
    elif since < .49 + .026 * (len(items) - 1):
        # The opened tile stays below, until what is in it has covered it.
        parts.append(rect(*whole, mix(app.bg, PLACES["developer"][app.light], .3), 9))
    for i, item in enumerate(items):
        late = .026 * (len(items) - 1 - i)
        q = part(m - POKES[depth - 1], .3 + late, .49 + late) if depth else 1
        if q <= 0:
            continue
        k = between(.12, 1, out(q))
        x, y, w, h = at[i]
        box = (x + w * (1 - k) / 2, y + h * (1 - k) / 2, w * k, h * k)
        parts.append(tile_box(app, box, item[1], not i, i / len(at), ticked=lit(item)) + tile_words(app, at[i], item, percent[i], not i, part(q, .55, 1)))
    return "".join(parts)


def storage(t, m):
    """Byte Me drinks gigabytes. They have to go somewhere, and he knows where the Trash is."""
    app = App(66)
    review, bite, full, into = 4.55, 5.3, 6.05, 6.4
    parts = [app.window(WX, WY, WW, WH)]
    line = app.muted
    if t < review:
        depth = bisect_right(POKES[:3], t)
        ticked = t >= POKES[3]
        parts.append(app.bar(IX, WY, IW, page="Storage", hint="Find a file"))
        at = IX
        for i in range(depth + 1):
            words = LEVELS[i][0]
            parts.append(text(at, WY + 76, words, app.ink if i == depth else line, 20, bold=i == depth))
            at += len(words) * 12 + 8
            if i < depth:
                parts.append(text(at, WY + 76, "›", line, 20))
                at += 20
        parts.append(disk_map(app, t, m, ticked))
        beat = min(3, int((t - START) / BEAT + 1.000001)) if t > START else 1
        if t < SCAN:
            parts.append(text(IX + IW, WY + 76, f"Reading {NEAR[beat - 1]}", line, 20, anchor="end"))
        name, size = LEVELS[depth][1][0][0], FOUND[beat][0] if t < SLID else LEVELS[depth][1][0][3]
        parts.append(text(IX, WY + 256, name, app.ink, 20, bold=True) + text(IX + (len(name) + 1) * 12, WY + 256, ABOUT[depth], line, 20, slant=True))
        parts.append(text(IX + IW, WY + 256, f"{size:.1f} GB", app.ink, 20, anchor="end"))
        parts.append(app.line(IX, WY + 266, IW))
        if t >= SLID:
            count, words = ("2", "ticked, 16.7 GB") if ticked else ("1", "ticked, 6.1 GB")
            parts.append(rect(IX, WY + 275, 32, 28, app.accent, 3) + text(IX + 16, WY + 297, count, app.bg, 21, anchor="middle") + text(IX + 42, WY + 297, words, line, 21))
        keys, x = app.keys(IX + IW, WY + 272, "⌘⌫", 34)
        parts.append((keys if t < review - .14 else app.cap(x, WY + 272, "⌘", 34, lit=True, down=3) + app.cap(x + 39, WY + 272, "⌫", 34, lit=True, down=3))
                     + text(x - 12, WY + 297, "Review", app.ink, 21, anchor="end"))
    else:
        parts.append(app.bar(IX, WY, IW, page="Storage"))
        if t < full:
            title, lines = "Move 2 items to the Trash?", ("16.7 GB goes to the Trash. No space is", "free until you empty it.")
        else:
            title, lines = "2 items moved to the Trash", ("16.7 GB is in the Trash and no space is", "free so far.")
        parts.append(text(IX + 6, WY + 86, title, app.ink, 27, bold=True))
        parts += [text(IX + 6, WY + 113 + 24 * i, words, line, 18) for i, words in enumerate(lines)]
        if t < full:
            for i, item in enumerate(LEVELS[3][1][:2]):
                y = WY + 148 + 50 * i
                parts.append(app.row(IX, y, IW, 48, item[0], edge=f"{item[3]:.1f} GB", on=not i, tick=True, sticker=item[2] if t < bite + .02 + .3 * i else None))
                if t >= bite + .02 + .3 * i:
                    # The app leaves the room of the icon; its words do not move.
                    parts[-1] = parts[-1].replace(f'<text x="{IX + 46}"', f'<text x="{IX + 92}"')
            parts.append(app.button(IX + 4, WY + 260, "Move to Trash", "⌘⌫", lit=True, down=3 if bite - .08 <= t < bite + .1 else 0))
            parts.append(app.button(IX + 4 + app.button_w("Move to Trash", "⌘⌫") + 12, WY + 260, "Keep them esc"))
        else:
            swell = 1 + .3 * sum(sin(pi * part(m, into + .2 + .2 * i, into + .38 + .2 * i)) for i in range(2))
            parts.append(app.row(IX, WY + 164, IW, 56, "Empty the Trash…", edge="16.7 GB", on=True))
            parts[-1] = parts[-1].replace(f'<text x="{IX + 10}"', f'<text x="{IX + 60}"')
            side = 40 * swell
            parts.append(icon("trash", IX + 30 - side / 2, WY + 192 - side / 2, side))
            parts.append(app.button(IX + 4, WY + 260, "Empty the Trash…", "↵", lit=True))
            parts.append(app.button(IX + 4 + app.button_w("Empty the Trash…", "↵") + 12, WY + 260, "Not now esc"))
    # He pokes the tiles open, drinks what is ticked, and lets it out into the Trash.
    first, second, trash = (IX + 63, WY + 174), (IX + 63, WY + 222), (IX + 22, WY + 190)
    stops = [stop for at in POKES for stop in ((at, (MX + 34, MY + 58), .1), (at + .2, TIP, .16))]
    beak = reach(m, *stops, (bite, first, .12), (bite + .3, second, .1), (bite + .66, TIP, .16), (into, trash, .12), (into + .72, TIP, .16))
    lump = None
    for i in range(2):
        for when, ends in ((bite + .14 + .3 * i, (1, 0)), (into + .04 + .2 * i, (0, 1))):
            if when < m < when + .17:
                lump = between(*ends, part(m, when, when + .17))
    parts.append(mascot(66, beak, lump=lump))
    for i, sticker in enumerate(("diskmedia", "functions")):
        go = part(m, bite + .02 + .3 * i, bite + .14 + .3 * i)
        if 0 < go < 1:
            side = between(34, 4, go)
            parts.append(icon(sticker, beak[0] - side / 2, beak[1] - side / 2, side))
    return "".join(parts)


def controls(t, m):
    """No Sleep keeps the Mac awake. The display may sleep, so there is only one thing left to see in the dark."""
    app = App(69)
    found, audio, use, awake, start, dark, light, end = .4, 1.75, 2.75, 3.1, 4.5, 4.7, 7.2, 7.4
    parts = [app.window(WX, WY, WW, WH)]

    def rows(y, items, sel, sticker, h=46, hit=0):
        for i, (name, about, edge) in enumerate(items):
            parts.append(app.row(IX, y + h * i, IW, h, name, about, edge, sticker, i == sel, hit=hit))

    def page(name, count, words, act, down=False):
        parts.append(app.bar(IX, WY, IW, page=name, caret=False) + app.foot(IX, WY + 262, IW, count, words, act, pressed=down))

    if t < found or t >= dark + .5:
        parts.append(app.bar(IX, WY, IW, page="System commands", typed="wi-fi") + app.foot(IX, WY + 262, IW, "2", "commands", "View networks"))
        rows(WY + 62, (("Wi-Fi power…", "", "On"),), 9, "wifipower", hit=5)
        rows(WY + 108, (("Wi-Fi networks…", "", "…" if .15 <= t < found else ""),), 0, "wifinetworks", hit=5)
    elif t < audio:
        sel = 0 if t < .95 else 1
        page("Wi-Fi networks", "4", "networks", "Done" if not sel else "Join")
        rows(WY + 62, (("Lantern Lab", "Secured", "Current"), ("Lantern Guest", "Open", "-51 dBm"), ("Moth Cafe", "Open", "-62 dBm"), ("Blue Attic", "Open", "-74 dBm")), sel, "wifinetworks")
    elif t < awake:
        sel = 0 if t < 2.2 else 1
        page("Audio output", "3", "devices", "Done" if not sel else "Use", t >= use)
        rows(WY + 62, (("Desk speakers", "", "Current"), ("Studio headphones", "", ""), ("USB audio interface", "", "")), sel, "audiooutput")
    else:
        sel = min(4, int(max(0, t - awake - .25) / .17))
        first = 1 if sel == 4 else 0
        page("Keep awake", "5", "choices", "Start", t >= start)
        parts.append(text(IX, WY + 73, "Display can sleep. Updating Muỗi ends it.", app.muted, 17, slant=True))
        rows(WY + 82, [(x, "", "") for x in ("15 minutes", "30 minutes", "1 hour", "2 hours", "Until stopped")[first:first + 4]], sel - first, "keepawake", 44)
    if use <= t < awake:
        # What he hears now comes from his own headphones.
        for i in range(3):
            q = part(m, use + .02 + .09 * i, use + .33)
            if 0 < q < 1:
                parts.append(f'<circle cx="82" cy="157" r="{26 + 40 * q:.2f}" fill="none" stroke="{COLOUR[69]}" stroke-width="5" opacity="{1 - q:.3f}"/>')
    parts.insert(0, mascot(69))
    shade = ease(part(t, dark, dark + .16)) * (1 - ease(part(t, light, light + .16)))
    if shade > 0:
        parts.append(rect(0, 0, W, H, "#050409", 0, f'opacity="{shade:.4f}"'))
        # Only the eyes: they look at the words, blink once and look back at you.
        look = 7 * ease(part(m, 5.35, 5.5)) - 7 * ease(part(m, 6.55, 6.7))
        lid = 1 - .94 * sin(pi * part(m, 6.05, 6.23))
        x, y, side = HOME
        eyes = "".join(f'<g transform="translate({cx} {cy}) scale(1 {lid:.4f}) translate({-cx} {-cy})"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{PAPER}"/>'
                       f'<circle cx="{px + look:.2f}" cy="{py}" r="{r}" fill="#ff197e"/><circle cx="{px + 2 + look:.2f}" cy="{py}" r="{r * .54:.2f}" fill="#09080e"/>'
                       f'<circle cx="{px + 4 + look:.2f}" cy="{py - 4}" r="3" fill="{PAPER}"/></g>'
                       for cx, cy, rx, ry, px, py, r in ((152, 141, 28, 25, 160, 144, 13), (213, 133, 24, 23, 219, 136, 12)))
        parts.append(f'<g opacity="{shade:.4f}" transform="translate({x} {y}) scale({side / 332}) translate(6 6)">{eyes}</g>')
        words = ease(part(t, dark + .5, dark + .62)) * (1 - ease(part(t, light - .15, light)))
        if words > 0:
            parts.append(f'<g opacity="{words:.4f}">' + label(550, 158, "Display: asleep.", 38, "#77737f"))
            again = ease(part(t, dark + 1, dark + 1.12))
            parts.append(f'<g opacity="{again:.4f}">' + label(550, 214, "Mac: awake.", 38, COLOUR[69]) + "</g></g>")
    return "".join(parts)


def undo(t, m):
    """Ctrl Freak reaches for ⌘Z, and his beak finds esc first. It stays on his nose until the note is whole again."""
    app = App(70)
    erase, esc, again, press, spit, end = .6, 1.55, 2.75, 3.7, 5.2, 5.6
    parts = []
    gone = max(0, min(9, int((t - erase) / .055) + 1)) if erase <= t < press else 0
    if t < esc or t >= again:
        parts.append(app.window(WX, WY, WW, 226) + app.mask(WX, WY) + text(IX + 52, WY + 33, "Set list", app.accent, bold=True))
        x = IX + IW
        for sign in ("esc", "+"):
            keys, x = app.keys(x, WY + 8, [sign])
            parts.append(keys)
            x -= 12
        parts.append(app.line(IX, WY + 51, IW))
        for i, words in enumerate(("Itchy Intro", "Buzz Off", "Last Bite"[:9 - gone])):
            y = WY + 60 + 52 * i
            parts.append(app.tick(IX + 14, y + 13, False) + text(IX + 54, y + 35, words, app.ink, 27))
            if i == 2:
                parts.append(rect(IX, y + 12, 2.5, 28, app.muted) + rect(IX + 56 + len(words) * 16.2, y + 11, 3, 31, app.accent))
    elif t >= esc + .22:
        parts.append(label(550, 146, "Oops.", 64, COLOUR[70]))
    # The keys on his desk.
    kx, ky, kh = 326, 256, 66
    on_nose = esc <= m < spit
    back = part(m, spit, end)
    wide = app.cap_w("esc", kh)
    held = press - .02 <= t < press + .2
    parts.append(rect(kx + 2, ky + 10, wide - 4, kh - 10, "#1d1a26", 8))
    parts.append(app.cap(kx + wide + 14, ky, "⌘", kh, lit=held, down=6 if held else 0) + app.cap(kx + wide + 14 + kh + 6, ky, "Z", kh, lit=held, down=6 if held else 0))
    parts.append(label(kx + wide + 14 + 2 * kh + 26, ky + 45, "Undo", 32, COLOUR[70] if press <= t < end else "#77737f", "start"))
    # He reaches for the keys. The second time he has the wrong one on his nose.
    esc_at = (kx + wide * .34, ky + kh / 2)
    beak = reach(m, (esc, esc_at, .14), (esc + .95, TIP, .24), (press, (esc_at[0] + 44, esc_at[1] - 16), .14), (press + .42, TIP, .22),
                 (spit - .08, (TIP[0] - 14, TIP[1] - 22), .14), (spit + .08, TIP, .12))
    parts.append(mascot(70, beak))
    if on_nose:
        x, y = beak[0] - wide * .34, beak[1] - kh / 2
    elif 0 < back < 1:
        x, y = between(TIP[0] - wide * .34, kx, ease(back)), between(TIP[1] - kh / 2, ky, back) - 74 * sin(pi * back)
    else:
        x, y = kx, ky
    parts.append(app.cap(x, y, "esc", kh))
    return "".join(parts)


# Name, mascot, scene, seconds, the moment that says it all in one picture, and when art moves too fast to be read.
STORIES = {"background": (68, background, 7.0, 5.44, ((1.12, 1.6), (4.4, 4.58), (4.8, 5.05), (5.28, 5.62))), "storage": (66, storage, 8.0, 4.12, ((.05, 1.58), *((at - .1, at + .46) for at in POKES))),
           "system-controls": (69, controls, 7.4, 4.4, ((2.77, 3.08), (4.7, 4.88), (7.2, 7.37))), "notes-undo": (70, undo, 6.0, 4.6, ())}


def picture(work, name, svg):
    path = work / name
    path.with_suffix(".svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}">'
        f'<rect width="{W}" height="{H}" fill="{GROUND}"/>{svg}</svg>')
    run(["rsvg-convert", "-o", path, path.with_suffix(".svg")], check=True)
    pixels = np.asarray(Image.open(path).convert("RGB"))
    path.unlink()
    path.with_suffix(".svg").unlink()
    return pixels


def moment(work, i, seen):
    """One frame: the mean of what the shutter saw."""
    shots = [picture(work, f"{i}-{k}.png", svg) for k, svg in enumerate(dict.fromkeys(seen))]
    if len(shots) == 1:
        return shots[0]
    return np.round(np.mean(np.stack(shots).astype(np.float32), axis=0)).astype(np.uint8)


def webp(pixels, **how):
    file = BytesIO()
    Image.fromarray(pixels).save(file, "WEBP", **how)
    return file.getvalue()


def pack(work, path, frames):
    """Writes the frames as one WebP. Each holds only what changed, without loss. `soft` frames may lose a little."""
    seen, args, delays = None, [], []
    for i, (pixels, delay, soft) in enumerate(frames):
        fresh = np.ones((H, W), bool) if seen is None else (pixels != seen).any(axis=2)
        if not fresh.any():
            delays[-1] += delay
            continue
        rows, cols = np.flatnonzero(fresh.any(axis=1)), np.flatnonzero(fresh.any(axis=0))
        top, left, low, right = rows[0] // 2 * 2, cols[0] // 2 * 2, rows[-1] + 1, cols[-1] + 1
        piece = pixels[top:low, left:right]
        if soft:
            # What did not change is left out, so the ground keeps its colour to the bit.
            alpha = np.where(fresh[top:low, left:right], 255, 0).astype(np.uint8)
            data = min(webp(np.dstack([piece, alpha]), quality=82, method=6), webp(np.dstack([piece, alpha]), lossless=True, quality=90, method=6), key=len)
            seen = seen.copy()
            drawn = np.asarray(Image.open(BytesIO(data)).convert("RGBA"))
            seen[top:low, left:right] = np.where(drawn[..., 3:] == 255, drawn[..., :3], seen[top:low, left:right])
        else:
            alpha = np.where(fresh[top:low, left:right], 255, 0).astype(np.uint8)
            data = min(webp(piece, lossless=True, quality=90, method=6), webp(np.dstack([piece, alpha]), lossless=True, quality=90, method=6), key=len)
            seen = pixels
        shot = work / f"piece-{i}.webp"
        shot.write_bytes(data)
        args.append((shot, left, top))
        delays.append(delay)
    listed = [x for (shot, left, top), delay in zip(args, delays) for x in ("-frame", shot, f"+{delay}+{left}+{top}+0+b")]
    run(["webpmux", *listed, "-loop", "0", "-o", path], check=True, capture_output=True)
    return len(args)


def tell(work, target, name, keep):
    number, scene, seconds, best, quick = STORIES[name]
    count = round(seconds * FPS)
    todo = []
    melts = scene(0, 0) != scene((count - 1) / FPS, (count - 1) / FPS)
    for i in range(count - MELT if melts else count):
        t = i / FPS
        seen = [scene(t, t + (k / STEPS - .5) * SHUTTER / FPS) for k in range(STEPS)]
        delay = (17, 16, 17)[i % 3]
        if todo and todo[-1][0] == seen and len(set(seen)) == 1:
            todo[-1][1] += delay
        else:
            todo.append([seen, delay, any(a <= t < b for a, b in quick), i])
    with ThreadPoolExecutor(max_workers=3) as pool:
        shots = list(pool.map(lambda x: moment(work, x[3], x[0]), todo))
    if melts:
        first, last = shots[0].astype(np.float32), shots[-1].astype(np.float32)
        for i in range(count - MELT, count):
            go = ease((i - count + MELT + 1) / (MELT + 1))
            shots.append(np.round(last + (first - last) * go).astype(np.uint8))
            todo.append([None, (17, 16, 17)[i % 3], True, i])
    path = target / f"clip-{name}.webp"
    pieces = pack(work, path, [(shot, delay, soft) for shot, (_, delay, soft, _) in zip(shots, todo)])
    Image.fromarray(picture(work, "still.png", scene(best, best))).save(target / f"clip-{name}-still.webp", "WEBP", quality=93, method=6)
    if keep:
        folder = target / name
        folder.mkdir(exist_ok=True)
        for shot, (_, _, _, i) in zip(shots, todo):
            Image.fromarray(shot).save(folder / f"{i:04}.png")
    print(f"clip-{name}.webp  {sum(x[1] for x in todo) / 1000:.2f} s  {pieces} pictures  {path.stat().st_size / 1000:.0f} KB", flush=True)


if __name__ == "__main__":
    names = [x for x in sys.argv[2:] if not x.startswith("--")] or list(STORIES)
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        for number in COLOUR:
            whole = (PUNK / f"M{number}.svg").read_text()
            (work / "bare.svg").write_text(re.sub(r'<path d="(M202 152L301 186L198 162Z|M215 159L253 172)"[^>]*/>', "", whole))
            for source, end in ((PUNK / f"M{number}.svg", ""), (work / "bare.svg", "-bare")):
                run(["rsvg-convert", "-w", str(HOME[2]), "-o", work / f"M{number}{end}.png", source], check=True)
            (work / f"M{number}-app.svg").write_bytes((PUNK / f"M{number}-app.svg").read_bytes())
        for name in names:
            tell(work, target, name, "--frames" in sys.argv)
