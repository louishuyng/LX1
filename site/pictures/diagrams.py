"""Draw the eleven diagrams of the docs as short silent films: python3 site/pictures/diagrams.py [NAME …] [--again].

Without a name it draws all of them. A film that is already drawn is skipped unless site/redraw.txt names it or --again is there.
Each one is a page of HTML made from the parts in site/scenes.py. diagrams.js puts the page at an exact moment, headless
Chrome photographs every frame, and ffmpeg and cwebp write
  site/clips/NAME.mp4 and NAME.webp       560 × 520 at twice the pixels
  site/clips/NAME-s.mp4 and NAME-s.webp   384 × 352 for phones, at two and a half times
The still is the end of the film. What was drawn goes into drawn.json, and its lines leave site/redraw.txt.

It needs ffmpeg, cwebp and Google Chrome ($CHROME names another one). No window opens and nothing is loaded from the
network. Every word in a film comes from the page that shows it, so draw the film again when that page changes.
"""
import argparse
import base64
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
PICTURES = ROOT / "site/pictures"
CLIPS = ROOT / "site/clips"
sys.path[:0] = [str(ROOT / "site"), str(PICTURES)]

from draw import digest  # noqa: E402
from scenes import KEY, Parts, units  # noqa: E402

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
RATE = 60
DESK, PHONE = (560, 520, 2), (384, 352, 2.5)  # points wide, points high, pixels in a point


def data(path):
    kind = {".woff2": "font/woff2", ".webp": "image/webp", ".png": "image/png"}[path.suffix]
    return "data:%s;base64,%s" % (kind, base64.b64encode(path.read_bytes()).decode())


def picture(name):
    m = re.fullmatch(r"store/([a-z0-9-]+)\.png", name)
    return data(ROOT / "extensions" / m[1] / "icon.png" if m else ROOT / "site/art" / name)


class Film:
    """The moves of one film, one after the other. Each verb is in diagrams.js. `do` goes on when its move is over and
    `also` starts together with the last one."""

    def __init__(self, phone):
        self.phone, self.at, self.last, self.moves = phone, 500, 500, []
        self.p = Parts(lambda name: (ROOT / "site/art" / name).read_text(), picture)

    def do(self, verb, what, ms=420, rest=120, **more):
        self.last = self.at
        self.moves.append([verb, what, self.at, ms, more])
        self.at += ms + rest

    def also(self, verb, what, ms=420, late=0, **more):
        self.moves.append([verb, what, self.last + late, ms, more])

    def wait(self, ms):
        self.at += ms

    def key(self, k):
        return '<kbd class="bigkey">%s</kbd>' % (self.p.icon(KEY[k], 20, grid=48) if k in KEY else k)


def lines(*rows):
    return "".join('<p class="ln">%s</p>' % r for r in rows)


def wires(*paths, under=()):
    """(class, from, to, bend) of each line between two parts, and (class, part) of each bracket below one. diagrams.js
    finds where they are."""
    return '<svg class="wires" aria-hidden="true">%s%s</svg>' % (
        "".join('<path class="%s" data-from="%s" data-to="%s" data-bend="%d"/>' % p for p in paths),
        "".join('<path class="%s" data-under="%s"/>' % p for p in under))


# ---- The films. What each one says is in the page of docs/ that shows it.
def debug(f):
    """One event goes down a pipe into the program. Its answer and its notes leave through two others."""
    event = ('{"on":"pick",', '"screen":"words","id":"hello",', '"action":"read"}') if f.phone else ('{"on":"pick","screen":"words",', '"id":"hello","action":"read"}')
    shell = ["printf '%s\\n' '<b>" + event[0] + "</b>", *("<b>%s</b>" % e for e in event[1:])]
    shell[-1] += "' |"
    shell += ["/usr/bin/ruby", "extensions/_template/main.rb"] if f.phone else ["/usr/bin/ruby extensions/_template/main.rb"]
    f.do("type", ".shell", 1700, 250)
    f.do("line", ".w-in", 420)
    f.also("show", ".l-in", 300)
    f.do("run", ".d-in", 620, 0, on=".w-in")
    f.do("to", ".prog", 260, 300, css={"borderColor": ["var(--card)", "var(--info)"]})
    f.do("line", ".w-out", 420)
    f.do("run", ".d-out", 620, 0, on=".w-out")
    f.do("show", ".out .json", 420, 60)
    f.do("show", ".out .why", 420, 500)
    f.do("line", ".w-err", 420)
    f.do("run", ".d-err", 620, 0, on=".w-err")
    f.do("show", ".err .json", 420, 60)
    f.do("show", ".err .why", 420)
    return '''<div class="card shell">%s</div><div class="prog">%s<b>main.rb</b></div><span class="tag l-in">stdin</span>
        <div class="card out"><p class="name good">stdout</p><div class="json">%s</div><p class="why">The answer.<br>LX1 draws it.</p></div>
        <div class="card err"><p class="name bad">stderr</p><div class="json">%s</div><p class="why">%s</p></div>%s<i class="dot d-in"></i><i class="dot d-out"></i><i class="dot d-err"></i>''' % (
        lines(*shell), f.p.icon("Extensions", 24), lines('{"show":"page",', '"title":"hello",…}'), lines("looking up hello"),
        "Your own notes. LX1<br>shows the last one if<br>no answer comes." if f.phone else "Your own notes. No answer?<br>LX1 shows the last line.",
        wires(("w-in", ".shell b", ".prog t", 0), ("w-out", ".prog l", ".out t", 1), ("w-err", ".prog r", ".err t", 1)))


