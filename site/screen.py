"""Draws a screen of LX1 from the line of JSON that a program sends. The line may come from a stranger: all of it is escaped."""
import re

from markdown import Reader, esc, plain


def hints(text):
    """The keys below a screen, from words such as “↵ Open · esc back”. The first one is what ↵ does."""
    out = []
    for part in text.split(" · "):
        key, _, word = part.partition(" ")
        if not re.fullmatch(r"[⌘⌥⇧⌃]*[A-Z0-9↵⌫]|esc|Tab", key):
            key, word = "", part
        word = word[:1].upper() + word[1:]
        go = ' class="go"' if not out and key != "esc" else ""
        out.append("<span%s>%s%s</span>" % (go, esc(word), ' <span class="caps">%s</span>' % "".join("<kbd>%s</kbd>" % esc(k) for k in re.findall("[⌘⌥⇧⌃]|[^⌘⌥⇧⌃]+", key)) if key else ""))
    return "".join(out)


def words(value):
    return value if isinstance(value, str) else ""


def dicts(value):
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


# Store shots use the same 660 pt reference width and 14 pt insets as draw_offer_shot.
# Only numbers and recognised ink names reach CSS or SVG attributes.
INK = {"text": "var(--ink)", "muted": "var(--sub)", "accent": "var(--tint)", "ground": "var(--win)",
       "good": "var(--success)", "warning": "var(--warning)", "warn": "var(--warning)", "bad": "var(--danger)",
       "day": "#ffd688", "night": "#234c8e"}
# The Silver chart roles used by the Components legend.
for i, (dark, light) in enumerate(zip("92c7ee f2cd8d bfabff a1d2b1 fca196 dfe2eb 6f93c4 d99bc1 6db3ae".split(),
                                      "3b8bc5 b6781a 7f59d3 247f52 c74343 838a90 586db0 ac518f 1b7a89".split()), 1):
    INK[f"series{i}"] = f"light-dark(#{light},#{dark})"


def ink(value, default="currentColor"):
    name, _, share = words(value).partition(" ")
    if re.fullmatch(r"#[a-fA-F0-9]{6}(/#[a-fA-F0-9]{6})?", name):
        dark, _, light = name.partition("/")
        colour = f"light-dark({light},{dark})" if light else dark
    else:
        colour = INK.get(name)
    if not colour:
        return default
    if re.fullmatch(r"[0-9]{1,3}%", share):
        return f"color-mix(in srgb,{colour} {min(100, int(share[:-1]))}%,var(--win))"
    return colour


def number(value, default=0, low=0, high=4000):
    return value if type(value) in (float, int) and low <= value <= high else default


