"""Pictures of LX1 that are drawn, not photographed: one scene for each guide, the launcher of the page that is not
there, and the panel in the picture of a release. They are HTML with the app's own signs, so they stay sharp, and they
follow the appearance of the reader.

A length in `u` is a point of the page and one in `v` a point of the scene, which is 330 wide on a phone and 480 on a
desk. `units` turns both into CSS. The policy of the site forbids style="…", so `Sheet` moves each one into a class."""
import re

from markdown import Stop, esc

KEY = {"⌘": "Command", "↵": "Return", "⇧": "Shift", "⌥": "Option", "⌃": "Control", "⌫": "Erase"}
STRAP = ('<svg class="g" style="width:%dv;height:%dv" viewBox="228 158 180 66" aria-hidden="true"><path fill="currentColor" '
         'd="M234 206Q296 190 364 178L360 162 402 172 374 206 369 191Q298 203 237 219Z"/></svg>')


def units(css):
    return re.sub(r"(?<![\w#.])(-?\d*\.?\d+)([uv])\b", r"calc(\1*var(--\2))", css)


class Sheet:
    """Keeps the styles of drawn parts as classes, each one once."""

    def __init__(self):
        self.rules = {}

    def classes(self, html):
        def move(m):
            tag, style = m[0], m[1]
            name = self.rules.setdefault(style, "y%d" % len(self.rules))
            tag = tag.replace(' style="%s"' % style, "", 1)
            if ' class="' in tag:
                return tag.replace(' class="', ' class="%s ' % name, 1)
            return re.sub(r"^<(\w+)", r'<\1 class="%s"' % name, tag)
        return re.sub(r'<\w[^>]*? style="([^"]*)"[^>]*>', move, html)

    def css(self):
        return "".join(".%s{%s}" % (name, units(style)) for style, name in self.rules.items())


class Parts:
    """The pieces of the app. `read` gives a drawing of site/art and `address` puts a file on the site."""

    def __init__(self, read, address):
        self.read, self.address, self.count = read, address, 0

    def svg(self, name, size, unit="u", box="0 0 24 24", more=""):
        body = re.search(r"<svg[^>]*>(.*)</svg>", self.read(name), re.S)[1]
        for mask in re.findall(r' id="([^"]+)"', body):  # each one on a page needs an id of its own
            self.count += 1
            body = body.replace(' id="%s"' % mask, ' id="%s-%d"' % (mask, self.count)).replace("url(#%s)" % mask, "url(#%s-%d)" % (mask, self.count))
        return '<svg class="g%s" style="width:%s%s;height:%s%s" viewBox="%s" aria-hidden="true">%s</svg>' % (
            more, size, unit, size, unit, box, body.strip())

    def icon(self, name, size=32, unit="u", grid=0):
        return self.svg("icons/%d/%s.svg" % (grid or (80 if size >= 40 else 64 if size >= 32 else 48), name), size, unit)

    def image(self, name, size, unit="u"):
        return '<img class="g" style="width:%s%s;height:%s%s" src="%s" alt="">' % (size, unit, size, unit, self.address(name))

    def logo(self, size):
        return self.svg("logo.svg", size, box="9 9 82 82")

    def key(self, k):
        return "<kbd>%s</kbd>" % (self.icon(KEY[k], 15, grid=48) if k in KEY else k)

    def caps(self, keys):
        return '<span class="caps">%s</span>' % "".join(map(self.key, keys if isinstance(keys, tuple) else tuple(keys)))

    def bar(self, typed, rest="", web=True):
        ways = "".join("<span>%s%s</span>" % (self.icon(n, 26), self.caps("⌘" + k)) for n, k in (("Google", "G"), ("Ask", "J")))
        return '<div class="lxb">%s<span class="typed">%s<i class="caret"></i><em>%s</em></span>%s</div>' % (
            self.logo(43), typed, rest, '<span class="gs">%s</span>' % ways if web else "")

    def row(self, icon, name, note="", on=False, tag="div", more=""):
        return '<%s class="rw%s"%s>%s<span>%s</span>%s</%s>' % (tag, " on" if on else "", more, icon, name, "<em>%s</em>" % note if note else "", tag)

    def hints(self, *pairs):
        return '<div class="lxf">%s</div>' % "".join('<span%s>%s %s</span>' % (' class="go"' if go else "", w, self.caps(k)) for w, k, go in pairs)


