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
from itertools import groupby
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.realpath(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import components  # noqa: E402
from check import check  # noqa: E402
from changelog import web_picture  # noqa: E402
from markdown import Reader, Stop, code_block, esc, headings  # noqa: E402
from scenes import Parts, Sheet, launcher, opening, scenes, units  # noqa: E402
from screen import draw  # noqa: E402

# Every address on the site comes from these. --site says where a build is going to live.
SITE = "https://lx1.sh"
REPOSITORY = "louishuyng/LX1"
REPO = "https://github.com/" + REPOSITORY
RELEASE_API = "https://api.github.com/repos/%s/releases/latest" % REPOSITORY
HERE_ON = "1.6.0"  # the first release with the name LX1
CATEGORIES = ["developer", "system", "writing", "web", "fun", "more"]
USES = {"network": "goes online", "files": "reads your files", "programs": "runs programs on this Mac"}
PHONE = "(max-width: 599px)"
# The sounds of the app that home plays. They are its own files, in app/sounds/.
CUES = ("move1", "move2", "move3", "held", "show", "open", "turn", "done", "no", "intro")
LENS = '<svg class="lens" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 20 20"/></svg>'
# The letters are written as codes, so that a script that renames every file leaves this check alone.
OLD_NAME = re.compile(r"Mu\u1ed7i|Mu\x6fi\b(?![-.]| Recovery)|MU\u1ed6I")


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
    """(version, size of its .dmg, UTC publication day) from GitHub's newest release in `path`.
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
    if not files.get("LX1-%s.dmg" % version):
        raise Stop("the release %s has no LX1-%s.dmg to download" % (tag, version))
    first = re.search(r"^## (.+)$", read("CHANGELOG.md"), re.M)
    if not first or first[1].strip() != version:
        raise Stop("CHANGELOG.md starts with “%s”, and %s is released. The docs may be ahead of the app" % (first and first[1], version))
    try:
        day = date.fromisoformat(said["published_at"].split("T")[0]).isoformat()
    except (AttributeError, KeyError, ValueError) as e:
        raise Stop("The GitHub release needs a valid published_at date") from e
    return version, files["LX1-%s.dmg" % version], day


def spoken(day):
    y, m, d = day.split("-")
    return "%d %s %s" % (int(d), "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(m) - 1], y)


def oldest(version):
    """The oldest LX1 an extension runs in. None is older than HERE_ON, whatever its lx1.json still says."""
    return max(version, HERE_ON, key=lambda v: [int(n) for n in v.split(".")])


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
        self.step, self.icon, self.scene = fields.get("step"), fields.get("icon"), fields.get("scene")
        self.words = " ".join([self.title] + fields.get("words", []))


CHANGELOG = "/docs/changelog/"
ARCHIVE = "See earlier releases on GitHub"
KINDS = {"New": "new", "Improved": "improved", "Fixed": "fixed"}


def older_releases(page):
    return [h for h in page.file.heads if h[1] == 2 and page.start < h[0] < page.end][7:]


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
        if not fields.get("icon"):
            raise Stop("site/pages.json: %s: a page needs an \"icon\" of site/art/icons/48" % at)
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
        if url.startswith(SITE + "/"):
            url = url[len(SITE):]
        if re.match(r"https?://", url):
            return url
        if re.match(r"[a-zA-Z][\w+.-]*:", url):
            stop("a link starts with https:// or is a path")
        path, _, anchor = url.partition("#")
        if path.startswith("/"):
            page = self.at.get(path)
            if not page and path not in self.site.places:
                stop("there is no such page")
            if path == components.AT and anchor:
                if not any(name == anchor for name, _ in self.site.component_heads):
                    stop("there is no such component")
            elif anchor and not (page and any(name == anchor for _, name, _ in page.toc)):
                stop("write the link to a heading as file.md#heading")
            return path + ("#" + anchor if anchor else "")
        path = os.path.normpath(os.path.join(os.path.dirname(base), path)) if path else base
        full = os.path.join(ROOT, path)
        if path.startswith("..") or not os.path.exists(full):
            stop("there is no such file")
        if re.fullmatch(r"site/clips/[a-z0-9-]+\.mp4", path):
            return self.site.asset(path.removeprefix("site/"), read(path, raw=True))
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

        # Keep site illustrations out of release notes and the security policy.
        if page.step:
            heading, picture = page.step
            for start, level, title, _ in file.heads:
                if page.start <= start < page.end and title == heading:
                    end = next((n for n, depth, _, _ in file.heads if start < n < page.end and depth <= level), page.end)
                    at = next((j for j, (line, _) in enumerate(lines) if line > end), len(lines))
                    lines[at:at] = [(end, ""), (end, picture), (end, "")]
                    break

        if page.at != CHANGELOG:
            lines = [(n, line) for n, line in ((n, self.shown(line, file.path)) for n, line in lines) if line is not None]

        def link(url, line, words):
            to = self.resolve(url, file.path, line)
            return '<a href="%s"%s>%s</a>' % (esc(to), "" if to[0] == "/" else ' rel="noopener"', words)
        reader = Reader(file.path, link, lambda url, line, alt: self.picture(url, file.path, line, alt), draw,
                        lambda ats, line: self.ways(ats, file.path, line), shift=1 - page.level, names=file.names)
        out = self.releases(reader, lines, page) if page.at == CHANGELOG else reader.read(lines, sections=True)
        page.toc = reader.heads
        return out

    def shown(self, line, base, old=False):
        """The line, or None for a picture that still shows the old look. A film that does is no longer offered.
        An `old` release keeps its words, and nobody draws its pictures again."""
        def waits(url):
            return not re.match(r"[a-z]+:|[/#]", url) and self.site.held(os.path.normpath(os.path.join(os.path.dirname(base), url)), old)
        line = web_picture(line)
        m = re.match(r" *!\[[^\]]*\]\(([^)\s]+)[^)]*\) *$", line)
        if m:
            return None if waits(m[1]) else line
        m = re.match(r"\[[^\]]*\]\(([^)\s]+\.mp4)\): (.+)", line)
        return m[2][0].upper() + m[2][1:] if m and waits(m[1]) else line

    def releases(self, reader, lines, page):
        older = older_releases(page)
        end = older[0][0] + 1 if older else page.end + 1
        lines = [(n, line) for n, line in lines if n < end]
        starts = [i for i, (n, line) in enumerate(lines) if n in reader.names and line.startswith("## ")]
        if not starts:
            return reader.read(lines)
        out = [reader.read(lines[:starts[0]])]
        for start, end in zip(starts, starts[1:] + [len(lines)]):
            n, heading = lines[start]
            version = heading[3:].strip()
            said = self.site.changes.get(version, {})
            day, changes = said.get("day", ""), said.get("changes", {})
            if self.site.release and version == self.site.release[0]:
                day = self.site.release[2]
            stamp = '<time datetime="%s">%s</time>' % (day, spoken(day)) if day else '<span>Preview</span>'
            out.append('<section class="release-note"><div class="num">%s<div class="stamp">%s</div></div><div class="what">' % (reader.heading(n, heading), stamp))
            if said.get("title"):
                out.append('<p class="benefit">%s</p>' % esc(said["title"]))
            groups, intro = {}, []
            group = intro
            for number, line in lines[start + 1:end]:
                line = self.shown(line, page.file.path, version != HERE_ON)
                if line is None:
                    continue
                if line.startswith("- "):
                    label = re.match(r"- \*\*(.+?)\*\*", line)
                    name = label[1].rstrip(":") if label else ""
                    change = (changes.get(name) or ["Improved", "Features"]) + [None]
                    group = [(number, re.sub(r"^- (\*\*.+?\*\* ?)?", "", line))]
                    groups.setdefault(change[0], []).append((name, change[1], change[2], group))
                elif line and not line[0].isspace():
                    group = intro
                    group.append((number, line))
                else:
                    group.append((number, line[2:] if group is not intro else line))
            out.append(reader.read(intro))
            for kind in KINDS:
                if kind in groups:
                    out.append('<div class="group"><h3 class="kind">%s%s</h3><ul>' % (self.site.parts.svg("signs/%s.svg" % KINDS[kind], 24), kind))
                    for name, icon, drawn, body in groups[kind]:
                        picture = self.site.release_picture(drawn) if drawn else ""
                        mark = self.site.parts.logo(28) if icon == "Logo" else self.site.parts.icon(icon, 28)
                        out.append('<li%s>%s<div>%s%s%s</div></li>' % (' class="full"' if 'class="both"' in picture else "", mark,
                                   "<b>%s</b>" % reader.inline(name, body[0][0]) if name else "", reader.read(body), picture))
                    out.append("</ul></div>")
            out.append("</div></section>")
        if older:
            anchors = "".join('<span id="%s"></span>' % esc(name) for _, _, _, name in older)
            out.append('<p class="older">%s<a href="%s/releases" rel="noopener">%s</a></p>' % (anchors, REPO, ARCHIVE))
        return "\n".join(out)

    def markdown(self, page):
        """The section as Markdown, with full addresses, for people and agents who take it elsewhere."""
        out, fenced, version = [], False, HERE_ON
        older = older_releases(page) if page.at == CHANGELOG else []
        for i in range(page.start, older[0][0] if older else page.end):
            line = page.file.lines[i]
            if page.at == CHANGELOG and line.startswith("## "):
                version = line[3:].strip()
            if not fenced:
                line = self.shown(line, page.file.path, version != HERE_ON)
                if line is None:
                    continue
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
        if older:
            out.extend(("", "[%s](%s/releases)" % (ARCHIVE, REPO)))
        return "\n".join(out).strip() + "\n"

    def html(self, page):
        body = self.body(page)
        near = []
        if page.at != CHANGELOG:
            k = self.guide.index(page)
            for kind, word, p in (("prev", "Previous", self.guide[k - 1] if k else None),
                                  ("next", "Next", self.guide[k + 1] if k + 1 < len(self.guide) else None)):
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
            toc = ('<details class="toc"><summary><span class="sr">On this page</span>'
                   '<span class="number">01</span><span class="title">%s</span>'
                   '<span class="arrow" aria-hidden="true"></span>'
                   '<progress aria-label="Reading progress" max="1" value="0"></progress>'
                   '</summary><ul>%s</ul></details>' % (esc(page.toc[0][2]), "".join(rows)))
        over = self.parent(page)
        path = '<a href="/docs/">Docs</a><span aria-hidden="true">/</span>' + (
            '<a href="%s">%s</a>' % (over.at, esc(over.name)) if over else "<span>%s</span>" % esc(page.group))
        example = re.match(r"/docs/examples/([a-z0-9-]+)/$", page.at)
        store = example and self.site.store.at.get(example[1])
        shown = '<p class="also"><a href="/store/%s/">%s in the store</a></p>' % (store["id"], esc(store["title"])) if store else ""
        side = top = ""
        if page.at == CHANGELOG:
            path = '<a href="%s/releases">GitHub releases</a>' % REPO
            top = self.site.news
        else:
            side = self.site.fill("sidebar.html", NAV=self.nav(page))
            if page.scene:
                top = opening(self.site.scenes, self.scene(page))
        links = '<nav class="near" aria-label="Next pages">%s</nav>' % "".join(near) if near else ""
        return self.site.fill("docs.html", SIDE=side, PATH=path, MD=self.md(page), NAME=esc(page.name), ASKS=esc(page.asks), TOC=toc, SCENE=top,
                              CLIP="" if page.at == CHANGELOG else self.clip(page.clip),
                              BODY=body + shown, NEAR=links, EDIT="%s/edit/main/%s" % (REPO, page.file.path))

    def scene(self, page):
        """The name of its opening scene and the words under it, in which a key such as ⌘G gets its cap."""
        name, words = page.scene
        return name, re.sub(r"(?<![\w>⌘⌥⇧⌃])([⌘⌥⇧⌃]+(?:Space|[A-Z0-9.,↵])|↵)", r"<kbd>\1</kbd>", words)

    def clip(self, clip):
        """The clip of a page: its name and its words. Without a script, or with Reduce Motion, it is a still picture with controls."""
        if not clip:
            return ""
        name, words = clip
        path = "site/clips/" + name
        if self.site.held(path + ".mp4") or self.site.held(path + ".webp"):
            return ""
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
        out = ['<label class="find">%s<input type="search" aria-label="Find a guide" placeholder="Find a guide…" hidden></label><p role="status"></p>' % LENS]
        for group, guides in groupby(self.guide, key=lambda p: p.group):
            guides = list(guides)
            out.append("<details%s><summary>%s<span>%d</span></summary><ul>" % (" open" if page in guides else "", esc(group), len(guides)))
            for p in guides:
                out.append('<li data-asks="%s"><a href="%s"%s>%s<span>%s</span></a></li>' % (
                    esc(p.asks), p.at, ' aria-current="page"' if p is page else "", self.site.parts.icon(p.icon, 20), esc(p.name)))
            out.append("</ul></details>")
        return "".join(out)


# ---- The store. All of it is written by strangers: checked, escaped, and read without trust
class Store:
    def __init__(self, site):
        self.site, self.items = site, []
        self.films = object_of("site/pages.json")["store"]["films"]
        self.withdrawn = object_of("extensions/stopped.json") if os.path.exists(os.path.join(ROOT, "extensions/stopped.json")) else {}
        for name in sorted(os.listdir(os.path.join(ROOT, "extensions"))):
            if os.path.isdir(os.path.join(ROOT, "extensions", name)) and name[0] not in "_." and name not in self.withdrawn:
                self.items.append(self.load(name))
        self.items.sort(key=lambda d: d["title"].lower())
        self.items.sort(key=lambda d: d["added"], reverse=True)
        self.at = {d["id"]: d for d in self.items}

    def load(self, name):
        folder = "extensions/%s" % name
        d = object_of(folder + "/lx1.json")

        def need(good, field):
            if not good:
                raise Stop("%s/lx1.json: “%s” is not what docs/publish-an-extension.md asks for" % (folder, field))
        need(d.get("id") == name and re.match(r"[a-z0-9-]{2,32}\Z", name), "id")
        need(re.match(r"[A-Za-z0-9-]{1,39}\Z", str(d.get("author"))), "author")
        need(d.get("category") in CATEGORIES, "category")
        for field in ("title", "about", "version", "license", "from"):
            need(isinstance(d.get(field), str) and d[field] and len(d[field]) <= 160, field)
        need(re.match(r"\d{1,6}(\.\d{1,6}){1,3}\Z", d["from"], re.ASCII), "from")
        for field in ("words", "uses"):
            need(isinstance(d.get(field), list) and all(isinstance(v, str) for v in d[field]), field)
        features = d.setdefault("features", [])
        need(isinstance(features, list) and len(features) in (0, 3, 4, 5) and all(isinstance(v, str) and 10 <= len(v) <= 80 for v in features), "features")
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
                '<a class="card" href="/store/%s/"><img src="%s" alt="" width="32" height="32" loading="lazy"><b>%s</b><span class="line">%s</span>'
                '<span class="who">%s · <span class="when">Added %s</span></span>'
                '<span class="tags"><span>%s</span><span>Touches %s</span></span></a></li>') % tuple(map(esc, (
                    d["title"], d["category"], " ".join(d["uses"]), " ".join(d["words"]), d["author"], d["added"], d["updated"],
                    d["id"], d["icon"], d["title"], d["about"], d["author"], spoken(d["added"]), d["category"].title(),
                    ", ".join(d["uses"]) or "nothing")))

    def html(self):
        n = len(self.items)
        return self.site.fill("store.html", CARDS="".join(map(self.card, self.items)), LENS=LENS, ICON=self.site.parts.icon("Extensions", 32), COUNT="%d extension%s" % (n, "" if n == 1 else "s"),
                              SIT=self.site.parts.svg("situations/not-found.svg", 64))

    def clip(self, name):
        """The film of an extension and its words: that of its guide, or its own by its id when no guide tells how it is made."""
        guide = self.site.docs.at.get("/docs/examples/%s/" % name)
        if guide and guide.clip:
            return guide.clip
        words = self.films.get(name)
        return [name, words] if words else None

    def samples(self, d):
        folder = "extensions/%s" % d["id"]
        shots = sorted(f for f in os.listdir(os.path.join(ROOT, folder, "shots")) if f.endswith(".json"))
        if not shots:
            raise Stop("%s/shots: there is no screen to show" % folder)
        return "".join("<li>%s</li>" % draw(object_of("%s/shots/%s" % (folder, f)), d["title"]) for f in shots)

    def item(self, d):
        folder = "extensions/%s" % d["id"]
        does = [USES[v] for v in d["uses"]]
        uses = ("It " + " and ".join(filter(None, [", ".join(does[:-1]), does[-1]])) + ".") if does else (
            "Nothing. It does not go online, read your files or run programs on this Mac.")
        facts = [("Version", esc(d["version"])), ("Updated", spoken(d["updated"])),
                 ("Category", '<a href="/store/?category=%s">%s</a>' % (d["category"], d["category"].title())),
                 ("Author", '<a href="https://github.com/%s" rel="nofollow ugc noopener">%s</a>' % (d["author"], d["author"])),
                 ("Licence", esc(d["license"])), ("Oldest LX1", esc(oldest(d["from"])))]
        example = "/docs/examples/%s/" % d["id"]
        guide = self.site.docs.at.get(example)
        return self.site.fill(
            "extension.html", ID=d["id"], TITLE=esc(d["title"]), ABOUT=esc(d["about"]), AUTHOR=esc(d["author"]), VERSION=esc(d["version"]),
            META=esc("%s · Touches %s · Added %s" % (d["category"].title(), ", ".join(d["uses"]) or "nothing", spoken(d["added"]))),
            CLIP=self.site.docs.clip(self.clip(d["id"])),
            ICON=d["icon"], SHOTS=self.site.samples[d["id"]], USES=uses,
            DOES="<div class=\"does\"><h2>What it does</h2><ul>%s</ul></div>" % "".join("<li>%s</li>" % esc(v) for v in d["features"]) if d["features"] else "",
            FACTS="".join("<div><dt>%s</dt><dd>%s</dd></div>" % f for f in facts), SOURCE="%s/tree/main/%s" % (REPO, folder), REPO=REPO,
            EXAMPLE='<p><a href="%s">How it is made</a></p>' % example if guide else "",
            README=self.stranger(folder + "/README.md", read(folder + "/README.md")),
            NEWS=self.stranger(folder + "/CHANGELOG.md", read(folder + "/CHANGELOG.md")))


# ---- The site
class Site:
    def __init__(self, address, out, release=None):
        parts = urlsplit(address)
        if parts.scheme not in ("http", "https") or not parts.netloc or parts.query or parts.fragment:
            raise Stop("SITE has to look like https://example.org or https://example.org/lx1, not %s" % address)
        self.address, self.base, self.out = address.rstrip("/"), parts.path.rstrip("/") + "/", out
        self.places, self.release = {"/", "/store/", components.AT}, release
        self.written, self.sitemap = {}, []
        self.today, self.days = date.today().isoformat(), history()
        self.changes = object_of("site/changes.json")
        self.old_look = dict(line.split("  ", 1) for line in read("site/redraw.txt").split("\n") if line and line[0] != "#")
        self.kept_back, self.sheet = set(), Sheet()
        self.parts = Parts(lambda name: read("site/art/" + name), self.drawing)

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

    def held(self, path, old=False):
        """Whether a picture still shows the look before LX1. site/redraw.txt knows it by its content, so a new drawing
        at the same place is shown at once. A release stops while one is missing that is not from an old release."""
        if not os.path.isfile(os.path.join(ROOT, path)) or hashlib.sha256(read(path, raw=True)).hexdigest() not in self.old_look:
            return False
        if not old:
            self.kept_back.add(path)
        return True

    def drawing(self, name):
        """The address of a picture of site/art, or of the icon of an extension as store/<id>.png."""
        m = re.fullmatch(r"store/([a-z0-9-]+)\.png", name)
        return self.asset(name, read("extensions/%s/icon.png" % m[1] if m else "site/art/" + name, raw=True))

    def art(self, name):
        self.write("assets/" + name, read("site/art/" + name, raw=True))
        return "/assets/" + name

    def share(self, at, kind):
        """The picture that a chat or a search engine shows for a page, and what is on it. site/pictures/web.py makes them."""
        name = at.strip("/").replace("/", "-") if kind == "store" else kind
        if kind == "store" and not os.path.isfile(os.path.join(ROOT, "site/art/share", name + ".jpg")):
            name = "store"  # a new extension, until its picture is made
        if kind == "home":
            return self.drawing("share.jpg"), "The logo of LX1, a cat with an eyepatch, beside the words A keyboard launcher for macOS"
        shows = {"docs": "The word Docs beside nine icons of LX1", "store": "The word Extensions beside the icons of extensions for LX1",
                 "components": "The word Components beside a list for LX1 in JSON", "changelog": "The word Changelog below ribbons in the colours of the LX1 themes"}
        return self.drawing("share/%s.jpg" % name), shows.get(name) or "The icon and the name of %s, an extension for LX1" % self.store.at[name[6:]]["title"]

    def fill(self, template, **values):
        """One pass, so that a [[NAME]] in somebody's text stays text."""
        def value(m):
            if m[1] not in values:
                raise Stop("site/frame/%s: nothing is known about [[%s]]" % (template, m[1]))
            return values[m[1]]
        return re.sub(r"\[\[([A-Z]+)\]\]", value, read("site/frame/" + template))

    def page(self, at, kind, main, title, about, trail=(), md="", day="", extra="", bar="", data=()):
        """The frame around one page. All addresses in it start at / and are moved under SITE at the end."""
        # A result of a search engine stands alone, so the title names LX1 where there is room for it.
        named = title if "LX1" in title or len(title) > 54 else title + " · LX1"
        head = ['<title>%s</title>' % esc(named), '<meta name="description" content="%s">' % esc(about)]
        if at:
            full = self.full(at)
            share, shows = self.share(at, kind)
            head += ['<meta name="robots" content="max-image-preview:large">', '<link rel="canonical" href="%s">' % full,
                     '<meta property="og:site_name" content="LX1">', '<meta property="og:type" content="website">',
                     '<meta property="og:title" content="%s">' % esc(title), '<meta property="og:description" content="%s">' % esc(about),
                     '<meta property="og:url" content="%s">' % full, '<meta property="og:image" content="%s">' % self.full(share),
                     '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
                     '<meta property="og:image:alt" content="%s">' % esc(shows),
                     '<meta name="twitter:card" content="summary_large_image">']
            self.sitemap.append((full, day))
        else:
            head.append('<meta name="robots" content="noindex">')
        if md:
            head.append('<link rel="alternate" type="text/markdown" href="%s">' % self.full(md))
        data = list(data)
        if at and not data:
            # A guide says here what it is about, when it changed and which site it belongs to.
            site = {"@type": "WebSite", "@id": self.full("/#site"), "url": self.full("/"), "name": "LX1"}
            data = [{"@type": "TechArticle" if kind == "docs" else "CollectionPage" if at == "/store/" else "WebPage", "@id": full, "url": full,
                     "headline" if kind == "docs" else "name": title, "description": about, "image": self.full(share), "dateModified": day,
                     "inLanguage": "en", "isPartOf": site}]
            if kind == "docs":
                data[0].update(author={"@type": "Organization", "name": "LX1", "url": self.full("/")},
                               about={"@type": "SoftwareApplication", "name": "LX1", "operatingSystem": "macOS", "applicationCategory": "UtilitiesApplication", "url": self.full("/")})
        if trail:
            steps = [dict({"@type": "ListItem", "position": k, "name": name}, **({"item": self.full(to)} if to else {}))
                     for k, (name, to) in enumerate(trail, 1)]
            data.append({"@type": "BreadcrumbList", "itemListElement": steps})
        if data:
            head.append('<script type="application/ld+json">%s</script>' % json.dumps({"@context": "https://schema.org", "@graph": data}, ensure_ascii=False).replace("<", "\\u003c"))
        section = {"docs": "/docs/", "store": "/store/", "components": components.AT, "changelog": CHANGELOG}.get(kind)
        links = "".join('<a href="%s" data-word="%s"%s>%s</a>' % (to, word, ' aria-current="%s"' % ("page" if at == to else "true") if to == section else "", word)
                        for to, word in (("/docs/", "Docs"), ("/store/", "Extensions"), (components.AT, "Components"), (CHANGELOG, "Changelog")))
        if kind != "home":
            bar = self.fill("search.html", LENS=LENS, KEYS=self.parts.caps("⌘K"),
                            MENU='<a class="menu" id="x-menu" href="#x-pages" aria-label="All pages"><svg class="lens" viewBox="0 0 24 24" aria-hidden="true">'
                                 '<path d="M4 7h16M4 12h16M4 17h10"/></svg></a>' if kind == "docs" else "")
        header = self.fill("bar.html", LINKS=links, REPO=REPO, CONTROLS=bar,
                           LOGO=self.parts.logo(40), WORD=self.parts.svg("wordmark.svg", 64, box="0 0 168 80"))
        text = self.fill("home.html" if kind == "home" else "frame.html", HEAD="\n".join(head), KIND=kind, BASE=self.base, MAIN=main,
                         EXTRA=extra, BAR=header, BARCSS=self.bar_css, REPO=REPO, RELEASEAPI=" " + RELEASE_API if kind == "home" else "",
                         CSS=self.css, SCENES=self.scene_css, JS=self.js, INTER=self.fonts["inter-latin.woff2"],
                         ICON=self.icon, FAVICON=self.favicon, TOUCH=self.touch, SIT=self.parts.svg("situations/not-found.svg", 64))
        text = self.sheet.classes(text)
        if "style=" in re.sub(r"<(script|pre|code)\b.*?</\1>", "", text, flags=re.S) and re.search(r"<[^>]+ style=", text):
            raise Stop("%s: the policy of the site forbids a style in a tag" % (at or "404"))
        if self.base != "/":
            text = re.sub(r'(\s(?:href|src|srcset|poster)=")/(?!/)', lambda m: m[1] + self.base, text)
        self.write("404.html" if not at else (at + "index.html").lstrip("/"), text)

    # ---- All of it
    def build(self):
        self.favicon, self.icon, self.touch = (self.asset(n, read("site/art/" + n, raw=True)) for n in ("favicon.svg", "favicon-32.png", "icon.png"))
        fonts = ("mono.woff2", "inter-latin.woff2", "inter-vietnamese.woff2", "space-grotesk-latin.woff2", "space-grotesk-vietnamese.woff2")
        self.fonts = {n: self.asset(n, read("site/art/" + n, raw=True)) for n in fonts}

        def stylesheet(name, more=""):
            body = re.sub(r"url\(([^)]+)\)", lambda m: "url(%s)" % self.fonts[m[1]].rsplit("/", 1)[1], read("site/" + name))
            return self.asset(name, (units(body) if name != "site.css" else re.sub(r"[^{};]+;", lambda m: units(m[0]), body)) + more)

        # The drawn parts come first: their styles become classes, and every page is named after the sheet with them.
        self.scenes = {name: self.sheet.classes(html) for name, html in scenes(self.parts).items()}
        self.news, lost = self.sheet.classes(self.release_art()), self.sheet.classes(self.lost())
        self.sheet.classes("".join(self.parts.icon("Notes", size) for size in (20, 28, 32)) + self.parts.logo(28) + self.parts.logo(40) + self.parts.svg("wordmark.svg", 64) + "".join(self.parts.svg("situations/not-found.svg", s) for s in (24, 64))
                           + self.parts.bar("", "") + self.release_picture({"drawn": "face"}) + self.release_picture({"drawn": "both"}))
        self.store = Store(self)
        self.samples = {d["id"]: self.sheet.classes(self.store.samples(d)) for d in self.store.items}
        known = len(self.sheet.rules)
        self.css = stylesheet("site.css")
        self.bar_css = stylesheet("bar.css")
        self.scene_css = stylesheet("scenes.css", self.sheet.css())
        self.js = self.asset("site.js", read("site/site.js"))
        self.write("assets/fonts-licence.txt", read("site/art/FONTS.txt"))

        self.docs = Docs(self)

        def still(path, alt, more):
            return opening(self.scenes, ("small-storage", "Drawn from the folders that the example invents.")) if self.held(path) else self.docs.still(path, alt, more)
        gallery, self.component_heads = components.gallery(read, REPO, self.art("extension-template.png"), still)

        for page in self.docs.pages:
            over = self.docs.parent(page)
            trail = [("Docs", "/docs/" if page.at != "/docs/" else "")] + ([(over.name, over.at)] if over else []) + (
                [(page.name, "")] if page.at != "/docs/" else [])
            kind = "changelog" if page.at == CHANGELOG else "docs"
            if kind == "changelog":
                trail = [(page.name, "")]
            self.page(page.at, kind, self.docs.html(page), page.title, page.about, trail, self.docs.md(page), self.day(page.file.path))
            self.write(self.docs.md(page).lstrip("/"), self.docs.markdown(page))

        self.page(components.AT, "components", gallery, "Components for LX1 extensions, ready to copy", components.ABOUT,
                  day=max(self.day(path) for path in ("site/components.py", components.STORAGE, "site/pictures/visits.json", "extensions/_storage/lx1.json")),
                  extra='<link rel="stylesheet" href="%s">' % stylesheet("components.css"))
        words = object_of("site/pages.json")
        last = max([d["updated"] for d in self.store.items] or [self.today])
        self.page("/store/", "store", self.store.html(), words["store"]["title"], words["store"]["about"], [("Store", "")], day=last)
        free = {"@type": "Offer", "price": "0", "priceCurrency": "USD"}
        for d in self.store.items:
            self.page("/store/%s/" % d["id"], "store", self.store.item(d), "%s: an extension for LX1" % d["title"], d["about"],
                      [("Store", "/store/"), (d["title"], "")], day=d["updated"],
                      data=[{"@type": "SoftwareApplication", "name": d["title"], "url": self.full("/store/%s/" % d["id"]), "description": d["about"],
                             "applicationCategory": "UtilitiesApplication", "operatingSystem": "macOS 15 or later, with LX1", "offers": free,
                             "softwareVersion": d["version"], "dateModified": d["updated"], "image": self.full(d["icon"]),
                             "author": {"@type": "Person", "name": d["author"], "url": "https://github.com/" + d["author"]}}])
        self.home(words["home"])
        self.page("", "lost", self.fill("404.html", LAUNCHER=lost), "Page not found · LX1", "This address has no page.")
        if len(self.sheet.rules) != known:
            raise Stop("site/build.py: a drawn part got a new style after scenes.css was written: %s" % list(self.sheet.rules)[known:][:3])
        self.lists()
        if self.release:
            self.ready()

    def ready(self):
        """Nothing goes out with a picture missing or with the old name on it. Older releases keep their words."""
        if self.kept_back:
            raise Stop("these wait for a new drawing. Draw them again, or take them out of the page:\n  " + "\n  ".join(sorted(self.kept_back)))
        left = []
        for path, body in sorted(self.written.items()):
            if path.endswith((".html", ".md", ".txt", ".json")) or path == "assets/home.js":
                text = body.decode("utf-8")
                if path.startswith("docs/changelog"):
                    text = re.split(r'<section class="release-note">|\n## ', text)
                    text = "".join(text[:2])
                if OLD_NAME.search(text):
                    left.append(path)
        if left:
            raise Stop("the old name is still on these:\n  " + "\n  ".join(left))

    # ---- Drawn by hand
    def lost(self):
        return launcher(self.parts, "404", [("Command", "Home", "Search and keys", "/"), ("Notes", "Docs", "Every guide", "/docs/"),
                                            ("Extensions", "Extensions", "Add a command", "/store/")], (("Move", "↑↓", False), ("Open", "↵", True)))

    def release_art(self):
        """The picture of the newest release: the strap of the logo comes apart into the colours of the themes."""
        def note(long, short):
            return '<span class="long">%s</span><span class="short">%s</span>' % (long, short)
        panel = launcher(self.parts, "", [("Notes", "Notes", note("Templates, videos and faster typing in long notes", "Faster typing"), ""),
                                          ("Store", "Store", note("Preview extensions before you install", "Preview extensions"), ""),
                                          ("General", "Notifications", note("Pick a strip, a macOS alert or silence", "Choose alerts"), "")],
                         (("Try it", "↵", True), ("Back", ("esc",), False)), "What’s New")
        ribbons = "".join(re.sub(r"<svg[^>]*?(viewBox=\"[^\"]+\")[^>]*>", r'<svg class="%s" \1 aria-hidden="true">' % kind, read("site/art/changes/1-6-0-%s.svg" % kind), count=1)
                          for kind in ("wide", "narrow"))
        return ('<div class="release news"><div role="img" aria-label="The strap of the LX1 logo comes apart into ten ribbons of colour behind '
                'What’s New in 1.6.0">%s%s</div></div>' % (ribbons.strip(), panel))

    def release_picture(self, drawn):
        """A picture below one change, drawn for both appearances, until there is one of the app itself."""
        kind, alt, caption = drawn["drawn"], esc(drawn.get("alt", "")), esc(drawn.get("caption", ""))
        if kind == "both":
            before = '<img src="%s" alt="The search bar of 1.5.1 with the name and the keys of Google and Ask" loading="lazy">' % self.drawing("changes/google-ask-151.webp")
            return ('<div class="both"><figure><figcaption>1.5.1</figcaption><span class="seat">%s</span></figure><figure><figcaption>1.6.0</figcaption>'
                    '<div class="lx" role="img" aria-label="The search bar of 1.6.0 with the icons and the keys of Google and Ask">%s</div></figure></div>') % (before, self.parts.bar("tide pool field guide"))
        if kind == "face":
            return '<figure class="pic"><span class="seat face"><img src="%s" alt="The icon of LX1, a cat with an eyepatch">%s</span><figcaption>%s</figcaption></figure>' % (
                self.drawing("app.webp"), self.parts.svg("wordmark.svg", 64, box="0 0 168 80"), caption)
        names = [n for n in ("%s-%s.webp" % (kind, look) for look in ("dark", "light")) if os.path.isfile(os.path.join(ROOT, "site/art/changes", n))]
        if not names:
            picture = '<img src="%s" alt="%s" loading="lazy">' % (self.drawing("changes/%s.webp" % kind), alt)
        else:
            picture = '<picture><source media="(prefers-color-scheme: dark)" srcset="%s"><img src="%s" alt="%s" loading="lazy"></picture>' % (
                self.drawing("changes/%s-dark.webp" % kind), self.drawing("changes/%s-light.webp" % kind), alt)
        ground = drawn.get("ground")
        return '<figure class="pic"><span class="seat%s">%s</span><figcaption>%s</figcaption></figure>' % (" card1 " + ground if ground else "", picture, caption)

    def home(self, words):
        """Home is site/home/index.html with the drawings, the launcher and the icons of the extensions put in where a
        [[name …]] stands. Everything it shows is a file of the site, so a new picture needs no change here."""
        sheet = self.asset("home.css", read("site/home/home.css"))
        script = self.asset("home.js", read("site/home/home.js"))
        for name in CUES:
            self.write("assets/sounds/%s.wav" % name, read("app/sounds/%s.wav" % name, raw=True))
        music = read("site/home/media/music.png", raw=True)
        site = {"@type": "WebSite", "@id": self.full("/#site"), "url": self.full("/"), "name": "LX1"}
        app = {"@type": "SoftwareApplication", "name": "LX1", "url": self.full("/"), "description": words["about"],
               "applicationCategory": "UtilitiesApplication", "operatingSystem": "macOS 15 or later, Apple silicon",
               "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "license": REPO + "/blob/main/LICENSE",
               "downloadUrl": REPO + "/releases/latest", "sameAs": REPO,
               "image": self.full(self.touch), "screenshot": self.full(self.launcher("dark")[0])}
        label, target = "Latest release", "latest"
        if self.release:
            version, big = self.release[0], "%.1f MB" % (self.release[1] / 1e6)
            app.update(softwareVersion=version, fileSize=big)
            if re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
                label, target = "Version " + version, "tag/v" + version
        put = {
            "release": lambda what: REPO + "/releases/latest" if what == "latest" else
            '<a data-release="%s" href="%s/releases/%s">%s</a>' % (RELEASE_API, REPO, target, label),
            "drawing": lambda name: read("site/art/" + name).strip().replace("<svg ", '<svg aria-hidden="true" ', 1),
            "icon": lambda name, size, grid="64": self.parts.icon(name, int(size), grid=int(grid)),
            "situation": lambda name: re.sub(r' id="(back|moving|front)-\d+"', r' class="\1"', self.parts.svg("situations/%s.svg" % name, 64)),
            "keys": lambda keys: self.parts.caps((keys,) if keys.isalpha() else keys),
            "launcher": self.look,
            "extensions": lambda *ids: "".join('<figure><img src="%s" alt="" width="90" height="90" loading="lazy"><figcaption>%s</figcaption></figure>' % (
                self.store.at[i]["icon"], esc(self.store.at[i]["title"])) for i in ids if i not in self.store.withdrawn),
        }

        def value(m):
            kind, *rest = m[1].split()
            if kind not in put:
                raise Stop("site/home/index.html: nothing is known about [[%s]]" % m[1])
            return put[kind](*rest)
        main = re.sub(r"\[\[([^\]]+)\]\]", value, read("site/home/index.html"))
        # A drawn part has its size in a style, for the sheet of the guides. Here it is a width and a height.
        main = re.sub(r' style="width:([\d.]+)u;height:([\d.]+)u"', r' width="\1" height="\2"', main)
        main = main.replace("/home/media/music.png", self.asset("home/music.png", music))
        self.page("/", "home", main, words["title"], words["about"], day=self.day("site/home/index.html"),
                  extra='<link rel="stylesheet" href="%s">\n<script src="%s" defer></script>' % (sheet, script), bar=read("site/home/bar.html").strip(),
                  data=[site, app])

    def launcher(self, look):
        """(address, width, height) of a real picture of the launcher, which has two pixels for a point."""
        name = "launcher-%s.webp" % look
        body = read("site/home/media/" + name, raw=True)
        wide, high = size(body, name)
        return self.asset("home/" + name, body), wide // 2, high // 2

    def look(self, look):
        ground = {"dark": "on a dark background", "light": "on a light background", "glass": "on Glass, with the desktop showing through"}[look]
        return '<img src="%s" width="%d" height="%d" alt="LX1 %s. “har” is typed, and Harbour is the first match."%s>' % (
            self.launcher(look) + (ground, ' fetchpriority="high"' if look == "dark" else ' hidden loading="lazy"'))

    def lists(self):
        index = [[p.at, p.name, p.asks, p.group, [[name, text] for _, name, text in p.toc], p.words, p.about] for p in self.docs.pages]
        index.append([components.AT, "Components", components.ABOUT, "Extensions", self.component_heads])
        index += [["/store/", "Extension store", "Every extension, and what it touches.", "Store", []]]
        index += [["/store/%s/" % d["id"], d["title"], d["about"], "Store", [], " ".join(d["words"])] for d in self.store.items]
        self.write("search.json", json.dumps(index, ensure_ascii=False, separators=(",", ":")))
        rows = "".join("<url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % (escape(at), day) for at, day in self.sitemap)
        self.write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % rows)
        if self.base == "/":  # nobody reads a robots.txt that is not at the root of its host
            self.write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s\n" % self.full("/sitemap.xml"))
        out, group = ["# LX1", "", "> %s" % object_of("site/pages.json")["home"]["about"]], None
        for p in self.docs.pages:
            if p.group != group:
                group = p.group
                out += ["", "## %s" % group, ""]
            out.append("- [%s](%s): %s" % (p.name, self.full(self.docs.md(p)), p.asks))
        out += ["", "## Components", "", "- [Components](%s): %s" % (self.full(components.AT), components.ABOUT)]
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
    if site.kept_back:
        print("kept back %d pictures and films that wait for a new drawing. A release stops on them. site/redraw.txt says which" % len(site.kept_back))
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
