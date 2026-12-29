#!/usr/bin/env python3
"""Builds the whole site into a folder that git does not see, then checks what it built. README.md says how.
Everything that depends on where the site lives comes from one setting, SITE."""
import argparse
import hashlib
import json
import os
import plistlib
import re
import shutil
import struct
import subprocess
import sys
from datetime import date
from html import escape
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.realpath(os.path.dirname(HERE))
sys.path.insert(0, HERE)

from check import check  # noqa: E402
from markdown import Reader, Stop, esc, headings  # noqa: E402
from screen import draw, ground  # noqa: E402

REPO = "https://github.com/louishuyng/muoi"
CATEGORIES = ["developer", "system", "writing", "web", "fun", "more"]
USES = {"network": "goes online", "files": "reads your files", "programs": "runs programs on this Mac"}
PHONE = "(max-width: 599px)"
DROP = ('<svg class="drop" viewBox="0 0 10 14" aria-hidden="true">'
        '<path d="M5 0C6 4 10 6 10 9.3A4.8 4.7 0 0 1 0 9.3C0 6 4 4 5 0Z"/></svg>')


# ---- Files
def read(path, raw=False):
    """A file of the repository. Never one that a link leads to: a stranger may have made the link."""
    full = os.path.join(ROOT, path)
    if os.path.realpath(full) != full:
        raise Stop("%s: this is a link, or not in the repository" % path)
    if not os.path.isfile(full):
        raise Stop("%s: this file is missing" % path)
    with open(full, "rb") as f:
        body = f.read()
    try:
        return body if raw else body.decode("utf-8")
    except UnicodeDecodeError:
        raise Stop("%s: this is not UTF-8" % path)


def object_of(path):
    try:
        value = json.loads(read(path))
    except ValueError as e:
        raise Stop("%s: this JSON is wrong: %s" % (path, e))
    if not isinstance(value, dict):
        raise Stop("%s: this has to be one JSON object" % path)
    return value


def size(body, path):
    """Width and height of a PNG or a WebP, so that the page does not jump when it arrives."""
    if body[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", body[16:24])
    if body[:4] == b"RIFF" and body[8:12] == b"WEBP":
        if body[12:16] == b"VP8X":
            return tuple(1 + int.from_bytes(body[k:k + 3], "little") for k in (24, 27))
        if body[12:16] == b"VP8 ":
            return tuple(v & 0x3FFF for v in struct.unpack("<HH", body[26:30]))
        if body[12:16] == b"VP8L":
            bits = int.from_bytes(body[21:25], "little")
            return 1 + (bits & 0x3FFF), 1 + (bits >> 14 & 0x3FFF)
    raise Stop("%s: a picture has to be a PNG or a WebP" % path)


def history():
    """{file: (first day, last day)} from one call to git. A file that is not committed yet gets today."""
    def git(*words):
        return subprocess.run(("git", "-C", ROOT) + words, capture_output=True, check=True).stdout.decode("utf-8")
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise Stop("git has only a part of the history, so the dates would be wrong. In a workflow, set fetch-depth: 0")
    days, day = {}, ""
    for line in git("-c", "core.quotePath=false", "log", "--format=%x00%cs", "--name-only").split("\n"):
        if line.startswith("\0"):
            day = line[1:]
        elif line:
            days[line] = (day, days.get(line, (day, day))[1])
    return days


def released(path):
    """(version, size of its .dmg) from GitHub's answer about the newest release, saved in the file `path`.
    Stops when that is not the app of this repository, so that no page speaks of a version nobody can download."""
    try:
        version = plistlib.loads(read("app/Info.plist", raw=True))["CFBundleShortVersionString"]
        with open(path, encoding="utf-8") as f:
            said = json.load(f)
        tag, files = said["tag_name"], {a["name"]: a["size"] for a in said["assets"] if a["state"] == "uploaded"}
    except (OSError, ValueError, KeyError, TypeError) as e:
        raise Stop("%s: this does not say what is released: %r" % (path, e))
    if tag != "v" + version or said.get("draft") or said.get("prerelease"):
        raise Stop("app/Info.plist says %s, and the newest release is %s. Release the app first" % (version, tag))
    if not files.get("Muoi-%s.dmg" % version):
        raise Stop("the release %s has no Muoi-%s.dmg to download" % (tag, version))
    first = re.search(r"^## (.+)$", read("CHANGELOG.md"), re.M)
    if not first or first[1].strip() != version:
        raise Stop("CHANGELOG.md starts with “%s”, and %s is released. The docs may be ahead of the app" % (first and first[1], version))
    return version, files["Muoi-%s.dmg" % version]


def spoken(day):
    y, m, d = day.split("-")
    return "%d %s %s" % (int(d), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(m) - 1], y)