def publish(f):
    """The way of a pull request as git draws it: a line leaves main, does its steps and comes back."""
    steps = [("Fork the repository", "Clone your fork and run <code>make toolchain</code>."),
             ("<code>make extension id=my-tool</code>", "It copies the template."),
             ("Write your program", "Fill in <code>lx1.json</code>, the README and the changelog."),
             ("<code>make try id=my-tool</code>", "Open LX1 and type the name."),
             ("Draw <code>icon.png</code>, fill <code>shots/</code>", "Use made-up data."),
             ("<code>make check-extension id=my-tool</code>", "<code class=\"good\">extensions/my-tool is ready</code>"),
             ("Open a pull request", "It changes only your folder."),
             ("Attach a short video", "One task and its result."),
             ("A merge puts it in the store", "A person reads it first, usually within two weeks.")]
    top, gap = (28, 37) if f.phone else (40, 55)
    main, own = (24, 56) if f.phone else (48, 96)
    y = [top + k * gap for k in range(9)]
    dots, words = [], []
    for k, (name, more) in enumerate(steps):
        x = main if k in (0, 8) else own
        dots.append('<i class="node n%d%s" style="left:%dpx;top:%dpx">%s</i>' % (k, " home" if k in (0, 8) else "", x, y[k], f.p.icon("Store", 22) if k == 8 else ""))
        words.append('<div class="step s%d" style="left:%dpx;top:%dpx"><p>%s</p>%s</div>' % (k, own + (20 if f.phone else 30), y[k], name, "" if f.phone else "<small>%s</small>" % more))
    half = gap / 2
    paths = ['<path class="trunk" d="M%d %dV%d"/>' % (main, y[0], y[8]),
             '<path class="b1" d="M%d %dC%d %d %d %d %d %d"/>' % (main, y[0], own, y[0], own, y[0] + half / 2, own, y[1])]
    paths += ['<path class="b%d" d="M%d %dV%d"/>' % (k, own, y[k - 1], y[k]) for k in range(2, 8)]
    paths.append('<path class="b8" d="M%d %dC%d %d %d %d %d %d"/>' % (own, y[7], own, y[8] - half / 2, own, y[8], main + 20, y[8]))
    f.do("pop", ".n0", 300, 0)
    f.do("show", ".s0", 380, 200)
    for k in range(1, 9):
        f.do("line", ".b%d" % k, 280, 0)
        f.do("pop", ".n%d" % k, 220, 0)
        f.do("show", ".s%d" % k, 320, 360 if k == 5 else 90)
    return '<svg class="wires" aria-hidden="true">%s</svg>%s%s' % ("".join(paths), "".join(dots), "".join(words))


