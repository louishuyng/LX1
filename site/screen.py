"""Draws a screen of Muỗi from the line of JSON that a program sends. The line may come from a stranger: all of it is escaped."""
import math

from markdown import Reader, esc, plain


def ground(wide, high, x0, y0, lift, reach, step, grey, bite=False):
    """The engraved lines, with one bump."""
    path = []
    for y in range(step, high + int(lift) + step, step):
        points = []
        for x in range(0, wide + 1, 14):
            bump = lift * math.exp(-((x - x0) / reach) ** 2 - ((y - y0) / (reach * .62)) ** 2)
            points.append("%d %.1f" % (x, y + 1.6 * math.sin(x / 71 + y / 37) - bump))
        path.append("M" + "L".join(points))
    drop = '<circle cx="%d" cy="%d" r="5" fill="#ea3a53"/>' % (x0, y0 - lift) if bite else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid slice">'
            '<path d="%s" fill="none" stroke="%s" stroke-width="1.3"/>%s</svg>' % (wide, high, "".join(path), grey, drop))


def words(value):
    return value if isinstance(value, str) else ""


def dicts(value):
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def draw(screen, name=""):
    """`screen` is the object, `name` the title of the extension when it is known."""
    kind, title, actions = screen.get("show"), words(screen.get("title")), dicts(screen.get("actions"))
    inside, says = "", ""
    if kind == "list":
        rows = [(words(r.get("title")), words(r.get("note")), words(r.get("tag"))) for r in dicts(screen.get("items"))[:6]]
        for k, row in enumerate(rows):
            inside += '<div class="pr%s"><b>%s</b><span>%s</span><em>%s</em></div>' % ((" on" if k == 0 else "",) + tuple(map(esc, row)))
        says = "a list: %s. The first row is selected" % ", ".join(" ".join(filter(None, r)) for r in rows)
    elif kind == "page":
        text = words(screen.get("text"))
        lines = list(enumerate(text.split("\n"), 1))
        inside = '<div class="pp">%s</div>' % Reader("a screen", None, loose=True, still=True).read(lines)
        facts = [(words(f.get("name")), words(f.get("value"))) for f in dicts(screen.get("facts"))[:5]]
        if facts:
            inside += "<dl>%s</dl>" % "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(a), esc(b)) for a, b in facts)
        says = "a page: %s" % " ".join(plain(text).replace("#", " ").split())
        says += "".join(", %s %s" % f for f in facts)
    elif kind == "form":
        fields = dicts(screen.get("fields"))
        for f in fields:
            options = [o for o in f.get("options") or [] if isinstance(o, str)]
            answer = "".join("<i%s>%s</i>" % (' class="on"' if o == f.get("value") else "", esc(o)) for o in options)
            inside += '<div class="pq"><span>%s</span><div>%s</div></div>' % (esc(words(f.get("label"))), answer or "<i>&nbsp;</i>")
        says = "a form that asks for %s" % ", ".join(words(f.get("label")) for f in fields)
    elif kind == "type":
        text = words(screen.get("text"))
        inside = '<p class="pt"><u>%s</u>%s</p>' % (esc(text[:1]), esc(text[1:260]))
        says = "a text to type"
    if kind == "form":
        keys = "esc back · ↵ %s" % words(screen.get("send"))
    else:
        first = "%s %s · " % ("Tab" if kind == "type" else "↵", words(actions[0].get("title"))) if actions else ""
        keys = ("⌘K actions · " if len(actions) > 1 else "") + first + "esc back"
    crumb = ("<b>%s</b> › " % esc(name.lower()) if name else "") + esc(title)
    return ('<div class="ground" role="img" aria-label="Muỗi shows %s."><div class="panel %s" aria-hidden="true"><div class="ph">%s</div>'
            '<div class="pb">%s</div><div class="pf"><span>extension</span><span>%s</span></div></div></div>'
            % (esc(says), esc(words(kind)), crumb, inside, esc(keys)))