def canvas(part, labels):
    box = part.get("box")
    w, h = box if isinstance(box, list) and len(box) == 2 else (part.get("w"), part.get("h"))
    out, origins = [], {}
    for shape in dicts(part.get("shapes"))[:1000]:
        kind = shape.get("kind", "box")
        ox, oy = origins.get(words(shape.get("inside")), (0, 0))
        x, y = ox + number(shape.get("x"), low=-4000), oy + number(shape.get("y"), low=-4000)
        if words(shape.get("id")):
            origins[shape["id"]] = (x, y)
        width, height = (number(shape.get(k)) for k in ("w", "h"))
        fill = ink(shape.get("fill"), "none" if kind == "box" else "currentColor")
        attrs = f'opacity="{number(shape.get("opacity"), 1, high=1)}"'
        if kind == "box":
            edge = ink(shape.get("edge"), "none")
            radius = number(shape.get("radius"))
            out.append(f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" fill="{fill}" stroke="{edge}" stroke-width="1" {attrs}/>')
        elif kind in ("path", "line"):
            points = shape.get("points")
            if not isinstance(points, list) or len(points) < 4 or len(points) % 2:
                continue
            pairs = " ".join(f"{x + width * number(a, low=-4, high=4):g},{y + height * number(b, low=-4, high=4):g}"
                             for a, b in zip(points[::2], points[1::2]))
            if kind == "path":
                out.append(f'<polygon points="{pairs}" fill="{fill}" {attrs}/>')
            else:
                out.append(f'<polyline points="{pairs}" fill="none" stroke="{fill}" stroke-width="{number(shape.get("width"), 2)}" {attrs}/>')
        elif kind == "text":
            text = words(shape.get("text"))
            labels.append(text)
            anchor, offset = {"center": ("middle", width / 2), "right": ("end", width)}.get(words(shape.get("align")), ("start", 0))
            out.append(f'<text x="{x + offset:g}" y="{y + height / 2:g}" text-anchor="{anchor}" dominant-baseline="central" '
                       f'font-size="{number(shape.get("size"), 13, 6, 96)}" font-weight="{600 if shape.get("bold") else 400}" '
                       f'fill="{fill}" {attrs}>{esc(text)}</text>')
    return ('<svg viewBox="0 0 %s %s" preserveAspectRatio="none" aria-hidden="true">%s</svg>'
            % (number(w, 632, 1), number(h, 322, 1), "".join(out)))


def parts(items, labels, row=False, depth=0):
    if depth >= 8:
        return ""
    out = []
    for part in dicts(items)[:200]:
        kind = words(part.get("kind"))
        along = part.get("w" if row else "h")
        style = []
        if re.fullmatch(r"[0-9]{1,4}(?:\.[0-9]{1,4})?fr", words(along)):
            style.append(f"flex:{float(along[:-2]):g} 1 0")
        elif type(along) in (float, int):
            style.append(f"flex:0 0 calc({number(along)} * var(--pt))")
        elif row and kind == "space" and along == "inset":
            style.append("flex:0 0 var(--inset)")
        elif kind in ("space", "bar", "canvas", "scroll"):
            style.append("flex:1")
        if kind in ("row", "column", "scroll"):
            style.append(f"gap:calc({number(part.get('gap'))} * var(--pt))")
            style.append(f"padding:calc({number(part.get('pad'))} * var(--pt))")
            body = parts(part.get("parts"), labels, kind == "row", depth + 1)
        elif kind == "space":
            body = ""
        elif kind == "text":
            text = words(part.get("text"))
            labels.append(text)
            size = number(part.get("size"), 13, 9, 48)
            style.extend([f"font-size:max(13px,calc({size} * var(--pt)))", "color:" + ink(part.get("tone"))])
            if part.get("align") in ("right", "center"):
                style.append("text-align:" + part["align"])
            body = "<b>%s</b>" % esc(text) if part.get("bold") else esc(text)
        elif kind == "canvas":
            body = canvas(part, labels)
        elif kind == "bar":
            style.append("color:" + ink(part.get("fill"), "var(--tint)"))
            body = '<span style="width:%g%%"></span>' % (100 * number(part.get("hold"), high=1))
        elif kind == "facts":
            facts = [(words(f.get("name")), words(f.get("value")), ink(f.get("tone"))) for f in dicts(part.get("facts"))]
            labels.extend(f"{a} {b}" for a, b, _ in facts)
            body = "<dl>%s</dl>" % "".join('<div><dt>%s</dt><dd style="color:%s">%s</dd></div>' % (esc(a), c, esc(b)) for a, b, c in facts)
        else:
            continue
        css = ' style="%s"' % ";".join(style) if style else ""
        out.append(f'<div class="part-{kind}"{css}>{body}</div>')
    return "".join(out)


def draw(screen, name=""):
    """`screen` is the object, `name` the title of the extension when it is known."""
    kind, title, actions = screen.get("show"), words(screen.get("title")), dicts(screen.get("actions"))
    inside, says = "", ""
    if kind == "list":
        rows = [(words(r.get("title")), words(r.get("note")), words(r.get("tag"))) for r in dicts(screen.get("items"))[:6]]
        for k, row in enumerate(rows):
            inside += '<div class="pr%s"><b>%s</b><span>%s</span><em>%s</em></div>' % ((" on" if k == 0 else "",) + tuple(map(esc, row)))
        says = "a list: %s. The first row is selected" % ", ".join(" ".join(filter(None, r)) for r in rows)
    elif kind == "page" and dicts(screen.get("parts")):
        labels = [title]
        inside = '<div class="parts">%s</div>' % parts(screen["parts"], labels)
        says = "a page: " + ", ".join(filter(None, labels))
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
            inside += '<div class="pq"><span>%s</span><div>%s</div></div>' % (esc(words(f.get("label"))), answer or "<i>%s</i>" % (esc(words(f.get("value"))) or "&nbsp;"))
        says = "a form that asks for %s" % ", ".join(words(f.get("label")) for f in fields)
    elif kind == "type":
        text = words(screen.get("text"))
        inside = '<p class="pt"><u>%s</u>%s</p>' % (esc(text[:1]), esc(text[1:260]))
        says = "a text to type"
    if kind == "form":
        keys = "↵ %s · esc back" % words(screen.get("send"))
    else:
        first = "%s %s · " % ("Tab" if kind == "type" else "↵", words(actions[0].get("title"))) if actions else ""
        keys = first + ("⌘K actions · " if len(actions) > 1 else "") + "esc back"
    crumb = ("<b>%s</b> › " % esc(name) if name and name != title else "") + esc(title)
    copyable = 'class="copy"' in inside
    role, hidden = ("group", "") if copyable else ("img", ' aria-hidden="true"')
    return ('<div class="ground" role="%s" aria-label="LX1 shows %s."><div class="panel %s"%s><div class="ph">%s</div>'
            '<div class="pb">%s</div><div class="pf">%s</div></div></div>'
            % (role, esc(title or "an extension page") if copyable else esc(says), esc(words(kind)), hidden, crumb, inside, hints(keys)))