def events(f):
    """LX1 and the program as two lines that talk. A key sends a line to the right, and its answer has the same number."""
    def json(text, n=0):
        return text.replace("N", '<b class="n%d">"n":%d</b>' % (n, n))
    rows = [("go", "k1", "↵", [json('{"on":"open",N}', 1)], "You open the extension."),
            ("come", "k2", "", [json('{"show":"list",…,N}', 1)], ""),
            ("go", "k3", "↵", ['{"on":"pick","screen":"all",', json('"id":"1","action":"read",N}', 2)], "You press read on 5000 node."),
            ("come", "k4", "", [json('{"show":"page",…,N}', 2)], ""),
            ("go", "k5", "esc", ['{"on":"back","screen":"all"}'], "You go back. This needs no answer.")]
    tops = (76, 126, 198, 248, 300) if f.phone else (122, 196, 292, 366, 444)
    left, right, wide = (34, 356, 384) if f.phone else (64, 500, 560)
    html, paths = [], []
    for (way, name, key, text, why), y in zip(rows, tops):
        a, b = (left + (28 if key == "esc" else 22), right - 8) if way == "go" else (right, left + 8)
        tip = -7 if way == "go" else 7
        paths.append('<path class="arrow %s %s" d="M%d %dH%d"/><path class="tip %s %s-tip" d="M%d %dL%d %dL%d %d"/>' % (
            way, name, a, y, b, way, name, b + tip, y - 6, b, y, b + tip, y + 6))
        html.append('<div class="say %s %s-t" style="bottom:calc(100%% - %dpx)">%s</div>' % (way, name, y - 6, lines(*text)))
        if key:
            html.append('<span class="at %s-k" style="left:%dpx;top:%dpx">%s</span>' % (name, left, y, f.key(key)))
        if why and (not f.phone or name == "k5"):
            html.append('<p class="why %s-w" style="top:%dpx">%s</p>' % (name, y + 8, "This needs no answer." if f.phone else why))
    for name in ("k1", "k2", "k3", "k4", "k5"):
        asks = name in ("k1", "k3", "k5")
        if asks:
            f.do("pop", ".%s-k" % name, 300, 60)
            f.do("press", ".%s-k" % name, 220, 0)
        f.do("line", "." + name, 420, 0)
        f.do("to", ".%s-tip" % name, 60, 0, css={"opacity": [0, 1]})
        f.do("show", ".%s-t" % name, 360, 60, dy=0, dx=-10 if asks else 10)
        if asks and (not f.phone or name == "k5"):
            f.do("show", ".%s-w" % name, 320, 60)
        f.wait(160 if asks else 340)
    return '''<div class="who" style="left:%dpx">%s</div><div class="who you" style="right:%dpx"><b>Your program</b>%s</div>
        <svg class="wires" aria-hidden="true"><path class="life" d="M%d %dV%d"/><path class="life" d="M%d %dV%d"/>%s</svg>%s''' % (
        left - 16, f.p.svg("wordmark.svg", 52, box="0 0 168 80").replace("height:52u", "height:25u"), wide - right - 14, f.p.icon("Extensions", 26), left, 46 if f.phone else 68, 336 if f.phone else 490,
        right, 46 if f.phone else 68, 336 if f.phone else 490, "".join(paths), "".join(html))


def header(f):
    """A light goes down the script. What it finds in a line flies into the part of LX1 that the line makes."""
    f.do("show", ".lane", 1, 0, dy=0)
    for part, glow in (("name", "g-title"), ("ask", "g-arg")):
        f.do("to", "." + glow, 300, 160, css={"opacity": [0, 1]})
        f.do("fly", ".to-" + part, 760, 120, **{"from": ".from-" + part})
        if part == "name":
            f.do("show", ".lane .kind", 320, 200, dy=0)
        else:
            f.do("hide", ".to-ask", 160, 0)
            f.do("type", ".typed45", 420, 260)
        f.do("to", "." + glow, 240, 80, css={"opacity": [1, 0]})
    f.do("to", ".g-mode", 300, 160, css={"opacity": [0, 1]})
    f.do("show", ".lane .all", 360, 240, dy=0)
    f.do("to", ".g-echo", 300, 160, css={"opacity": [0, 1]})
    f.do("fly", ".to-echo", 760, 120, **{"from": ".from-echo"})
    f.do("to", ".to-echo .one", 200, 0, css={"opacity": [1, 0]})
    f.do("show", ".to-echo .got", 300, 200, dy=0)
    f.do("to", ".glow", 300, 0, css={"opacity": 0})
    script = [("", "#!/bin/bash"), ("g-title", '# @raycast.title <b class="from-name">Tea Timer</b>'), ("g-mode", "# @raycast.mode <b>fullOutput</b>"),
              ("g-arg", '# @raycast.argument1 { "type": "text",'), ("", '&nbsp; "placeholder": "<b class="from-ask">time (3m or 45s)</b>" }'),
              ("", "&nbsp;"), ("g-echo", 'echo "<b class="from-echo">You typed $1.</b>"')]
    return '''<div class="card script">%s</div>
        <div class="lane l1"><code>title</code><div class="bit row1">%s<b class="to-name">Tea Timer</b><em class="kind">Function</em></div></div>
        <div class="lane l2"><code>argument1</code><div class="bit field"><span class="to-ask">time (3m or 45s)</span><b class="typed45">45s</b></div></div>
        <div class="lane l3"><code>mode</code><div class="bit page1"><b class="to-echo">You typed <span class="swap45"><span class="one">$1.</span><span class="got">45s.</span></span></b><em class="all">All of it</em></div></div>''' % (
        "".join('<p class="ln">%s%s</p>' % ('<i class="glow %s"></i>' % g if g else "", t) for g, t in script), f.p.icon("Functions", 26))