def scenes(p):
    """{name: HTML} of every opening scene."""
    def scene(name, ground, label, inner):
        made[name] = '<div class="sc"><div class="sci %s s-%s" role="img" aria-label="%s">%s</div></div>' % (ground, name, esc(label), inner)

    def big(k):
        return '<kbd class="bigkey">%s</kbd>' % (p.icon(KEY[k], 20, grid=48) if k in KEY else k)

    def pane(*rows, wide=False):
        return '<div class="pane%s">%s</div>' % (" wide" if wide else "", "".join(rows))

    def row(icon, name, note="", on=False):
        return p.row(p.icon(icon, 26) if icon.isalpha() else icon, name, note, on)

    def find(icon, place, words):
        return '<div class="find1">%s<b>%s ›</b> %s<i class="caret"></i></div>' % (p.icon(icon, 26), place, words)

    def strap(w=62):
        return STRAP % (w, round(w * 23 / 62))

    def talk(icon, title, text):
        return '%s<div class="talk"><p><b>%s</b></p><p>%s</p></div>' % (icon, title, text)

    def word(text):
        return '<span class="bigkey word">%s</span>' % text

    def note(text, icon=""):
        return '<span class="addr">%s%s</span>' % (p.icon(icon, 22, grid=48) if icon else "", text)

    def code(*lines):
        return '<div class="lines">%s</div>' % "".join("<p>%s</p>" % l for l in lines)

    def fact(name, value, tone=""):
        return '<p class="fact"><span>%s</span><b%s>%s</b></p>' % (name, ' class="%s"' % tone if tone else "", value)

    def tile(w, tone, name, part):
        return '<div class="t %s" style="flex:%d"><b>%s</b><span>%s</span></div>' % (tone, w, name, part)

    def sit(name, size=72):
        return p.svg("situations/%s.svg" % name, size, "v")

    def land(w):
        return p.svg("situations/landscape.svg", w, "v", "0 0 126 86", " pict").replace("height:%sv" % w, "height:%.1fv" % (w * 86 / 126), 1)

    made, doc = {}, p.image("document.webp", 26)
    line = [(0, 150), (28, 142), (52, 146), (80, 128), (104, 134), (132, 112), (158, 118), (184, 84), (210, 92), (236, 48), (262, 58), (292, 30), (330, 36)]

    def part(tone, a, b):
        points = [q for q in line if a <= q[0] <= b]
        d = "M" + " L".join("%d %d" % q for q in points)
        return ('<path d="%sV190H%dZ" fill="var(--%s)" opacity=".16"/><path d="%s" fill="none" stroke="var(--%s)" stroke-width="4" '
                'stroke-linejoin="round" stroke-linecap="round"/>') % (d, points[0][0], tone, d, tone)

    # The eighteen that were approved
    scene("install", "card", "The LX1 icon, its strap as an arrow, and the Applications folder",
          '<img src="%s" alt="">%s<img src="%s" alt="">' % (p.address("app.webp"), STRAP % (84, 31), p.address("applications.webp")))
    scene("list", "info", "Three rows, the second one selected, beside the keys Up, Return and Down",
          pane(row("Notes", "Notes"), row("Storage", "Storage", on=True), row("Translate", "Translate")) + '<div class="keys">%s</div>' % "".join(map(big, "↑↵↓")))
    scene("files", "warning", "hop dong finds hợp đồng.pdf and hop-dong-2026.md",
          pane(find("Files", "Files", "hop dong"), row(doc, "<mark>hợp đồng</mark>.pdf", "Documents", True), row(doc, "<mark>hop-dong</mark>-2026.md", "Work"), wide=True))
    scene("monitor", "card", "The CPU use of Safari rises through three colours to 82 percent",
          '<svg class="fill" viewBox="0 0 330 190" preserveAspectRatio="none" aria-hidden="true">%s</svg><p class="read"><b>82%%</b><span>Safari · CPU</span></p>'
          % (part("success", 0, 132) + part("warning", 132, 210) + part("danger", 210, 330)))
    scene("storage", "card", "A map of the disk. Library takes the most, then Code, Movies and Photos",
          '<div class="map">%s<div class="col" style="flex:59"><div class="line" style="flex:36">%s</div><div class="line" style="flex:23">%s</div></div></div>' % (
              tile(41, "info", "Library", "41%"), tile(22, "secondary", "Code", "22%") + tile(14, "warning", "Movies", "14%"),
              tile(13, "success", "Photos", "13%") + tile(10, "danger", "Logs", "10%")))
    scene("clipboard", "secondary", "Three copies on top of each other: a colour, a picture and the words tea at four",
          '<div class="pile"><div class="clip1 hue"><span>#92C7EE</span></div><div class="clip1 pic1">%s</div><div class="clip1 text">tea at four%s</div></div>' % (land(196), p.caps("⌥V")))
    scene("notes", "success", "A note called Weekend with a picture and a checklist",
          '<div class="sheet"><p><b>Weekend</b></p><div>%s<p class="ticks"><span class="done">Pack</span><span>Leave</span><span>Buy tea</span></p></div></div>' % land(104))
    scene("improve", "card", "is is crossed out and are is added: The lanterns are ready for dusk",
          '<p class="words">The lanterns <s>is</s> <ins>are</ins> ready for dusk.<i class="caret"></i></p>')
    scene("translate", "card", "Xin chào in Vietnamese beside Hello in English",
          '<div class="half"><p>Xin chào.</p><b>Àá</b></div><div class="half to"><p>Hello.</p><b>Aa</b></div><span class="swap">⇄</span>')
    scene("ask", "secondary", "The question Why do tides rise, with its answer",
          talk(p.icon("Ask", 64, "v"), "Why do tides rise?", "The Moon pulls the sea. Earth turns, and the high water passes you twice a day."))
    scene("google", "info", "sea fog is typed, and Command G sends it to Google",
          '<div class="top1">%s%s%s</div><div class="lx">%s</div>' % (p.icon("Google", 58, "v"), big("⌘"), big("G"), p.bar("sea fog")))
    scene("links", "warning", "The word harbor opens example.com/harbor-map", word("harbor") + strap() + note("example.com<br>/harbor-map", "Links"))
    scene("results", "card", "A function while it runs, when it is done and when it failed",
          "".join('<span class="st">%s<b>%s</b></span>' % (sit(k, 58), w) for k, w in (("run", "Running"), ("done", "Done"), ("fail", "Failed"))))
    scene("system", "info", "LX1 looks for Wi-Fi networks", talk(sit("working"), "Looking for networks…", "Wi-Fi networks"))
    scene("privacy", "warning", "macOS asks once before LX1 may paste", talk(sit("access"), "macOS wants your yes, once.", "Then ↵ can paste into the app you came from."))
    scene("stopped", "danger", "An extension stopped", talk(sit("stopped"), "The extension stopped", "Press ↵ to try again."))
    scene("ports", "card", "The page of Ports: node listens on port 3000",
          pane('<p class="nm1"><img src="%s" alt=""><b>Ports</b></p>' % p.address("store/ports.png"), fact("Process", "501"), fact("Address", "*:3000"), wide=True))
    scene("updates", "success", "LX1, version 1.6.0", '<img src="%s" alt=""><div class="talk ver"><p><b>LX1</b></p><p>1.6.0</p></div>' % p.address("app.webp"))

    # The guides that had none, from the same parts
    scene("start", "info", "Option and Space open LX1, where mus finds Music",
          '<div class="top1">%s%s</div><div class="lx">%s</div>' % (big("⌥"), big("Space"), p.bar("mus", "ic", web=False)))
    scene("raycast", "secondary", "Quick links, snippets and scripts go from Raycast to LX1",
          pane(row("Links", "Quick links"), row("Snippets", "Snippets"), row("Functions", "Scripts")) + strap(38) + '<img src="%s" alt="">' % p.address("app.webp"))
    scene("import", "success", "Harbor Map and Tea Order are ticked for the import, Old Wiki is not",
          '<div class="sheet"><p><b>Import</b></p><p class="ticks picks"><span class="in1">Harbor Map</span><span class="in1">Tea Order</span><span>Old Wiki</span></p></div>')
    scene("snippets", "success", "Semicolon t y becomes Thank you!", word(";ty") + strap() + note("Thank you!", "Snippets"))
    scene("calculator", "card", "12 times 7 is 84", '<p class="sum"><span>12*7</span><b>84</b></p>')
    scene("emoji", "danger", "lì xì finds the red envelope", '<span class="huge">🧧</span>' + pane(find("Emoji", "Emoji", "lì xì"), wide=False))
    scene("look", "secondary", "One icon in three sizes: small, medium and large",
          "".join('<span class="st low">%s<b>%s</b></span>' % (p.icon("Notes", round(s * 1.9), "v"), w) for s, w in ((24, "Small"), (32, "Medium"), (40, "Large"))))
    scene("themes", "info", "Three colours, surface, ink and accent, become the theme Night Shift",
          pane(*('<p class="dye"><i style="background:%s"></i>%s</p>' % (c, n) for n, c in (("surface", "#141416"), ("ink", "#f4f4f5"), ("accent", "#ccd2e1")))) + strap(40)
          + '<div class="worn"><p><b>Night Shift</b></p><p class="on">Notes</p><p>Storage</p><i></i></div>')
    scene("settings", "card", "sound finds Actions in General, which is on",
          pane(find("General", "Settings", "sound"), '<p class="set1"><span><b>Actions</b><small>General</small></span><i class="switch"></i></p>', wide=True))
    scene("shortcuts", "info", "Monitor is on Option M, Clipboard on Option V and Notes on Option N",
          '<div class="pane wide trio">%s</div>' % "".join(p.row(p.icon(i, 26), i).replace("</div>", p.caps("⌥" + k) + "</div>") for i, k in (("Monitor", "M"), ("Clipboard", "V"), ("Notes", "N"))))
    scene("own", "card", "A function is one script. An extension is a program with pages",
          '<div class="half own">%s<p><b>Function</b></p><p>One script.<br>You run it.</p></div><div class="half own to">%s<p><b>Extension</b></p><p>One program.<br>It has pages.</p></div>' % (p.icon("Functions", 44, "v"), p.icon("Extensions", 44, "v")))
    scene("functions", "success", "say finds the function Say Hello", pane(find("Functions", "", "say").replace("<b> ›</b> ", ""), row("Functions", "<mark>Say</mark> Hello", "Function", True), wide=True))
    scene("first-function", "card", "The answer Fern gives the result name: Fern", word("Fern") + strap() + note("name: Fern", "Functions"))
    scene("header", "warning", "Two lines at the top of a script: its title, Tea Timer, and its mode, fullOutput",
          code("#!/bin/sh", "# @raycast.title <b>Tea Timer</b>", "# @raycast.mode <b>fullOutput</b>"))
    scene("answers", "secondary", "Tea Timer asks for a time and a tea. Green is chosen",
          pane('<p class="ask1"><span>Time</span><i class="on">45s</i></p>', '<p class="ask1"><span>Tea</span><i class="on">Green</i><i>Black</i></p>', wide=True))
    scene("keys", "danger", "Command and a full stop end a function that runs", sit("run", 64) + strap(44) + '<div class="top1">%s%s</div>' % (big("⌘"), big(".")))
    scene("scripts", "warning", "A folder with say-hello.sh becomes the function Say Hello", note("say-hello.sh", "Files") + strap(54) + note("Say Hello", "Functions"))
    scene("no-title", "danger", "A script without a title has no row", code('<s>#</s> hello.sh', "echo Hello") + strap(36) + talk("", "No title, no row", "Add # @raycast.title"))
    scene("extensions", "info", "One line of JSON becomes a page of LX1", code('{ "show": "page",', '&nbsp; "text": "# Hello" }') + strap(34) + '<div class="sheet little"><p><b>Hello</b></p><hr><hr></div>')
    scene("first", "success", "The page that hello.py shows: Hello, from Python", note("hello.py", "Extensions") + strap(44) + '<div class="sheet little"><p><b>Hello</b></p><p>From Python</p></div>')
    scene("try", "warning", "LX1 asks before it runs a program that changed", talk(p.icon("Extensions", 64, "v"), "You changed main.rb", "LX1 shows the command and asks again before it runs."))
    scene("debug", "card", "An event goes into the program, a screen comes out, and errors go their own way",
          '<div class="flow"><p><b>stdin</b><span>{ "on": "pick" }</span></p><p><b>stdout</b><span>{ "show": "page" }</span></p><p class="bad"><b>stderr</b><span>your own notes</span></p></div>')
    scene("prepare", "secondary", "The folder my-tool with lx1.json, main.rb, icon.png and shots",
          '<div class="tree"><p>%s<b>my-tool</b></p><p>lx1.json</p><p>main.rb</p><p>icon.png</p><p>shots/1.json</p></div>' % p.icon("Files", 26, "v", 48))
    scene("publish", "success", "my-tool goes to the store with a pull request", word("my-tool") + strap() + p.icon("Store", 76, "v"))
    scene("review", "warning", "The program reads a file, and its uses say files",
          '<div class="flow"><p><b>uses</b><span>[ "files" ]</span></p><p><b>main.rb</b><span>File.read(path)</span></p></div>' + sit("done", 56))
    scene("manifest", "info", "The id, the title and the command of Hello in lx1.json", code('"id": <b>"hello"</b>,', '"title": <b>"Hello"</b>,', '"run": <b>["python3", "hello.py"]</b>'))
    scene("events", "secondary", "Return on a row sends the program one line", big("↵") + strap(48) + code('{ "on": <b>"pick"</b>,', '&nbsp; "id": <b>"5000"</b> }'))
    scene("r-list", "info", "5000 finds the row node, which is new", pane(find("Extensions", "Ports", "5000"), row("Extensions", "<mark>5000</mark> node", "new", True), wide=True))
    scene("r-page", "card", "A page with a heading and two facts", pane('<p class="nm1"><b>node</b></p>', fact("Process", "501"), fact("Address", "*:5000"), wide=True))
    scene("r-form", "success", "A form with a note and a choice. Approve is chosen",
          pane('<p class="ask1"><span>Note</span><i class="on">Looks good.</i></p>', '<p class="ask1"><span>Review</span><i class="on">Approve</i><i>Comment</i></p>', wide=True))
    scene("r-type", "warning", "The text river stone quiet with river typed", '<p class="words typed1"><b>river</b><i class="caret"></i> stone quiet</p>')
    scene("actions", "secondary", "Return is the first action, Command Return the second and Command K shows them all",
          '<div class="pane wide trio">%s</div>' % "".join('<div class="rw%s"><span>%s</span>%s</div>' % (" on" if n == 0 else "", w, p.caps(k)) for n, (w, k) in enumerate((("First action", "↵"), ("Second action", "⌘↵"), ("All of them", "⌘K")))))
    scene("requests", "card", "A short message at the bottom of the panel says Copied",
          '<div class="window1"><hr><hr><hr><p>%s Copied</p></div>' % sit("done", 24))
    scene("navigation", "info", "Three screens on top of each other: Ports, node and Stop node", '<div class="deck"><p>Ports</p><p>5000 node</p><p><b>Stop node?</b></p></div>')
    scene("limits", "danger", "1,000 rows in a list, and five seconds for an answer", '<p class="sum two2"><span>Rows<b>1,000</b></span><span>Seconds<b>5</b></span></p>')
    scene("access", "warning", "An extension runs as you, without the permissions of LX1", talk(p.icon("LockScreen", 64, "v"), "It runs as you", "It gets none of the permissions you gave LX1."))
    scene("layout", "info", "The row Notes, which is 44 points high and whose name starts 64 points from the edge",
          pane(row("Notes", "Notes", on=True), fact("Row", "44 pt"), fact("Icon", "32 pt"), fact("Name", "64 pt"), wide=True))
    scene("blood-rush", "secondary", "foot is typed in Blood Rush, and 30 seconds are on the clock",
          '<img class="g" src="%s" alt=""><p class="words typed1"><b>foot</b><i class="caret"></i> sea<small>30 seconds</small></p>' % p.address("store/blood-rush.png"))
    scene("homebrew", "card", "The page of lark in Homebrew: 1.2 is installed and 1.3 is the latest",
          pane('<p class="nm1"><img src="%s" alt=""><b>lark</b></p>' % p.address("store/homebrew.png"), fact("Installed", "1.2"), fact("Latest", "1.3", "good"), wide=True))
    scene("skills", "success", "Claude Code and Codex write the function Say Hello", '<div class="top1">%s%s</div>' % (p.icon("Claude", 52, "v"), p.icon("ChatGpt", 52, "v")) + strap(54) + note("Say Hello", "Functions"))
    scene("questions", "info", "lime finds the file lime.txt by its name, not by the words in it", pane(find("Files", "Files", "lime"), row(doc, "<mark>lime</mark>.txt", "Desktop", True), wide=True))
    scene("security", "danger", "A report goes to the maintainer in private", talk(p.icon("LockScreen", 64, "v"), "Tell us in private", "Not in a public issue. Only you and the maintainer can read it."))
    scene("small-storage", "card", "A map of invented folders. Movies takes 44 percent, then Projects, Pictures, Downloads and Music",
          '<div class="map">%s<div class="col" style="flex:60"><div class="line" style="flex:36">%s</div><div class="line" style="flex:22">%s</div></div></div>' % (
              tile(40, "info", "Movies", "44%"), tile(20, "secondary", "Projects", "20%") + tile(20, "warning", "Pictures", "18%"),
              tile(10, "success", "Downloads", "7%") + tile(7, "danger", "Music", "6%")))
    return made


def launcher(p, typed, rows, hints, title=""):
    """The launcher with rows that lead somewhere: [(icon, name, note, address)]."""
    inside = "".join(p.row(p.icon(i), n, t, k == 0, "a" if to else "div", ' href="%s"' % to if to else "") for k, (i, n, t, to) in enumerate(rows))
    bar = p.bar(typed, web=False) if typed else '<div class="lxb">%s<span class="typed"><b>%s</b></span></div>' % (p.logo(43), title)
    return '<div class="lx">%s<div class="lxl">%s</div>%s</div>' % (bar, inside, p.hints(*hints))


def opening(made, page):
    name, words = page
    if name not in made:
        raise Stop("site/pages.json: there is no scene “%s” in site/scenes.py" % name)
    return '<figure class="scene">%s<figcaption>%s</figcaption></figure>' % (made[name], words)
