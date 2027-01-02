"""Looks at the finished folder the way a visitor, a search engine and a browser without scripts do.
It knows nothing about how the pages were made, so a mistake in build.py cannot hide here."""
import json
import os
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

FIRST_VIEW = 600 * 1024
SOCIAL = ["og:title", "og:description", "og:url", "og:type", "og:image", "og:image:alt", "twitter:card"]


class Look(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.links, self.loads, self.eager, self.ids, self.meta, self.wrong = [], [], [], [], {}, []
        self.title, self.canonical, self.h1, self.lang, self.alternate, self.data = "", "", 0, "", "", []
        self.inside, self.before = None, ""
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.inside = "title" if tag == "title" and not self.title else "data" if tag == "script" and "src" not in a else None
        if a.get("id"):
            self.ids.append(a["id"])
        for name in a:
            if name.startswith("on") or name == "style":
                self.wrong.append("<%s> has %s=, which the page's own rules block" % (tag, name))
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta":
            self.meta[a.get("property") or a.get("name")] = a.get("content")
        elif tag == "a" and "href" in a:
            self.links.append(a["href"])
        elif tag == "link":
            if a["rel"] == "canonical":
                self.canonical = a["href"]
            elif a["rel"] == "alternate":
                self.alternate = a["href"]
            else:
                self.loads.append(a["href"])
                if a["rel"] in ("stylesheet", "preload"):
                    self.eager.append(a["href"])
        elif tag == "script":
            if "src" in a:
                self.loads.append(a["src"])
                self.eager.append(a["src"])
            elif a.get("type") != "application/ld+json":
                self.wrong.append("a script stands in the page")
        elif tag == "style":
            self.wrong.append("a <style> stands in the page")
        elif tag in ("img", "video", "audio", "source", "track"):
            for name in ("src", "poster"):
                if a.get(name):
                    self.loads.append(a[name])
                    lazy = a.get("loading") == "lazy" or name == "src" and tag != "img"
                    if not lazy:
                        self.eager.append(a[name])
            for part in (a.get("srcset") or "").split(","):
                if part.strip():
                    self.loads.append(part.split()[0])
            if tag == "img" and "alt" not in a:
                self.wrong.append("a picture without alt: %s" % a.get("src"))
            still = "poster" in a and "width" in a or self.before == "img"
            if tag == "video" and (a.get("preload") != "none" or not still):
                self.wrong.append("a film needs preload=\"none\", and a poster, width and height or a picture right before it: %s" % a.get("src"))
        elif tag in ("iframe", "object", "embed", "form") and (tag != "form" or "action" in a):
            self.wrong.append("<%s> does not belong here" % tag)
        self.before = tag

    def handle_data(self, text):
        if self.inside == "title":
            self.title += text
        elif self.inside == "data":
            self.data.append(text)

    def handle_endtag(self, tag):
        self.inside = None


def check(out, address):
    """(everything that is wrong, (bytes of the heaviest first view, its address))"""
    host, base = "{0.scheme}://{0.netloc}".format(urlsplit(address)), urlsplit(address).path.rstrip("/") + "/"
    wrong, pages = [], {}
    for where, _, names in os.walk(out):
        for name in names:
            if name.endswith(".html"):
                path = os.path.relpath(os.path.join(where, name), out)
                with open(os.path.join(out, path), encoding="utf-8") as f:
                    pages["/404.html" if path == "404.html" else "/" + path[:-len("index.html")]] = Look(f.read())

    def file_of(url, at):
        """The file that the server sends for an address, or None when it is somewhere else or not there."""
        parts = urlsplit(url)
        path = unquote(parts.path)
        if not path.startswith(base):
            wrong.append("%s: %s leaves the site" % (at, url))
            return None
        path = path[len(base):]
        full = os.path.join(out, path, "index.html") if path.endswith("/") or not path else os.path.join(out, path)
        if not os.path.isfile(full):
            wrong.append("%s: %s leads nowhere" % (at, url))
            return None
        return full

    graph, heavy, seen = {}, (0, ""), {}
    for at, page in sorted(pages.items()):
        wrong += ["%s: %s" % (at, w) for w in page.wrong]
        if page.h1 != 1:
            wrong.append("%s: %d headings of the first size" % (at, page.h1))
        if page.lang != "en":
            wrong.append("%s: the language is missing" % at)
        for name in sorted({i for i in page.ids if page.ids.count(i) > 1}):
            wrong.append("%s: the id “%s” is there twice" % (at, name))
        if at != "/404.html":
            for what, value in (("title", page.title), ("description", page.meta.get("description"))):
                if not value:
                    wrong.append("%s: no %s" % (at, what))
                elif seen.setdefault((what, value), at) != at:
                    wrong.append("%s: the same %s as %s" % (at, what, seen[what, value]))
            if page.canonical != address + at:
                wrong.append("%s: the canonical address is %s" % (at, page.canonical))
            wrong += ["%s: no %s" % (at, name) for name in SOCIAL if not page.meta.get(name)]
            page.loads.append((page.meta.get("og:image") or "").replace(host, "", 1))
        kinds = []
        for text in page.data:
            try:
                kinds += [node["@type"] for node in json.loads(text)["@graph"]]
            except (ValueError, KeyError, TypeError):
                wrong.append("%s: the data for search engines cannot be read" % at)
        if at != "/404.html" and not set(kinds) - {"BreadcrumbList"}:
            wrong.append("%s: nothing tells a search engine what this page is" % at)
        graph[at] = set()
        for url in page.links:
            if re.match(r"https?://", url) and not url.startswith(address + "/"):
                continue
            if url.startswith("#"):
                if url[1:] and unquote(url[1:]) not in page.ids:
                    wrong.append("%s: %s is not on this page" % (at, url))
                continue
            full = file_of(url, at)
            if full and full.endswith("index.html"):
                to = "/" + os.path.relpath(full, out)[:-len("index.html")]
                graph[at].add(to)
                part = unquote(urlsplit(url).fragment)
                if part and part not in pages[to].ids:
                    wrong.append("%s: %s has no such heading" % (at, url))
        if page.alternate:
            file_of(page.alternate.replace(host, "", 1), at)
        total = os.path.getsize(os.path.join(out, "404.html" if at == "/404.html" else at[1:] + "index.html"))
        parts = set()
        for url in page.loads:
            if re.match(r"[a-z]+:|//", url):
                wrong.append("%s: %s is loaded from another site" % (at, url))
                continue
            full = file_of(url, at)
            if full and url in page.eager:
                parts.add(full)
        for sheet in [p for p in parts if p.endswith(".css")]:
            with open(sheet, encoding="utf-8") as f:
                for name in re.findall(r"url\([\"']?([^)\"'?#]+)", f.read()):
                    near = os.path.normpath(os.path.join(os.path.dirname(sheet), name))
                    if re.match(r"[a-z]+:|/", name) or not os.path.isfile(near):
                        wrong.append("%s: url(%s) leads nowhere" % (os.path.basename(sheet), name))
                    else:
                        parts.add(near)
        # A script names a picture it loads by its path from the script, such as 'media/a.webp', so that it is counted here.
        for script in [p for p in parts if p.endswith(".js")]:
            with open(script, encoding="utf-8") as f:
                for name in re.findall(r"[\"']([\w./-]+\.(?:webp|png|jpg|svg))[\"']", f.read()):
                    near = os.path.normpath(os.path.join(os.path.dirname(script), name))
                    if not os.path.isfile(near):
                        wrong.append("%s: %s leads nowhere" % (os.path.basename(script), name))
                    else:
                        parts.add(near)
        total += sum(map(os.path.getsize, parts))
        heavy = max(heavy, (total, at))
        if total > FIRST_VIEW:
            wrong.append("%s: a phone loads %d KB before the first scroll" % (at, total // 1024))

    far, step = {"/": 0}, ["/"]
    while step:
        at = step.pop(0)
        for to in graph.get(at, ()):
            if to not in far:
                far[to] = far[at] + 1
                step.append(to)
    for at in sorted(set(pages) - {"/404.html"}):
        if far.get(at, 9) > 3:
            wrong.append("%s: %s" % (at, "%d clicks away from home" % far[at] if at in far else "no link leads here from home"))
    for to in ("/docs/", "/store/", "/docs/install/", "/docs/monitor/"):
        if to in pages and to not in graph.get("/", ()):
            wrong.append("/: home has no link to %s" % to)

    listed = [e.text for e in ET.parse(os.path.join(out, "sitemap.xml")).iter() if e.tag.endswith("}loc")]
    if sorted(listed) != sorted(address + at for at in pages if at != "/404.html"):
        wrong.append("sitemap.xml: these are not the pages that are there")
    with open(os.path.join(out, "llms.txt"), encoding="utf-8") as f:
        for url in re.findall(r"\]\(([^)]+)\)", f.read()):
            file_of(url.replace(host, "", 1), "llms.txt")
    return wrong, heavy