def limits(f):
    """Three gauges fill up to the same mark and cross it. Each one ends in its own way."""
    gauges = (("time", "Time to answer", "5", 0, 6, 1, "warning", "You wait, or you stop it."),
              ("rows", "Rows in a list", "1,000", 0, 1200, 0, "danger", "The previous screen stays."),
              ("mem", "Memory", "1 GiB", 0, 1.2, 1, "danger", "LX1 stops the program."))
    html = []
    for name, what, most, low, high, digits, tone, end in gauges:
        html.append('''<div class="gauge %s %s"><p class="what">%s</p><p class="num"><b class="c-%s">0</b>%s</p><div class="tank"><i class="full"></i><i class="full over"></i><span class="mark"></span></div>
            <p class="most">%s</p><p class="end">%s</p></div>''' % (name, tone, what, name, {"time": " s", "mem": " GiB"}.get(name, ""), most + {"time": " seconds", "rows": " rows"}.get(name, ""), end))
        slow = 1900 if name == "time" else 1350
        shut = "inset(0 100% 0 0)" if f.phone else "inset(100% 0 0 0)"
        f.do("to", ".%s .full:not(.over)" % name, slow, 0, css={"clipPath": [shut, "inset(0)"]}, ease="linear")
        f.also("count", ".c-" + name, round(slow * 1.2), **{"from": low, "to": high, "digits": digits})
        f.do("to", ".%s .over" % name, round(slow * .2), 60, css={"clipPath": [shut, "inset(0)"]}, ease="linear")
        f.do("show", ".%s .end" % name, 380, 360)
    f.do("show", ".rest", 420)
    more = ("100 fields", "200 actions", "1 MiB a line") if f.phone else ("100 fields", "200 actions", "5,000 letters", "1 MiB a line")
    return '<div class="gauges">%s</div><p class="rest">%s</p>' % ("".join(html), "".join("<span>%s</span>" % m for m in more))


def manifest(f):
    """A plan of the file: a measure line goes from each field to what it means, and the command comes apart below."""
    notes = (("lx1", '"lx1": <b>1</b>,', "The format"), ("id", '"id": <b>"hello"</b>,', "The folder name"), ("title", '"title": <b>"Hello"</b>,', "The name to type"),
             ("about", '"about": <b>"Says hello"</b>,', "One line about it"))
    rows = "".join('<p class="ln r-%s"><span class="e-%s">&nbsp; %s</span><em class="m-%s">%s</em></p>' % (n, n, code, n, note) for n, code, note in notes)
    run_ = ['&nbsp; "run": [<b>"/usr/bin/python3"</b>,', '&nbsp; &nbsp; &nbsp; &nbsp; &nbsp;<b>"hello.py"</b>]'] if f.phone else ['&nbsp; "run": [<b>"/usr/bin/python3"</b>, <b>"hello.py"</b>]']
    for name, _, _ in notes:
        f.do("line", ".w-" + name, 380, 0)
        f.do("show", ".m-" + name, 320, 170, dy=0, dx=-6)
    f.do("to", ".g-run", 300, 200, css={"opacity": [0, 1]})
    for part in ("prog", "arg"):
        f.do("show", ".p-" + part, 400, 0, dy=-14)
        f.do("line", ".u-" + part, 360, 0)
        f.do("show", ".t-" + part, 280, 200, dy=0)
    f.do("show", ".p-dir", 400, 200, dy=-14)
    f.do("show", ".p-own", 360, 0, dy=-14)
    f.do("line", ".u-own", 360, 0)
    f.do("show", ".t-own", 280, dy=0)

    gap = 4 if f.phone else 8

    def piece(name, text, label):
        return '<span class="piece"><code class="p-%s">%s</code>%s</span>' % (name, text, '<small class="t-%s">%s</small>' % (name, label) if label else "")
    return '<div class="card file"><p class="ln">{</p>%s%s<p class="ln">}</p></div>%s<div class="cmd">%s%s</div><div class="cmd in">%s%s</div>' % (
        rows, "".join('<p class="ln">%s%s</p>' % ('<i class="glow g-run"></i>' if k == 0 else "", r) for k, r in enumerate(run_)),
        wires(*(("w-" + n, ".e-%s r %d" % (n, gap), ".m-%s l %d" % (n, gap), 0) for n, _, _ in notes), under=[("u-" + n, ".p-" + n) for n in ("prog", "arg", "own")]),
        piece("prog", "/usr/bin/python3", "the program"), piece("arg", "hello.py", "its argument"),
        piece("dir", "~/.config/lx1/extensions/", ""), piece("own", "hello", "the id"))