# ---- The docs: pages.json says which heading of which file stands at which address
class File:
    def __init__(self, path):
        self.path, self.lines = path, read(path).split("\n")
        self.heads = headings(self.lines)
        self.names = {i + 1: name for i, _, _, name in self.heads}


class Page:
    def __init__(self, fields, group, file, k):
        self.at, self.name, self.asks = fields["at"], fields["name"], fields["asks"]
        self.title, self.about, self.group, self.file = fields["title"], fields["about"], group, file
        self.start, self.level, _, self.anchor = file.heads[k]
        self.end = next((i for i, level, _, _ in file.heads[k + 1:] if level <= self.level), len(file.lines))
        self.toc, self.clip = [], fields.get("clip")
        self.words = " ".join([self.title] + fields.get("words", []))


CHANGELOG = "/docs/changelog/"


class Docs:
    def __init__(self, site):
        self.site, self.files, self.pages, self.waiting = site, {}, [], set()
        for group in object_of("site/pages.json")["groups"]:
            for fields in group["pages"]:
                self.add(fields, group["group"])
        self.at = {p.at: p for p in self.pages}
        self.guide = [p for p in self.pages if p.at != CHANGELOG]
        if len(self.at) != len(self.pages):
            raise Stop("site/pages.json: an address is there twice")

    def file(self, path):
        if path not in self.files:
            self.files[path] = File(path)
        return self.files[path]

    def add(self, fields, group):
        at, path, waits = fields["at"], fields["file"], fields.get("waits")
        if not re.match(r"/([a-z0-9-]+/)+$", at):
            raise Stop("site/pages.json: %s: an address is made of a-z, 0-9 and -, and ends in /" % at)
        words = fields.get("words", [])
        if not isinstance(words, list) or not all(isinstance(w, str) for w in words):
            raise Stop("site/pages.json: %s: \"words\" is a list of words" % at)
        k = None
        if os.path.isfile(os.path.join(ROOT, path)):
            k = next((k for k, h in enumerate(self.file(path).heads) if h[2] == fields["heading"]), None)
        if k is None and not waits:
            raise Stop("site/pages.json: %s: %s has no heading “%s”" % (at, path, fields["heading"]))
        if k is None:
            self.waiting.add(at)
            return
        if waits:
            print("ready    %s is there now: remove \"waits\" in site/pages.json" % at)
        self.pages.append(Page(fields, group, self.files[path], k))

    def owner(self, file, i):
        """The page that shows line `i` of a file: the innermost one around it."""
        around = [p for p in self.pages if p.file is file and p.start <= i < p.end]
        return max(around, key=lambda p: p.start) if around else None

    # ---- Links
    def resolve(self, url, base, line):
        """The address that a link in the file `base` has on the site, or on GitHub when the site does not show it."""
        def stop(why):
            raise Stop("%s:%d: %s: %s" % (base, line, url, why))
        if re.match(r"https?://", url):
            return url
        if re.match(r"[a-zA-Z][\w+.-]*:", url):
            stop("a link starts with https:// or is a path")
        path, _, anchor = url.partition("#")
        if path.startswith("/"):
            page = self.at.get(path)
            if not page and path not in self.site.places:
                stop("there is no such page")
            if anchor and not (page and any(name == anchor for _, name, _ in page.toc)):
                stop("write the link to a heading as file.md#heading")
            return path + ("#" + anchor if anchor else "")
        path = os.path.normpath(os.path.join(os.path.dirname(base), path)) if path else base
        full = os.path.join(ROOT, path)
        if path.startswith("..") or not os.path.exists(full):
            stop("there is no such file")
        if os.path.isdir(full):
            return "%s/tree/main/%s" % (REPO, path)
        there = "%s/blob/main/%s" % (REPO, path)
        if not path.endswith(".md"):
            return there + ("#" + anchor if anchor else "")
        file = self.file(path)
        if not anchor:
            whole = next((p for p in self.pages if p.file is file and p.level == 1), None)
            return whole.at if whole else there
        head = next((h for h in file.heads if h[3] == anchor), None)
        if not head:
            stop("this file has no such heading")
        page = self.owner(file, head[0])
        if not page:
            return "%s#%s" % (there, anchor)
        return page.at if page.start == head[0] else "%s#%s" % (page.at, anchor)

    def picture(self, url, base, line, alt):
        path = os.path.normpath(os.path.join(os.path.dirname(base), url))
        if re.match(r"[a-z]+:|/", url) or path.startswith(".."):
            raise Stop("%s:%d: %s: a picture has to be a file of this repository" % (base, line, url))
        if not alt.strip():
            raise Stop("%s:%d: %s: say in the [ ] what the picture shows" % (base, line, url))
        if not os.path.isfile(os.path.join(ROOT, path)):
            raise Stop("%s:%d: %s: there is no such file" % (base, line, url))
        return self.still(path, alt, ' loading="lazy"')

    def still(self, path, alt, more=""):
        """A picture at half its pixels, so that it is sharp. A phone gets the one with -s in its name, when that lies beside it."""
        def parts(name):
            body = read(name, raw=True)
            wide, high = size(body, name)
            return self.site.asset(name.removeprefix("site/"), body), wide // 2, high // 2
        address, wide, high = parts(path)
        image = '<img src="%s" alt="%s" width="%d" height="%d"%s>' % (address, esc(alt), wide, high, more)
        small = "-s".join(os.path.splitext(path))
        if not os.path.isfile(os.path.join(ROOT, small)):
            return image
        return '<picture><source media="%s" srcset="%s" width="%d" height="%d">%s</picture>' % ((PHONE,) + parts(small) + (image,))

    # ---- One page
    def ways(self, addresses, base, line):
        rows = []
        for at in addresses:
            if at in self.waiting:
                continue
            if at not in self.at:
                raise Stop("%s:%d: %s: there is no such page" % (base, line, at))
            rows.append('<li><a href="%s"><b>%s</b><span>%s</span></a></li>' % (at, esc(self.at[at].name), esc(self.at[at].asks)))
        return '<ul class="ways">%s</ul>' % "".join(rows) if rows else ""

    def body(self, page):
        """Its section. In the place of a part that has a page of its own stands a link to that page."""
        file, lines, i = page.file, [], page.start + 1
        inside = sorted((p for p in self.pages if p.file is file and page.start < p.start < page.end), key=lambda p: p.start)
        for kid in inside:
            if kid.start < i:
                continue
            lines += [(n + 1, file.lines[n]) for n in range(i, kid.start)]
            last = next((k for k in reversed(range(len(lines))) if lines[k][1].strip()), None)
            if last is not None and lines[last][1].startswith(":::"):
                lines[last] = (lines[last][0], lines[last][1] + " " + kid.at)
            else:
                lines += [(kid.start + 1, ""), (kid.start + 1, ":::" + kid.at), (kid.start + 1, "")]
            i = kid.end
        lines += [(n + 1, file.lines[n]) for n in range(i, page.end)]

        def link(url, line, words):
            to = self.resolve(url, file.path, line)
            return '<a href="%s"%s>%s</a>' % (esc(to), "" if to[0] == "/" else ' rel="noopener"', words)
        reader = Reader(file.path, link, lambda url, line, alt: self.picture(url, file.path, line, alt), draw,
                        lambda ats, line: self.ways(ats, file.path, line), shift=1 - page.level, names=file.names)
        out = reader.read(lines, sections=True)
        page.toc = reader.heads
        return out

    def markdown(self, page):
        """The section as Markdown, with full addresses, for people and agents who take it elsewhere."""
        out, fenced = [], False
        for i in range(page.start, page.end):
            line = page.file.lines[i]
            if line.lstrip().startswith("```"):
                fenced = not fenced
            elif line.startswith(":::"):
                kids = [self.at[at] for at in line[3:].split() if at in self.at]
                line = "\n".join("- [%s](%s): %s" % (p.name, self.site.full(p.at), p.asks) for p in kids)
            elif not fenced:
                if i + 1 in page.file.names:
                    line = line[page.level - 1:]

                def full(m, n=i + 1):
                    if m[0][0] == "`":
                        return m[0]
                    picture = m[1] and self.picture(m[3], page.file.path, n, "-")
                    to = re.search(r'src="([^"]+)"', picture)[1] if picture else self.resolve(m[3], page.file.path, n)
                    return "%s](%s%s)" % (m[1] + m[2], self.site.full(to), m[4])
                line = re.sub(r"`+[^`]*`+(?!\]\()|(!?)(\[(?:[^\[\]`]|`[^`]*`)*)\]\(([^)\s]+)((?: +\"[^\"]*\")?)\)", full, line)
            out.append(line)
        return "\n".join(out).strip() + "\n"

    def html(self, page):
        body = self.body(page)
        near = []
        if page.at != CHANGELOG:
            k = self.guide.index(page)
            for kind, word, p in (("prev", "previous", self.guide[k - 1] if k else None),
                                  ("next", "next", self.guide[k + 1] if k + 1 < len(self.guide) else None)):
                near.append('<a class="%s" href="%s"><small>%s</small>%s</a>' % (kind, p.at, word, esc(p.name)) if p else "<span></span>")
        toc = ""
        if len(page.toc) > 1:
            rows = []
            step = sub = 0
            for level, name, words in page.toc:
                if level == 2:
                    step += 1
                    sub = 0
                else:
                    sub += 1
                number = f"{step:02d}.{sub}" if sub else f"{step:02d}"
                rows.append('<li class="l%d"><a href="#%s"><span class="number">%s</span><span>%s</span></a></li>'
                            % (level, name, number, esc(words)))
            toc = ('<details class="toc"><summary>'
                   '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 6h13M8 12h9M8 18h11M3 6h.2M3 12h.2M3 18h.2"/></svg>'
                   '<span class="label">On this page</span><span class="current"><span class="number"></span>'
                   '<span class="title">%d sections</span></span>'
                   '<svg class="arrow" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'
                   '</summary><ul>%s</ul></details>' % (len(page.toc), "".join(rows)))
        over = self.parent(page)
        path = '<a href="/docs/">docs</a><span aria-hidden="true">/</span>' + (
            '<a href="%s">%s</a>' % (over.at, esc(over.name.lower())) if over else "<span>%s</span>" % esc(page.group.lower()))
        example = re.match(r"/docs/examples/([a-z0-9-]+)/$", page.at)
        store = example and self.site.store.at.get(example[1])
        shown = '<p class="also"><a href="/store/%s/">%s in the store</a></p>' % (store["id"], esc(store["title"])) if store else ""
        name = 'Muỗi d<span class="bit">o</span>cs' if page.at == "/docs/" else esc(page.name)
        side = ""
        if page.at == CHANGELOG:
            path = '<a href="%s/releases">GitHub releases</a>' % REPO
        else:
            side = self.site.fill("sidebar.html", NAV=self.nav(page), FULL=self.site.art("belly-full.webp"), ASLEEP=self.site.art("blink-2.webp"))
        links = '<nav class="near" aria-label="Next pages">%s</nav>' % "".join(near) if near else ""
        return self.site.fill("docs.html", SIDE=side, PATH=path, MD=self.md(page), NAME=name, ASKS=esc(page.asks), TOC=toc, CLIP=self.clip(page),
                              BODY=body + shown, NEAR=links, EDIT="%s/edit/main/%s" % (REPO, page.file.path))

    def clip(self, page):
        """The clip of a page. Without a script, or with Reduce Motion, it is a still picture with controls."""
        if not page.clip:
            return ""
        (name, words), path = page.clip, "site/clips/%s" % page.clip[0]
        if any(os.path.isfile(os.path.join(ROOT, path + "-s" + end)) for end in (".mp4", ".webp")):
            read(path + "-s.webp", raw=True)  # the film and its still come together
            small, film = (self.site.asset("clips/" + name + end, read(path + end, raw=True)) for end in ("-s.mp4", ".mp4"))
            # Without a poster, Chromium paints over the responsive still.
            return ('<figure class="clip"><div class="film">%s<video poster="%s" muted playsinline controls preload="none" aria-labelledby="x-clip">'
                    '<source src="%s" media="%s"><source src="%s"></video></div><figcaption id="x-clip">%s</figcaption></figure>') % (
                        self.still(path + ".webp", ""), self.site.art("clear-poster.svg"), small, PHONE, film, esc(words))
        wide, high = size(read(path + ".webp", raw=True), path + ".webp")
        film, still = (self.site.asset("clips/" + name + end, read(path + end, raw=True)) for end in (".mp4", ".webp"))
        return ('<figure class="clip"><video src="%s" poster="%s" width="%d" height="%d" muted playsinline controls preload="none" '
                'aria-labelledby="x-clip"></video><figcaption id="x-clip">%s</figcaption></figure>') % (film, still, wide, high, esc(words))

    def parent(self, page):
        over = self.at.get(re.sub(r"[^/]+/$", "", page.at))
        return over if over and over.at != "/docs/" else None

    @staticmethod
    def md(page):
        return page.at.rstrip("/") + ".md"

    def nav(self, page):
        out, group = [], None
        for p in self.guide:
            if p.group != group:
                out.append("%s<details open><summary>%s</summary><ul>" % ("</ul></details>" if group else "", esc(p.group)))
                group = p.group
            out.append('<li><a href="%s"%s>%s%s</a></li>' % (p.at, ' aria-current="page"' if p is page else "", DROP, esc(p.name)))
        return "".join(out) + "</ul></details>"


