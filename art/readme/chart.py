"""Draws the file search chart as two SVGs. One engraved line is 10 ms, and the curtain opens at real speed.

Usage: chart.py OUT [FONTS]. OUT is a folder. FONTS is the folder with JetBrainsMono-Bold.ttf and JetBrainsMono-Regular.ttf, ~/Library/Fonts when left out.
The numbers come from the raw results in bench/file-search.
Text becomes outlines, because a picture in a README cannot load a font.
"""
import csv
import pathlib
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

OUT = pathlib.Path(sys.argv[1])
RESULTS = pathlib.Path(__file__).resolve().parents[2] / "bench/file-search/results"
FOLDER = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path.home() / "Library/Fonts"
FONTS = {w: TTFont(FOLDER / f"JetBrainsMono-{w}.ttf") for w in ("Bold", "Regular")}
GROUND, INK, MUTED, BLOOD = "#0a0a0a", "#edece7", "#9b9a95", "#e8203f"
MS_A_LINE, LOOP = 10, 10.0


def measured():
    tools = {r[0]: float(r[1]) for r in csv.reader(open(RESULTS / "tools-1m.csv")) if r[0] != "tool"}
    pick = lambda start: next(v for k, v in tools.items() if k.startswith(start))
    own = next(l for l in open(RESULTS / "muoi-1m.txt") if l.startswith("key_ms"))
    return [("Muỗi", "", float(own.split(",")[1])), ("fzf", "list ready", pick("fzf")),
            ("fd", "", pick("fd -uu -i")), ("fd + fzf", "", pick("fd -uu . |"))]


def text(s, x, y, size, fill, weight="Bold", anchor="start"):
    font = FONTS[weight]; glyphs, cmap, k = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    width = sum(glyphs[cmap[ord(c)]].width for c in s) * k
    x -= {"start": 0, "end": width, "middle": width / 2}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for c in s:
        g = glyphs[cmap[ord(c)]]; g.draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def ring(x, y, h, thick, bulge):
    """One line of the engraving: it goes round the bar, so it bends, and it is heavy in the light and thin at the edge."""
    a, b = bulge, bulge + thick * 2
    return f"M{x:.2f} {y}q{a:.2f} {h / 2} 0 {h}q{b:.2f} {-h / 2} 0 {-h}z"


def bar(x, y, h, step, ms):
    n = round(ms / MS_A_LINE)
    return "".join(ring(x + i * step, y, h, step * .52, h * .16) for i in range(n)), x + n * step


def label(ms):
    return f"{ms:,.1f} ms" if ms < 10 else f"{ms:,.0f} ms"


def draw(name, w, h, x0, step, rows, head, foot, bar_h, narrow):
    seconds = max(r[2] for r in rows) / 1000 + .36
    travel, go = seconds * 1000 / MS_A_LINE * step, 30  # the full chart first, so a still copy is never empty
    done = go + seconds / LOOP * 100
    still, moving = [], []
    for title, note, ms, y in rows:
        own = title == "Muỗi"
        if narrow:
            still += [text(title, 32, y - 18, 30, INK), text(label(ms), w - 32, y - 18, 30, INK, anchor="end")]
            if note: still.append(text(note, 32 + 18 * len(title) + 18, y - 18, 22, MUTED, "Regular"))
        else:
            still.append(text(title, 48, y + bar_h / 2 + (2 if note else 10), 28, INK))
            if note: still.append(text(note, 48, y + bar_h / 2 + 26, 18, MUTED, "Regular"))
        if own:
            still.append(f'<path fill="{BLOOD}" d="{ring(x0, y, bar_h, step * .52, bar_h * .16)}"/>')
            if not narrow: still.append(text(label(ms), x0 + 34, y + bar_h / 2 + 10, 28, INK))
            continue
        lines, end = bar(x0, y, bar_h, step, ms)
        moving.append(f'<path fill="{INK}" d="{lines}"/>')
        if not narrow: moving.append(text(label(ms), end + 24, y + bar_h / 2 + 10, 28, INK))
    top, bottom = rows[1][3], rows[-1][3] + bar_h
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">
<title>One search in 1,000,004 files, middle of all runs: Muỗi 0.9 ms, fzf 693 ms, fd 1,025 ms, fd and fzf 1,669 ms</title>
<style>
.c{{transform:translateX({travel:.0f}px)}}.p{{display:none}}
@media (prefers-reduced-motion:no-preference){{
.p{{display:inline}}.c{{animation:c {LOOP}s linear infinite}}.m{{animation:m {LOOP}s linear infinite}}
@keyframes c{{0%,28.9%{{transform:translateX({travel:.0f}px)}}29%,{go}%{{transform:translateX(0)}}{done:.2f}%,100%{{transform:translateX({travel:.0f}px)}}}}
@keyframes m{{0%,24%{{opacity:1}}28.8%,29%{{opacity:0}}29.1%,100%{{opacity:1}}}}}}
</style>
<clipPath id="r"><rect width="{w}" height="{h}" rx="12"/></clipPath><clipPath id="b"><rect x="{x0 - 2}" y="{top - 4}" width="{w - x0 + 2}" height="{bottom - top + 8}"/></clipPath>
<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="{GROUND}"/>
{"".join(head)}{"".join(still)}
<g clip-path="url(#b)"><g class="m">{"".join(moving)}</g><rect class="c" x="{x0 - 2}" y="{top - 4}" width="{w + 400}" height="{bottom - top + 8}" fill="{GROUND}"/></g>
{"".join(foot)}</g></svg>'''
    (OUT / name).write_text(svg)
    # The same picture with nothing that moves, for people who turned motion off: a browser may not tell a picture about it.
    still_svg = svg[:svg.index("@media")] + svg[svg.index("</style>"):]
    (OUT / name.replace(".svg", "-still.svg")).write_text(still_svg)


OUT.mkdir(parents=True, exist_ok=True)
data = measured(); print(data)
draw("search-chart.svg", 1280, 500, 240, 4.98, [(*r, 118 + 84 * i) for i, r in enumerate(data)],
     [text("One search, a million files", 48, 66, 32, INK)],
     [text("One white line is 10 ms.", 48, 464, 20, MUTED, "Regular"), '<g class="p">', text("It plays at real speed.", 348, 464, 20, MUTED, "Regular"), "</g>"], 60, False)
draw("search-chart-narrow.svg", 640, 716, 32, 3.42, [(*r, 176 + 126 * i) for i, r in enumerate(data)],
     [text("One search, a million files", 32, 68, 32, INK)],
     [text("One white line is 10 ms.", 32, 652, 23, MUTED, "Regular"), '<g class="p">', text("Plays at real speed.", 32, 684, 23, MUTED, "Regular"), "</g>"], 62, True)