def prepare(f):
    """A tray with six places. Each file falls into its own, and then one command goes over all of them."""
    def art(name):
        bar = '<i style="width:%d%%"></i>'
        return {"lx1": "<b>{ }</b>", "main": '<span class="bars code">%s</span>' % "".join(bar % w for w in (46, 78, 62, 34)),
                "icon": '<span class="square">%s</span>' % f.p.icon("Extensions", 30), "readme": '<span class="bars">%s</span>' % "".join(bar % w for w in (52, 100, 92, 70)),
                "log": "<b>## 1.0</b>", "shots": '<span class="shot"><i></i><i></i><i></i></span>'}[name]
    files = (("lx1", "lx1.json", "name, version, command"), ("main", "main.rb", "your program"), ("icon", "icon.png", "512 × 512"),
             ("readme", "README.md", "200 to 5,000 characters"), ("log", "CHANGELOG.md", "what this version brings"), ("shots", "shots/1.json", "a made-up screen"))
    for name, _, _ in files:
        f.do("show", ".f-" + name, 440, 190, dy=-26)
    f.do("show", ".shell", 300, 60)
    f.do("type", ".shell .cmd1", 900, 240)
    for name, _, _ in files:
        f.do("pop", ".f-%s .ok" % name, 200, 0)
    f.wait(160)
    f.do("show", ".shell .good", 360, dy=0)
    tick = '<svg class="ok" viewBox="0 0 18 18" aria-hidden="true"><path d="M3.5 9.5l3.7 3.7L14.5 5"/></svg>'
    return '<p class="folder">%s<b>extensions/my-tool</b></p><div class="tray">%s</div><div class="card shell"><p class="ln cmd1">make check-extension id=my-tool</p><p class="ln good">extensions/my-tool is ready</p></div>' % (
        f.p.icon("Files", 26), "".join('<div class="slot"><div class="paper f-%s"><span class="art">%s</span><b>%s</b><small>%s</small>%s</div></div>' % (n, art(n), name, about, tick) for n, name, about in files))


def privacy(f):
    """A map with a border. Three things cross it, each through its own gate, and the rest stays."""
    lanes = (("improve", "Improve", "the text you select", "OpenAI", "", f.p.caps("⌥I")),
             ("ask", "Ask", "the question you type", "OpenAI" if f.phone else "OpenAI or", "or Anthropic" if f.phone else "Anthropic", f.p.caps("↵")),
             ("update", "Updates", "is there a newer one?", "GitHub", "sees your IP" if f.phone else "sees your IP address", '<span class="caps clock">%s15 min</span>' % ("" if f.phone else "every ")))
    html = []
    for name, what, sends, to, more, gate in lanes:
        html.append('<div class="lane v-%s"><div class="from"><b>%s</b><small>%s</small></div><span class="gate">%s</span><div class="dest"><b>%s</b>%s</div></div>' % (
            name, what, sends, gate, to, "<small>%s</small>" % more if name == "update" else "<b>%s</b>" % more if more else ""))
        f.do("show", ".v-%s .from" % name, 340, 40)
        f.do("pop", ".v-%s .gate" % name, 260, 60)
        f.do("press", ".v-%s .gate" % name, 200, 0)
        f.do("line", ".w-" + name, 420, 0)
        f.do("run", ".d-" + name, 640, 0, on=".w-" + name)
        f.do("show", ".v-%s .dest" % name, 340, 160, dy=0, dx=-8)
    f.do("show", ".stay .name", 340, 60)
    chips = (("Files", "File names"), ("Clipboard", "Clipboard" if f.phone else "Clipboard history"), ("Notes", "Notes"), ("Translate", "Translations"))
    for k in range(4):
        f.do("show", ".c%d" % k, 240, 0)
    return '<div class="mac"><p class="name">%sYour Mac</p></div>%s%s<div class="stay"><p class="name">These stay here</p><div>%s</div></div>%s' % (
        f.p.icon("LockScreen", 22, grid=48), "".join(html), wires(*(("w-" + n[0], ".v-%s .from r 10" % n[0], ".v-%s .dest l 10" % n[0], 0) for n in lanes)),
        "".join('<span class="chip c%d">%s%s</span>' % (k, f.p.icon(i, 16 if f.phone else 18, grid=48), w) for k, (i, w) in enumerate(chips)),
        "".join('<i class="dot d-%s"></i>' % n[0] for n in lanes))