# ---- The store. All of it is written by strangers: checked, escaped, and read without trust
class Store:
    def __init__(self, site):
        self.site, self.items = site, []
        self.withdrawn = object_of("extensions/stopped.json") if os.path.exists(os.path.join(ROOT, "extensions/stopped.json")) else {}
        for name in sorted(os.listdir(os.path.join(ROOT, "extensions"))):
            if os.path.isdir(os.path.join(ROOT, "extensions", name)) and name[0] not in "_." and name not in self.withdrawn:
                self.items.append(self.load(name))
        self.items.sort(key=lambda d: d["title"].lower())
        self.items.sort(key=lambda d: d["added"], reverse=True)
        self.at = {d["id"]: d for d in self.items}

    def load(self, name):
        folder = "extensions/%s" % name
        d = object_of(folder + "/muoi.json")

        def need(good, field):
            if not good:
                raise Stop("%s/muoi.json: “%s” is not what docs/publish-an-extension.md asks for" % (folder, field))
        need(d.get("id") == name and re.match(r"[a-z0-9-]{2,32}\Z", name), "id")
        need(re.match(r"[A-Za-z0-9-]{1,39}\Z", str(d.get("author"))), "author")
        need(d.get("category") in CATEGORIES, "category")
        for field in ("title", "about", "version", "license", "from"):
            need(isinstance(d.get(field), str) and d[field] and len(d[field]) <= 160, field)
        for field in ("words", "uses"):
            need(isinstance(d.get(field), list) and all(isinstance(v, str) for v in d[field]), field)
        need(all(v in USES for v in d["uses"]), "uses")
        days = [v for k, v in self.site.days.items() if k.startswith(folder + "/")] or [(self.site.today,) * 2]
        d.update(added=min(a for a, _ in days), updated=max(b for _, b in days))
        icon = read(folder + "/icon.png", raw=True)
        if size(icon, folder + "/icon.png") != (512, 512):
            raise Stop("%s/icon.png: this has to be 512 × 512" % folder)
        d["icon"] = self.site.asset("store/%s.png" % name, icon)
        return d

    @staticmethod
    def stranger(path, text, shift=1):
        """Words, code and links of a README. HTML in it is shown as text, and a link leads only to the web."""
        def link(url, _, words):
            return '<a href="%s" rel="nofollow ugc noopener">%s</a>' % (esc(url), words) if re.match(r"https?://", url) else words
        if len(text) > 20000:
            raise Stop("%s: this is too long" % path)
        lines = list(enumerate(text.split("\n"), 1))
        if lines[0][1].startswith("# "):
            lines = lines[1:]
        try:
            return Reader(path, link, loose=True, shift=shift).read(lines)
        except RecursionError:
            raise Stop("%s: this is nested too deep" % path)

    def card(self, d):
        return ('<li data-title="%s" data-category="%s" data-uses="%s" data-words="%s" data-author="%s" data-added="%s" data-updated="%s">'
                '<a class="card" href="/store/%s/"><img src="%s" alt="" width="52" height="52" loading="lazy"><b>%s</b><span class="line">%s</span>'
                '<span class="who">%s · <span class="when">added %s</span></span>'
                '<span class="tags"><span>%s</span><span>touches %s</span></span></a></li>') % tuple(map(esc, (
                    d["title"], d["category"], " ".join(d["uses"]), " ".join(d["words"]), d["author"], d["added"], d["updated"],
                    d["id"], d["icon"], d["title"], d["about"], d["author"], spoken(d["added"]), d["category"],
                    ", ".join(d["uses"]) or "nothing")))

    def html(self):
        n = len(self.items)
        return self.site.fill("store.html", CARDS="".join(map(self.card, self.items)), DROP=DROP, COUNT="%d extension%s" % (n, "" if n == 1 else "s"),
                              BITE=ground(560, 200, 300, 150, 92, 105, 9, "#6d6860", True), THIN=self.site.art("belly-thin.webp"),
                              SIT=self.site.art("sit.webp"))

    def item(self, d):
        folder = "extensions/%s" % d["id"]
        shots = sorted(f for f in os.listdir(os.path.join(ROOT, folder, "shots")) if f.endswith(".json"))
        if not shots:
            raise Stop("%s/shots: there is no screen to show" % folder)
        does = [USES[v] for v in d["uses"]]
        uses = ("It " + " and ".join(filter(None, [", ".join(does[:-1]), does[-1]])) + ".") if does else (
            "Nothing. It does not go online, read your files or run programs on this Mac.")
        facts = [("version", esc(d["version"])), ("updated", spoken(d["updated"])),
                 ("category", '<a href="/store/?category=%s">%s</a>' % (d["category"], d["category"])),
                 ("author", '<a href="https://github.com/%s" rel="nofollow ugc noopener">%s</a>' % (d["author"], d["author"])),
                 ("licence", esc(d["license"])), ("oldest Muỗi", esc(d["from"]))]
        example = "/docs/examples/%s/" % d["id"]
        guide = self.site.docs.at.get(example)
        return self.site.fill(
            "extension.html", ID=d["id"], TITLE=esc(d["title"]), LOWER=esc(d["title"].lower()), ABOUT=esc(d["about"]), AUTHOR=esc(d["author"]),
            CLIP=self.site.docs.clip(guide) if guide else "",
            ICON=d["icon"], SHOTS="".join("<li>%s</li>" % draw(object_of("%s/shots/%s" % (folder, f)), d["title"]) for f in shots), USES=uses,
            FACTS="".join("<div><dt>%s</dt><dd>%s</dd></div>" % f for f in facts), SOURCE="%s/tree/main/%s" % (REPO, folder), REPO=REPO,
            EXAMPLE='<p><a href="%s">how it is made</a></p>' % example if guide else "",
            README=self.stranger(folder + "/README.md", read(folder + "/README.md")),
            NEWS=self.stranger(folder + "/CHANGELOG.md", read(folder + "/CHANGELOG.md")))