def questions(f):
    """Five questions in a list. The selection goes down it, as in LX1, and each row opens its answer."""
    icon = lambda n, s=20: f.p.icon(n, s, grid=48)
    rows = (("Leader", "Why does Option alone do nothing?", "It starts shortcuts: %s %s Monitor" % (f.p.caps("⌥M"), icon("Monitor"))),
            ("Files", "Can LX1 search inside a file?", "No, names only. %s Notes can." % icon("Notes")),
            ("Clipboard", "Why did a clip copy, not paste?", "Without Accessibility, you press %s" % f.p.caps("⌘V")),
            ("Ask", "Does LX1 keep my AI conversation?", "No. Close the panel, and it is gone."),
            ("Functions", "A function or an extension?", "Function: one script. Extension: lists, forms."))
    step = 64 if f.phone else 93
    for k in range(5):
        if k:
            f.do("to", ".light", 360, 120, css={"translate": ["0px %dpx" % (step * (k - 1)), "0px %dpx" % (step * k)]})
        f.do("show", ".q%d .answer" % k, 400, 920, dy=-6)
    return '<div class="board"><i class="light"></i>%s</div>' % "".join(
        '<div class="q q%d">%s<div><p class="ask0">%s</p><p class="answer">%s</p></div></div>' % (k, f.p.icon(i, 26 if f.phone else 32, grid=48), q, a) for k, (i, q, a) in enumerate(rows))


def review(f):
    """A cord goes from each line of the program to the word in `uses` that names it. One word is missing at first."""
    pairs = (("files", "File.read(path)"), ("programs", 'system("brew")'), ("network", "Net::HTTP.get(uri)"))
    html = []
    for k, (word, code) in enumerate(pairs):
        html.append('<p class="bit1 a%d"><code>%s</code></p><p class="bit1 z%d%s"><code>"%s"</code></p>' % (k, code, k, " gap" if k == 2 else "", word))
    for k in range(2):
        f.do("to", ".a%d" % k, 260, 80, css={"backgroundColor": ["var(--win)", "var(--sel)"]})
        f.do("line", ".w%d" % k, 520, 0)
        f.do("to", ".z%d" % k, 260, 360, css={"backgroundColor": ["var(--win)", "var(--tileSuccess)"]})
    f.do("to", ".a2", 260, 80, css={"backgroundColor": ["var(--win)", "var(--sel)"]})
    f.do("line", ".w2", 520, 0)
    f.do("show", ".miss", 320, 800, dy=0)
    f.do("hide", ".miss", 200, 0)
    f.do("show", ".z2 code", 320, 0, dy=0)
    f.also("to", ".z2", 320, css={"backgroundColor": ["#11111300", "var(--tileSuccess)"], "borderColor": ["var(--danger)", "#a1d2b100"]})
    f.also("to", ".w2", 320, css={"stroke": ["var(--danger)", "var(--success)"]})
    f.wait(360)
    f.do("show", ".a3", 380, 200)
    f.do("to", ".dots", 260, 0, css={"width": ["0px", "14px"]})
    f.do("to", ".dots", 200, 160, css={"opacity": [0, 1]})
    f.do("line", ".w3", 420, 0)
    f.do("show", ".z3", 360, 200, dy=0, dx=-8)
    return '''<p class="head h1">What it does</p><p class="head h2"><code>"uses"</code></p>%s<span class="miss">missing</span>
        <p class="bit1 a3"><code>"title": "delete<b class="dots">…</b>"</code></p><p class="bit1 z3">asks first</p>%s''' % (
        "".join(html), wires(*(("w%d" % k, ".a%d r 4" % k, ".z%d l 4" % k, k < 3) for k in range(4))))


def security(f):
    """A letter: three things go in, one stays out, and the closed envelope goes to one person."""
    put = (("Which version you use", 1), ("What someone could do", 1), ("The steps that show it", 1), ("Real tokens and keys", 0))
    for k in range(3):
        f.do("show", ".i%d" % k, 340, 60)
        f.do("run", ".slip%d" % k, 640, 0, on=".fall")
        f.do("pop", ".i%d .ok" % k, 220, 100)
    f.do("show", ".i3", 340, 140)
    f.do("line", ".strike", 360, 0)
    f.do("show", ".i3 em", 300, 300, dy=0)
    f.do("to", ".flap", 520, 0, css={"transform": ["scaleY(-1)", "scaleY(1)"], "zIndex": [0, 3]})
    f.do("pop", ".seal", 300, 220)
    f.do("line", ".way", 500, 0)
    f.do("to", ".mail", 1100, 100, css={"translate": ["0px 0px", "%dpx 0px" % (222 if f.phone else 332)]})
    f.do("show", ".only", 420)
    tick = '<svg class="ok" viewBox="0 0 18 18" aria-hidden="true"><path d="M3.5 9.5l3.7 3.7L14.5 5"/></svg>'
    items = "".join('<p class="item i%d">%s<span>%s</span>%s</p>' % (
        k, tick if good else '<svg class="ok no" viewBox="0 0 18 18" aria-hidden="true"><path d="M4.5 4.5l9 9M13.5 4.5l-9 9"/></svg>', text,
        "" if good else "<em>leave out</em>") for k, (text, good) in enumerate(put))
    w, h = (108, 72) if f.phone else (148, 98)
    slips = "".join('<i class="slip slip%d"></i>' % k for k in range(3))
    mail = '''<div class="mail"><svg class="back" viewBox="0 0 %d %d"><rect x="1" y="1" width="%d" height="%d" rx="8"/></svg>%s<svg class="front" viewBox="0 0 %d %d"><path d="M1 4L%d %dL%d 4V%dQ%d %d %d %dH9Q1 %d 1 %dZ"/></svg>
        <svg class="flap" viewBox="0 0 %d %d"><path d="M1 3L%d %dL%d 3Z"/></svg><span class="seal">%s</span></div>''' % (
        w, h, w - 2, h - 2, slips, w, h, w // 2, round(h * .52), w - 1, h - 9, w - 1, h - 1, w - 9, h - 1, h - 1, h - 9, w, h, w // 2, round(h * .62), w - 1, f.p.icon("LockScreen", 24, grid=48))
    return '''<div class="card report"><p class="head">Private report<small>not a public issue</small></p>%s</div><i class="ghost"></i>%s%s<svg class="wires road" aria-hidden="true"><path class="fall" d="%s"/><path class="way" d="%s"/></svg>
        <p class="end0">You</p><p class="end1">The maintainer</p><p class="only">Only the two of you can read it.</p>''' % (
        items, wires(("strike", ".i3 span l 4", ".i3 span r 4", 0)), mail,
        "M54 -66V56" if f.phone else "M74 -104V74", "M132 252H230" if f.phone else "M190 379H354")


FILMS = {"extensions-debug": debug, "extensions-publish": publish, "guide-events": events, "guide-header": header, "guide-limits": limits, "guide-manifest": manifest,
         "guide-prepare": prepare, "guide-privacy": privacy, "guide-questions": questions, "guide-review": review, "guide-security": security}
HOLD = 2800  # how long the end stands still


def page(name, phone):
    """One film as a page that needs nothing else. Open it with #play at the end of its address to watch it."""
    f = Film(phone)
    body = FILMS[name](f)
    wide, high, _ = PHONE if phone else DESK
    css = re.sub(r"url\(([^)]+)\)", lambda m: "url(%s)" % picture(m[1]), (ROOT / "site/bar.css").read_text()) + (ROOT / "site/scenes.css").read_text()
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><title>%s</title><style>%s%s</style>
<div class="sci film f-%s%s" style="width:%dpx;height:%dpx">%s</div><script>const MOVES = %s, LENGTH = %d;\n%s</script></html>''' % (
        name, units(css), (PICTURES / "diagrams.css").read_text(), name.split("-")[1], " phone" if phone else "", wide, high, units(body),
        json.dumps(f.moves), f.at + HOLD, (PICTURES / "diagrams.js").read_text())


class Chrome:
    """Headless Chrome with one page, driven over a pipe. https://chromedevtools.github.io/devtools-protocol/"""

    def __init__(self, folder, size):
        hears, tells = self.pipe()
        answers, writes = self.pipe()
        flags = ["--headless=new", "--remote-debugging-pipe", "--user-data-dir=%s/profile" % folder, "--no-first-run", "--no-default-browser-check", "--disable-gpu",
                 "--disable-lcd-text", "--hide-scrollbars", "--force-color-profile=srgb", "--font-render-hinting=none", "--disable-extensions", "--disable-sync",
                 "--disable-background-networking", "--disable-component-update", "--host-resolver-rules=MAP * ~NOTFOUND", "about:blank"]
        # Chrome listens on 3 and answers on 4.
        self.program = subprocess.Popen(["/bin/sh", "-c", 'exec "$@" 3<&%d 4>&%d' % (hears, writes), "sh", CHROME, *flags],
                                        pass_fds=(hears, writes), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(hears)
        os.close(writes)
        self.to, self.of, self.count, self.session = os.fdopen(tells, "wb"), os.fdopen(answers, "rb"), 0, None
        self.rest = b""
        wide, high, sharp = size
        target = self.ask("Target.createTarget", url="about:blank")["targetId"]
        self.session = self.ask("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
        self.ask("Emulation.setDeviceMetricsOverride", width=wide, height=high, deviceScaleFactor=sharp, mobile=False)
        self.ask("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "dark"}])

    @staticmethod
    def pipe():
        """Two ends above 9, so that neither stands where the shell puts 3 and 4."""
        pair = os.pipe()
        high = [fcntl.fcntl(fd, fcntl.F_DUPFD_CLOEXEC, 10) for fd in pair]
        for fd in pair:
            os.close(fd)
        return high

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.program.terminate()
        self.program.wait()
        self.to.close()
        self.of.close()

    def ask(self, method, **params):
        self.count += 1
        line = {"id": self.count, "method": method, "params": params}
        if self.session:
            line["sessionId"] = self.session
        self.to.write(json.dumps(line).encode() + b"\0")
        self.to.flush()
        while True:
            while b"\0" not in self.rest:
                more = self.of.read1(1 << 20)
                if not more:
                    raise RuntimeError("Chrome closed: " + method)
                self.rest += more
            one, self.rest = self.rest.split(b"\0", 1)
            answer = json.loads(one)
            if answer.get("id") == self.count:
                if "error" in answer:
                    raise RuntimeError("%s: %s" % (method, answer["error"]))
                return answer["result"]

    def value(self, code):
        answer = self.ask("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in answer:
            raise RuntimeError(answer["exceptionDetails"]["exception"].get("description", code))
        return answer["result"].get("value")

    def open(self, file):
        """Shows a film at its start, and says how long it is."""
        self.ask("Page.navigate", url=file.as_uri())
        late = time.monotonic() + 30
        while not self.value("document.readyState === 'complete' && typeof film === 'object'"):
            if time.monotonic() > late:
                raise RuntimeError("the page of %s does not start" % file)
        return self.value("film.ready()")

    def frame(self):
        # Two frames on, every part of the page is painted. Sooner, a part whose words changed can be missing.
        self.value("new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done(1))))")
        return base64.b64decode(self.ask("Page.captureScreenshot", format="png", optimizeForSpeed=True)["data"])


def draw(name, phone):
    """Photographs one film and gives the digests of its two files."""
    out = CLIPS / (name + ("-s" if phone else ""))
    with tempfile.TemporaryDirectory(prefix="lx1-diagram-", ignore_cleanup_errors=True) as folder:
        folder = Path(folder)
        (folder / "film.html").write_text(page(name, phone), encoding="utf-8")
        with Chrome(folder, PHONE if phone else DESK) as chrome:
            frames = chrome.open(folder / "film.html") * RATE // 1000
            ffmpeg = subprocess.Popen([
                "ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(RATE), "-c:v", "png", "-i", "-", "-an",
                "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
                "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", "20", "-movflags", "+faststart", str(folder / "film.mp4")], stdin=subprocess.PIPE)
            seen = None
            for n in range(frames):
                now = chrome.value("film.seek(%r)" % (n * 1000 / RATE))
                if now != seen:
                    shot, seen = chrome.frame(), now
                ffmpeg.stdin.write(shot)
            ffmpeg.stdin.close()
            if ffmpeg.wait():
                raise RuntimeError("ffmpeg failed")
        (folder / "end.png").write_bytes(shot)
        subprocess.run(["cwebp", "-quiet", "-lossless", "-m", "6", folder / "end.png", "-o", folder / "end.webp"], check=True)
        made = {}
        for source, end in (("film.mp4", ".mp4"), ("end.webp", ".webp")):
            target = out.with_name(out.name + end)
            target.write_bytes((folder / source).read_bytes())
            made[str(target.relative_to(ROOT))] = digest(target)
    print("%-22s %5.2f s %4d KB" % (out.name, frames / RATE, out.with_name(out.name + ".mp4").stat().st_size // 1024), flush=True)
    return made


def record(made):
    """Writes down what was drawn, and takes it off the list of what waits for a new drawing."""
    file = PICTURES / "drawn.json"
    manifest_ = json.loads(file.read_text())
    manifest_["pictures"].update(made)
    file.write_text(json.dumps(manifest_, indent=2, sort_keys=True) + "\n")
    waits = ROOT / "site/redraw.txt"
    waits.write_text("".join(line for line in waits.read_text().splitlines(True) if line.rstrip("\n").split("  ")[-1] not in made))


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("names", nargs="*", metavar="NAME", help="one or more of: " + ", ".join(FILMS))
    ask.add_argument("--again", action="store_true", help="also draw what is drawn already")
    args = ask.parse_args()
    for name in args.names:
        if name not in FILMS:
            ask.error("there is no film %s. Choose from: %s" % (name, ", ".join(FILMS)))
    known = json.loads((PICTURES / "drawn.json").read_text())["pictures"]
    waits = (ROOT / "site/redraw.txt").read_text()

    def drawn(name):
        files = [CLIPS / (name + end) for end in (".mp4", ".webp", "-s.mp4", "-s.webp")]
        return all(p.is_file() and known.get(str(p.relative_to(ROOT))) == digest(p) and digest(p) not in waits for p in files)
    names = [n for n in args.names or FILMS if args.again or not drawn(n)]
    if not names:
        print("Every film is drawn already. --again draws it once more.")
    for name in names:  # one at a time: a Chrome and an ffmpeg keep several cores busy
        record({**draw(name, False), **draw(name, True)})


if __name__ == "__main__":
    main()