# ---- The site
class Site:
    def __init__(self, address, out, release=None):
        parts = urlsplit(address)
        if parts.scheme not in ("http", "https") or not parts.netloc or parts.query or parts.fragment:
            raise Stop("SITE has to look like https://example.org or https://example.org/muoi, not %s" % address)
        self.address, self.base, self.out = address.rstrip("/"), parts.path.rstrip("/") + "/", out
        self.places, self.release = {"/", "/store/"}, release
        self.written, self.sitemap = {}, []
        self.today, self.days = date.today().isoformat(), history()

    def full(self, at):
        return self.address + at if at.startswith("/") else at

    def day(self, path):
        return self.days.get(path, (self.today,) * 2)[1]

    # ---- What it writes
    def write(self, path, body):
        full = os.path.join(self.out, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        body = body if isinstance(body, bytes) else body.encode("utf-8")
        if self.written.setdefault(path, body) != body:
            raise Stop("%s: two different files want this place" % path)
        with open(full, "wb") as f:
            f.write(body)

    def asset(self, name, body):
        """Puts a file into /assets/. The end of its address changes with its content, so nobody keeps an old one."""
        self.write("assets/" + name, body)
        body = body if isinstance(body, bytes) else body.encode("utf-8")
        return "/assets/%s?v=%s" % (name, hashlib.sha256(body).hexdigest()[:8])

    def art(self, name):
        self.write("assets/" + name, read("site/art/" + name, raw=True))
        return "/assets/" + name

    def fill(self, template, **values):
        """One pass, so that a [[NAME]] in somebody's text stays text."""
        def value(m):
            if m[1] not in values:
                raise Stop("site/frame/%s: nothing is known about [[%s]]" % (template, m[1]))
            return values[m[1]]
        return re.sub(r"\[\[([A-Z]+)\]\]", value, read("site/frame/" + template))

    def page(self, at, kind, main, title, about, trail=(), md="", day="", extra="", bar="", data=None):
        """The frame around one page. All addresses in it start at / and are moved under SITE at the end."""
        head = ['<title>%s</title>' % esc(title), '<meta name="description" content="%s">' % esc(about)]
        if at:
            full = self.full(at)
            head += ['<link rel="canonical" href="%s">' % full,
                     '<meta property="og:site_name" content="Muỗi">', '<meta property="og:type" content="website">',
                     '<meta property="og:title" content="%s">' % esc(title), '<meta property="og:description" content="%s">' % esc(about),
                     '<meta property="og:url" content="%s">' % full, '<meta property="og:image" content="%s">' % self.full(self.share),
                     '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
                     '<meta property="og:image:alt" content="Muỗi, a mosquito for your Mac: an engraved mosquito on black">',
                     '<meta name="twitter:card" content="summary_large_image">']
            self.sitemap.append((full, day))
        else:
            head.append('<meta name="robots" content="noindex">')
        if md:
            head.append('<link rel="alternate" type="text/markdown" href="%s">' % self.full(md))
        if trail:
            steps = [dict({"@type": "ListItem", "position": k, "name": name}, **({"item": self.full(to)} if to else {}))
                     for k, (name, to) in enumerate(trail, 1)]
            data = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": steps}
        if data:
            head.append('<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False).replace("<", "\\u003c"))
        section = {"docs": "/docs/", "store": "/store/", "changelog": CHANGELOG}.get(kind)
        links = "".join('<a href="%s"%s>%s</a>' % (to, ' aria-current="%s"' % ("page" if at == to else "true") if to == section else "", word)
                        for to, word in (("/docs/", "docs"), ("/store/", "store"), (CHANGELOG, "changelog")))
        text = self.fill("frame.html", HEAD="\n".join(head), KIND=kind, BASE=self.base, MAIN=main, LINKS=links, EXTRA=extra, BAR=bar, REPO=REPO,
                         RELEASEAPI=" https://api.github.com/repos/louishuyng/muoi/releases/latest" if kind == "home" else "",
                         MENU='<a class="menu" id="x-menu" href="#x-pages" aria-label="All pages"><svg viewBox="0 0 24 24" aria-hidden="true">'
                              '<path d="M4 7h16M4 12h11M4 17h16"/></svg></a>' if kind == "docs" else "",
                         CSS=self.css, JS=self.js, DELA=self.fonts["dela.woff2"], REDDIT=self.fonts["reddit.woff2"],
                         ICON=self.art("icon.png"), THIN=self.art("belly-thin.webp"), SIT=self.art("sit.webp"))
        if self.base != "/":
            text = re.sub(r'(\s(?:href|src|srcset|poster)=")/(?!/)', lambda m: m[1] + self.base, text)
        self.write("404.html" if not at else (at + "index.html").lstrip("/"), text)

    # ---- All of it
    def build(self):
        self.share = self.asset("share.jpg", read("site/art/share.jpg", raw=True))
        for name in ("blink-1", "blink-2", "sit", "left", "right", "you"):
            self.art(name + ".webp")
        self.fonts = {n: self.asset(n, read("site/art/" + n, raw=True)) for n in ("dela.woff2", "reddit.woff2", "mono.woff2")}
        skin = self.asset("skin.svg", ground(700, 420, 240, 300, 120, 190, 9, "#4a4640"))
        near = dict(self.fonts, **{"skin.svg": skin})
        self.css = self.asset("site.css", re.sub(r"url\(([^)]+)\)", lambda m: "url(%s)" % near[m[1]].rsplit("/", 1)[1], read("site/site.css")))
        self.js = self.asset("site.js", read("site/site.js"))
        self.write("assets/fonts-licence.txt", read("site/art/FONTS.txt"))

        self.store = Store(self)
        self.docs = Docs(self)
        for page in self.docs.pages:
            over = self.docs.parent(page)
            trail = [("Docs", "/docs/" if page.at != "/docs/" else "")] + ([(over.name, over.at)] if over else []) + (
                [(page.name, "")] if page.at != "/docs/" else [])
            kind = "changelog" if page.at == CHANGELOG else "docs"
            if kind == "changelog":
                trail = [(page.name, "")]
            self.page(page.at, kind, self.docs.html(page), page.title, page.about, trail, self.docs.md(page), self.day(page.file.path))
            self.write(self.docs.md(page).lstrip("/"), self.docs.markdown(page))

        words = object_of("site/pages.json")
        last = max([d["updated"] for d in self.store.items] or [self.today])
        self.page("/store/", "store", self.store.html(), words["store"]["title"], words["store"]["about"], [("Store", "")], day=last)
        for d in self.store.items:
            self.page("/store/%s/" % d["id"], "store", self.store.item(d), "%s: an extension for Muỗi" % d["title"], d["about"],
                      [("Store", "/store/"), (d["title"], "")], day=d["updated"])
        self.home(words["home"])
        self.page("", "lost", self.fill("404.html", THIN=self.art("belly-thin.webp"), SIT=self.art("sit.webp")),
                  "No page here · Muỗi", "There is no page at this address.")
        self.lists()

    def home(self, words):
        """site/home/: index.html is what stands in <main>, the rest is copied to /home/.
        An item of a list is left out while its page waits, and when its extension is withdrawn.
        <li class="release"></li> links to the latest stable GitHub release."""
        extra, folder = "", os.path.join(HERE, "home")
        for name in ("home.css", "home.js"):
            if os.path.isfile(os.path.join(folder, name)):
                body = read("site/home/" + name, raw=True)
                self.write("home/" + name, body)
                to = "/home/%s?v=%s" % (name, hashlib.sha256(body).hexdigest()[:8])
                extra += '<link rel="stylesheet" href="%s">' % to if name.endswith("css") else '<script src="%s" defer></script>' % to
        for where, _, names in os.walk(os.path.join(folder, "media")):
            for name in names:
                if not name.startswith("."):
                    path = os.path.relpath(os.path.join(where, name), HERE)
                    self.write(path, read("site/" + path, raw=True))
        bar = read("site/home/bar.html") if os.path.isfile(os.path.join(folder, "bar.html")) else ""
        site = {"@type": "WebSite", "@id": self.full("/#site"), "url": self.full("/"), "name": "Muỗi", "alternateName": ["Muoi", "Muỗi launcher"]}
        app = {"@type": "SoftwareApplication", "name": "Muỗi", "alternateName": "Muoi", "url": self.full("/"), "description": words["about"],
               "applicationCategory": "UtilitiesApplication", "operatingSystem": "macOS 15 or later, Apple silicon",
               "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "license": REPO + "/blob/main/LICENSE",
               "downloadUrl": REPO + "/releases/latest", "sameAs": REPO}
        label, target = "Latest release", "latest"
        if self.release:
            version, big = self.release[0], "%.1f MB" % (self.release[1] / 1e6)
            app.update(softwareVersion=version, fileSize=big)
            if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
                label, target = "Version " + version, "tag/v" + version
        now = '<li><a data-release href="%s/releases/%s">%s</a></li>' % (REPO, target, label)
        main = read("site/home/index.html").replace('<li class="release"></li>', now)
        for at in self.docs.waiting | {"/store/%s/" % name for name in self.store.withdrawn}:
            main = re.sub(r'\n?<li><a href="%s">.*?</a></li>' % re.escape(at), "", main)
        self.page("/", "home", main, words["title"], words["about"], day=self.day("site/home/index.html"), extra=extra, bar=bar,
                  data={"@context": "https://schema.org", "@graph": [site, app]})

    def lists(self):
        index = [[p.at, p.name, p.asks, p.group, [[name, text] for _, name, text in p.toc], p.words, p.about] for p in self.docs.pages]
        index += [["/store/", "Extension store", "Every extension, and what it touches.", "Store", []]]
        index += [["/store/%s/" % d["id"], d["title"], d["about"], "Store", [], " ".join(d["words"])] for d in self.store.items]
        self.write("search.json", json.dumps(index, ensure_ascii=False, separators=(",", ":")))
        rows = "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (escape(at), day) for at, day in self.sitemap)
        self.write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % rows)
        if self.base == "/":  # nobody reads a robots.txt that is not at the root of its host
            self.write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s\n" % self.full("/sitemap.xml"))
        out, group = ["# Muỗi", "", "> %s" % object_of("site/pages.json")["home"]["about"]], None
        for p in self.docs.pages:
            if p.group != group:
                group = p.group
                out += ["", "## %s" % group, ""]
            out.append("- [%s](%s): %s" % (p.name, self.full(self.docs.md(p)), p.asks))
        out += ["", "## Store", ""] + ["- [%s](%s): %s" % (d["title"], self.full("/store/%s/" % d["id"]), d["about"]) for d in self.store.items]
        self.write("llms.txt", "\n".join(out) + "\n")


def main():
    ask = argparse.ArgumentParser(description=__doc__)
    ask.add_argument("--site", default=os.environ.get("SITE") or "http://localhost:8000", help="the full address of the home page")
    ask.add_argument("--out", default=os.path.join(ROOT, "build", "site"), help="an empty folder, or one that this script made")
    ask.add_argument("--release", metavar="FILE", help="what GitHub says about the newest release, as JSON. Stops unless it is this version")
    args = ask.parse_args()
    out = os.path.abspath(args.out)
    if os.path.isdir(out) and os.listdir(out) and not os.path.isfile(os.path.join(out, "llms.txt")):
        sys.exit("stopped  %s holds something that this script did not make" % out)
    try:
        site = Site(args.site, out, released(args.release) if args.release else None)
        shutil.rmtree(out, ignore_errors=True)
        site.build()
    except Stop as e:
        sys.exit("stopped  %s" % e)
    for at in sorted(site.docs.waiting):
        print("waits    %s" % at)
    wrong, heavy = check(out, site.address)
    for line in wrong:
        print("wrong    %s" % line)
    print("%s  %d pages for %s, %d KB, the heaviest first view is %d KB (%s)" % (
        "stopped" if wrong else "built  ", len(site.sitemap), site.address, sum(map(len, site.written.values())) // 1024, heavy[0] // 1024, heavy[1]))
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
