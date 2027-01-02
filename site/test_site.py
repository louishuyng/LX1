"""python3 -m unittest discover site"""
import contextlib
import html
import io
import json
import os
import plistlib
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata
import unittest
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
from check import check  # noqa: E402
from markdown import Reader, Stop, headings  # noqa: E402
from screen import draw  # noqa: E402

REAL = build.ROOT
OLD_ADDRESS = "https://mu" + "oi.app/"  # in two parts, because nothing may hold it, this file too
HERE = os.path.dirname(os.path.abspath(__file__))


def webp(wide, high):
    """An invented picture: the start of a WebP, which says how large it is."""
    return b"RIFF\0\0\0\0WEBPVP8X\n\0\0\0\0\0\0\0" + (wide - 1).to_bytes(3, "little") + (high - 1).to_bytes(3, "little")


def fold(text):
    """As the script of the site does: no accents, no capitals."""
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)).replace("đ", "d").replace("Đ", "d").lower()


def ours(text):
    return Reader("a.md", lambda url, n, words: '<a href="%s">%s</a>' % (url, words)).read(list(enumerate(text.split("\n"), 1)))


class OurMarkdown(unittest.TestCase):
    def test_formatted_json_keeps_inline_arrays(self):
        page = ours('```json\n{\n  "show": "list",\n  "items": [{ "title": "Muỗi" }]\n}\n```')
        self.assertIn('[{ &quot;title&quot;: &quot;Muỗi&quot; }]', re.sub(r"<[^>]+>", "", page))
        self.assertIn('data-line="{&quot;show&quot;:&quot;list&quot;,&quot;items&quot;:[{&quot;title&quot;:&quot;Muỗi&quot;}]}"', page)

    def test_json_is_indented_but_screens_copy_as_one_line(self):
        page = ours('```json\n{"show":"list","items":[{"title":"Muỗi <x>"}]}\n```')
        self.assertIn('\n  &quot;items&quot;', re.sub(r"<[^>]+>", "", page))
        self.assertIn('\n      &quot;title&quot;', re.sub(r"<[^>]+>", "", page))
        self.assertIn('data-line="{&quot;show&quot;:&quot;list&quot;,&quot;items&quot;:[{&quot;title&quot;:&quot;Muỗi &lt;x&gt;&quot;}]}"', page)
        self.assertIn('>Copy line</button>', page)
        self.assertIn('>Copy line</button>', ours('```json\n{"on":"pick","id":"1"}\n```'))
        manifest = ours('```json\n{"lx1":1}\n```')
        self.assertIn('\n  &quot;lx1&quot;', re.sub(r"<[^>]+>", "", manifest))
        self.assertNotIn('data-line=', manifest)

    def test_fences_colour_tokens_without_changing_copy_text(self):
        from html import unescape

        code = 'const tên: Box = run("a < b", 2.5) /* start\nend */'
        page = ours("\x60\x60\x60ts\n" + code + "\n\x60\x60\x60")
        self.assertIn('>TypeScript</span>', page)
        self.assertIn('class="copy">Copy</button>', page)
        self.assertIn('class="syntax-keyword">const</span>', page)
        self.assertIn('class="syntax-type">Box</span>', page)
        self.assertIn('class="syntax-call">run</span>', page)
        self.assertIn('class="syntax-comment">/* start\nend */</span>', page)
        self.assertIn('class="syntax-number">2.5</span>', page)
        self.assertIn('class="syntax-string">&quot;a &lt; b&quot;</span>', page)
        body = re.search(r"<pre><code>(.*?)</code></pre>", page, re.S)[1]
        self.assertEqual(unescape(re.sub(r"<[^>]+>", "", body)), code)

    def test_a_screen_preview_keeps_its_code_copy_accessible(self):
        from screen import draw

        page = draw({"show": "page", "title": "Example", "text": "\x60\x60\x60py\nreturn 42\n\x60\x60\x60"})
        self.assertIn('role="group"', page)
        self.assertNotIn('aria-hidden="true"', page)
        self.assertIn('class="copy">Copy</button>', page)
        self.assertIn('class="syntax-number">42</span>', page)

    def test_what_the_docs_use(self):
        for text, html in (
            ("one\ntwo", "<p>one two</p>"),
            ("a **b** *c* `d*e*`", "<p>a <strong>b</strong> <em>c</em> <code>d*e*</code></p>"),
            ("⇥ or <kbd>⇧⇥</kbd> or `⇥`", "<p><kbd>Tab</kbd> or <kbd>⇧Tab</kbd> or <code>⇥</code></p>"),
            ("press <kbd>⌘↵</kbd> or ⌥M", "<p>press <kbd>⌘↵</kbd> or <kbd>⌥M</kbd></p>"),
            ("a < b & 2 * 3 * 4", "<p>a &lt; b &amp; 2 * 3 * 4</p>"),
            ("[`x`](b.md#c)", '<p><a href="b.md#c"><code>x</code></a></p>'),
            ("- a\n- b\n  c", "<ul><li>a</li><li>b c</li></ul>"),
            ("- a\n\n  b\n- c", "<ul><li><p>a</p>\n<p>b</p></li><li>c</li></ul>"),
            ("3. a", '<ol start="3"><li>a</li></ol>'),
            ("> [!WARNING]\n> hot", '<aside class="careful"><b>Warning</b><p>hot</p></aside>'),
            ("> [!TIP]\n> try", '<aside class="tip"><b>Tip</b><p>try</p></aside>'),
            ("> [!NOTE]\n> why", '<aside class="note"><b>Note</b><p>why</p></aside>'),
        ):
            self.assertEqual(ours(text), html)
        self.assertIn('data-of="B"', ours("| A | B |\n|---|---|\n| 1 | a \\| b |"))
        self.assertIn("a | b", ours("| A | B |\n|---|---|\n| 1 | a \\| b |"))

    def test_docs_sections_keep_the_intro_and_subheadings(self):
        reader = Reader("a.md", None)
        html = reader.read([(1, "Intro"), (2, "## One"), (3, "### Detail"), (4, "## Two")], sections=True)
        self.assertTrue(html.startswith("<p>Intro</p>\n<section>"))
        self.assertEqual(html.count("<section>"), 2)
        self.assertIn("</h3>\n</section>\n<section>\n<h2", html)
        self.assertTrue(html.endswith("</section>"))

    def test_stops_with_file_and_line(self):
        for text, line, words in (
            ("a\n\n<div>b</div>", 3, "raw HTML"),
            ("a <b>b</b>", 1, "raw HTML"),
            ("a\n\n---", 3, "a line of"),
            ("```unknown\nx\n```", 1, "code in"),
            ("```sh\nx", 1, "no end"),
            ("```json\n{\"a\": }\n```", 1, "JSON is wrong"),
            ("| A | B |\n|---|---|\n| 1 |", 3, "table"),
            ("a **b", 1, "no end"),
            ("a `b", 1, "no end"),
            ("a __b__", 1, "not used"),
            ("a [b][c]", 1, "write a link"),
            ("a ![b][c]", 1, "write a picture"),
            ("![b](c.webp 'd')", 1, "write a picture"),
            ("a ![b](c.webp \"d\")", 1, "a line of its own"),
            ("see https://example.org", 1, "write a link"),
            ("- a\nb", 2, "spaces"),
            ("> [!UNKNOWN]\n> a", 1, "known are"),
            ("   a", 1, "starts with a space"),
        ):
            with self.assertRaises(Stop, msg=text) as e:
                ours(text)
            self.assertRegex(str(e.exception), r"^a\.md:%d: .*%s" % (line, re.escape(words)))

    def test_a_picture_on_its_own_line_is_a_figure(self):
        def read(text):
            return Reader("a.md", None, lambda url, n, words: "<img %s, %s, %d>" % (url, words, n)).read(list(enumerate(text.split("\n"), 1)))
        shown = '<figure class="pic"><img b.webp, What it shows, %d><figcaption>Now <em>on</em>, it’s <kbd>↵</kbd>.</figcaption></figure>'
        picture = '![What it shows](b.webp "Now *on*, it\'s ↵.")'
        self.assertEqual(read(picture), shown % 1)
        self.assertEqual(read("a\n" + picture + "\nc"), "<p>a</p>\n%s\n<p>c</p>" % shown % 2)
        steps = "<ol><li><p>a</p>\n%s</li><li>c</li></ol>"
        self.assertEqual(read("1. a\n\n   %s\n2. c" % picture), steps % shown % 3)
        self.assertEqual(read("1. a\n   %s\n\n2. c" % picture), steps % shown % 2)
        self.assertEqual(read("![b](c.webp)"), '<figure class="pic"><img c.webp, b, 1></figure>')
        self.assertEqual(read("a ![b](c.webp) d"), "<p>a <img c.webp, b, 1> d</p>")

    def test_anchors_are_those_of_github(self):
        heads = headings("# A `b` c\n```sh\n# not one\n```\n## What's new?\n## Ask, and\n## Ask, and".split("\n"))
        self.assertEqual([h[3] for h in heads], ["a-b-c", "whats-new", "ask-and", "ask-and-1"])


class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


EVIL = """# Title

<script>alert(1)</script> <img src=x onerror=alert(1)> <iframe src="//evil.example"></iframe>

<div onclick="x()">a</div>

[a](javascript:alert(1)) [b](JaVaScRiPt:alert(1)) [c](data:text/html,x) [d](//evil.example) [e](https://a.example/"onmouseover="x)
[f](https://a.example/<script>) ![p](https://evil.example/pixel.png) ![q](x" onerror="alert(1))

<kbd><script>alert(1)</script></kbd> <sub><img src=x></sub> `</code><script>` [[README]] [[CSS]]

| a | b |
|---|---|
| <script>x</script> | "> <b onclick=x> |

```html"><script>
</code></pre><script>alert(1)</script>
```

> <style>*{display:none}</style>

- <svg onload=alert(1)>

# <script>x</script>

**a `b [c](d
"""
ALLOWED = set("p a em strong code pre kbd span ul ol li blockquote div button br b i s table thead tbody tr th td h2 h3 h4 h5 h6".split())


class Strangers(unittest.TestCase):
    def harmless(self, html):
        for tag, attrs in Tags(html).tags:
            self.assertIn(tag, ALLOWED)
            self.assertFalse([k for k in attrs if k.startswith("on") or k in ("style", "id", "src")], (tag, attrs))
            if tag == "a":
                self.assertRegex(attrs["href"], r"^https?://")
                self.assertEqual(attrs["rel"], "nofollow ugc noopener")

    def test_a_readme_is_only_words_and_links(self):
        html = build.Store.stranger("README.md", EVIL)
        self.harmless(html)
        self.assertIn("&lt;script&gt;alert(1)", html)
        self.assertNotIn("evil.example/pixel.png\"", html)

    def test_nesting_does_not_break_the_build(self):
        with self.assertRaises(Stop):
            build.Store.stranger("README.md", "> " * 5000 + "a")
        with self.assertRaises(Stop):
            build.Store.stranger("README.md", "a" * 20001)
        build.Store.stranger("README.md", "[" * 3000 + "*" * 3000 + "`" * 3001)

    def test_canvas_accepts_geometry_and_colours_but_no_markup(self):
        bad = '"><script>x</script>'
        shapes = [
            {"id": "base", "x": 10, "y": 2, "w": 30, "h": 20, "fill": "#123456"},
            {"kind": "path", "inside": "base", "w": 8, "h": 10, "points": [0, 0, 1, 0, .5, 1], "fill": "good"},
            {"kind": "text", "text": bad, "bold": True, "fill": "url(https://bad.example)"},
            {"kind": "box", "fill": bad, "edge": bad, "w": bad, "h": 1},
        ]
        page = draw({"show": "page", "parts": [{"kind": "row", "gap": bad, "parts": [
            {"kind": "canvas", "box": [60, 24], "shapes": shapes}, {"kind": "text", "text": bad, "tone": bad}]}]})
        self.assertIn('viewBox="0 0 60 24"', page)
        self.assertIn('fill="#123456"', page)
        self.assertIn('points="10,2 18,2 14,12" fill="var(--success)"', page)
        self.assertIn('font-weight="600"', page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script", page)
        self.assertNotIn("bad.example", page)

    def test_a_screen_is_escaped(self):
        bad = '"><script>x</script>'
        for screen in (
            {"show": "list", "title": bad, "items": [{"title": bad, "note": bad, "tag": bad}], "actions": [{"title": bad}]},
            {"show": "page", "title": bad, "text": "# %s\n\n%s [a](javascript:x)" % (bad, bad), "facts": [{"name": bad, "value": bad}]},
            {"show": "form", "title": bad, "fields": [{"label": bad, "options": [bad, 3], "value": bad}], "send": bad},
            {"show": "type", "title": bad, "text": bad},
            {"show": bad, "title": 3, "items": 4, "actions": "x"},
        ):
            tags = {tag for tag, _ in Tags(draw(screen, bad)).tags}
            self.assertFalse(tags & {"script", "a", "img"}, screen)


class WholeSite(unittest.TestCase):
    """Builds a copy of the repository, broken in one place at a time."""

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root, self.out = os.path.join(self.tmp, "repo"), os.path.join(self.tmp, "out")
        os.mkdir(self.root)
        for name in sorted(os.listdir(REAL)):
            if name in ("docs", "extensions", "site", "functions", "plugins"):
                shutil.copytree(os.path.join(REAL, name), os.path.join(self.root, name))
            elif name.endswith(".md"):
                shutil.copy(os.path.join(REAL, name), self.root)
        shutil.copytree(os.path.join(REAL, "app/sounds"), self.path("app/sounds"))
        self.old_look = self.text("site/redraw.txt")
        self.put("site/redraw.txt", "")  # the copy has every picture and film again
        old = build.ROOT, build.HERE, build.history
        self.addCleanup(lambda: [setattr(build, k, v) for k, v in zip(("ROOT", "HERE", "history"), old)])
        build.ROOT, build.HERE, build.history = self.root, os.path.join(self.root, "site"), dict

    def path(self, name):
        return os.path.join(self.root, name)

    def text(self, name):
        with open(self.path(name), encoding="utf-8") as f:
            return f.read()

    def put(self, name, text):
        with open(self.path(name), "w", encoding="utf-8") as f:
            f.write(text)

    def invent(self, name, body):
        os.makedirs(os.path.dirname(self.path(name)), exist_ok=True)
        with open(self.path(name), "wb") as f:
            f.write(body)

    def built(self, name):
        with open(os.path.join(self.out, name), encoding="utf-8") as f:
            return f.read()

    def build(self, address="https://example.org/lx1", release=None):
        shutil.rmtree(self.out, ignore_errors=True)
        with contextlib.redirect_stdout(io.StringIO()):
            site = build.Site(address, self.out, release)
            site.build()
        return site, check(self.out, address)[0]

    def write_what_waits(self):
        """A page that waits gets a text and its picture, so that the tests of every guide see it too."""
        for group in json.loads(self.text("site/pages.json"))["groups"]:
            for page in group["pages"]:
                if page.get("waits") and not os.path.isfile(self.path(page["file"])):
                    self.put(page["file"], "# %s\n\nSoon.\n" % page["heading"])
                    for name in re.findall(r"\]\(([^)\s]+)", page.get("step", ["", ""])[1]):
                        self.invent(os.path.join(os.path.dirname(page["file"]), name), webp(1120, 1040))

    def no_old_name(self):
        """A release refuses the old name. These files have owners who may still have to rename them."""
        for name in ("docs/updates.md", "SECURITY.md"):
            self.put(name, build.OLD_NAME.sub("LX1", self.text(name)))

    def stops(self, words):
        with self.assertRaises(Stop) as e:
            self.build()
        self.assertIn(words, str(e.exception))

    def test_is_right_at_a_root_and_in_a_folder(self):
        for address in ("https://example.org", "https://example.org/lx1"):
            self.assertEqual(self.build(address)[1], [])
            home = self.built("index.html")
            self.assertIn('id="sound"', home)
            for name in ("index.html", "docs/index.html", "docs/changelog/index.html",
                         "components/index.html", "store/index.html", "store/ports/index.html", "404.html"):
                page = self.built(name)
                self.assertEqual(page.count('<nav aria-label="Site">'), 1, name)
                header = page.split('<header class="bar">', 1)[1].split("</header>", 1)[0]
                self.assertIn('class="word"', header)
                self.assertIn('aria-label="LX1, home"', header)
                self.assertEqual(re.findall(r'>([^<>]+)</a>', re.sub(r'</?span>', '', header)),
                                 ["Docs", "Extensions", "Components", "Changelog", "Star on GitHub"])
                self.assertEqual('id="sound"' in header, name == "index.html")
                self.assertEqual('id="x-find"' in header, name != "index.html")
                self.assertEqual('id="x-menu"' in header, name == "docs/index.html")
        self.assertFalse(os.path.exists(os.path.join(self.out, "robots.txt")))
        self.assertIn('href="/lx1/docs/"', self.built("404.html"))

    def test_components_pair_previews_with_copyable_replies(self):
        self.assertEqual(self.build()[1], [])
        page = self.built("components/index.html")
        self.assertIn('href="/lx1/components/" data-word="Components" aria-current="page">Components</a>', page)
        self.assertNotIn('id="x-pages"', page)
        guide = self.built("docs/extensions/index.html")
        self.assertIn('href="/lx1/components/">Components</a>', guide.split('<main')[1].split('</main>')[0])
        index = next(row for row in json.loads(self.built("search.json")) if row[0] == "/components/")
        self.assertIn(["small-storage", "Small Storage"], index[4])
        for ref, anchors in (("list", ["title-runs", "mark", "row-detail"]),
                             ("page", ["code-marks"]), ("events", ["status"]),
                             ("limits", ["chart-markers"])):
            doc = self.built(f"docs/reference/{ref}/index.html")
            for anchor in anchors:
                self.assertIn(f'href="/lx1/components/#{anchor}"', doc)
                self.assertIn(f'id="{anchor}"', page)
        sections = re.findall(r'<section aria-labelledby="([^"]+)">(.*?)</section>', page, re.S)
        self.assertEqual([key for key, _ in sections], [key for key, _ in index[4]])
        for key, section in sections:
            with self.subTest(component=key):
                self.assertIn('class="steps"', section)
                lines = [a["data-line"] for tag, a in Tags(section).tags if "data-line" in a]
                self.assertTrue(lines)
                blocks = re.findall(r'<pre><code>(.*?)</code></pre>', section, re.S)
                shown = [html.unescape(re.sub(r'<[^>]+>', '', block)) for block in blocks]
                self.assertEqual([json.loads(s) for s in lines], [json.loads(s) for s in shown[:len(lines)]])
                self.assertTrue(all("\n" not in s for s in lines))
                sample = json.loads(lines[0])
                if key == "layout":
                    heading = sample["parts"][0]["parts"][2]
                    self.assertEqual(heading["parts"][0], {"kind": "space", "w": "inset"})
                    self.assertIn("flex:0 0 var(--inset)", draw(sample))
                if key == "canvas":
                    self.assertEqual(sample, json.loads(self.text("site/pictures/visits.json")))
                    row = sample["parts"][1]
                    plot = row["parts"][1]
                    width, height = plot["box"]
                    self.assertEqual(plot["w"] * height, row["h"] * width)
                    self.assertLessEqual(plot["w"] * 18 / 13, 480 - 32)
                    shapes = {s["id"]: s for s in plot["shapes"]}
                    for number, path, kind in (("1", "week", "path"), ("2", "last", "box")):
                        self.assertEqual(shapes[path]["fill"], "series" + number)
                        for prefix in ("key", "start"):
                            mark = shapes[prefix + number]
                            self.assertEqual(mark.get("kind", "box"), kind)
                            self.assertEqual(mark["fill"], shapes[path]["fill"])
                            self.assertEqual(mark["w"], mark["h"])
                    self.assertEqual(json.loads(lines[1])["shapes"][0]["fill"], "series1")
                if key == "chart-markers":
                    marks = sample["parts"][0]["shapes"][::2]
                    self.assertEqual([m["fill"] for m in marks], [f"series{i}" for i in range(1, 10)])
                    self.assertEqual(len({tuple(m.get("points", [])) for m in marks}), 9)
                    self.assertEqual(marks[3]["radius"], 6)
                    self.assertEqual(section.count('viewBox="0 0 12 12"'), 9)
                    self.assertTrue("Colour alone is not enough" in self.built("docs/reference/limits/index.html"))
                if key == "title-runs":
                    row = sample["items"][0]
                    self.assertEqual("".join(run["text"] for run in row["titleRuns"]), row["title"])
                if key == "code-marks":
                    mark = sample["codeMarks"][0]
                    self.assertEqual(sample["text"].split("\n\n```")[0], mark["label"] + " " + mark["detail"])
                if key == "small-storage":
                    self.assertIn('<picture><source media="(max-width: 599px)" srcset="/lx1/assets/art/small-storage-s.webp?v=', section)
                    self.assertIn('<img src="/lx1/assets/art/small-storage.webp?v=', section)
                    self.assertIn("only simulates cleanup", section)
                    self.assertEqual(shown[-1], self.text("extensions/_storage/main.rb"))
                else:
                    self.assertIn('class="panel', section)

    def test_docs_index_opens_only_the_current_group(self):
        self.write_what_waits()
        self.assertEqual(self.build()[1], [])
        page = self.built("docs/list/index.html")
        index = page.split('id="x-pages"')[1].split('</nav>')[0]
        self.assertEqual(index.count('<summary>'), 8)
        self.assertEqual(index.count('<details open>'), 1)
        self.assertIn('<summary>Use LX1<span>23</span></summary>', index)
        rows = re.findall(r'<li data-asks="[^"]*"><a href="[^"]+"(?: aria-current="page")?>(<svg .*?</svg>)<span>[^<]+</span></a></li>', index, re.S)
        self.assertEqual(len(rows), index.count("<li "))
        self.assertIn('aria-label="Find a guide"', index)
        self.assertIn('href="/lx1/docs/list/" aria-current="page"><svg ', index)

    def test_changelog_has_its_own_navigation_at_the_original_address(self):
        self.assertEqual(self.build()[1], [])
        link = 'href="/lx1/docs/changelog/"'
        for path in ("index.html", "docs/index.html", "store/index.html"):
            self.assertIn(link + ' data-word="Changelog">Changelog</a>', self.built(path))
        page = self.built("docs/changelog/index.html")
        self.assertIn(link + ' data-word="Changelog" aria-current="page">Changelog</a>', page)
        self.assertNotIn('id="x-pages"', page)
        self.assertNotIn('class="near"', page)
        self.assertNotIn("<video ", page)
        self.assertIn('class="toc"', page)
        contents = page.split('<details class="toc">', 1)[1].split('</details>', 1)[0]
        self.assertIn('aria-label="Reading progress"', contents)
        self.assertIn('<span class="number">01</span><span class="title">', contents)
        releases = re.findall(r'<h2 id="([^"]+)"', page)
        self.assertEqual(len(releases), 7)
        self.assertEqual(re.findall(r'href="#([^"]+)"', contents), releases)
        self.assertNotIn(link, self.built("docs/index.html").split('id="x-pages"')[1].split('</nav>')[0])

    def test_preview_has_no_date(self):
        self.put("CHANGELOG.md", """# Changelog

## 9.9.9

- **Notes:** Vim mode.

## 1.3.0

- **Work in Notes with Vim:** Vim mode.

## 1.2.0

- **Translate:** A translation.
- **Shortcuts:** A fix.
- **App icons:** An improvement.
""")
        self.build()
        page = self.built("docs/changelog/index.html")
        preview = page.split('<h2 id="999"', 1)[1].split("</section>", 1)[0]
        self.assertIn(">Preview<", preview)
        self.assertNotIn("<time", preview)
        self.assertRegex(page, r'<h2 id="130".*?</h2><div class="stamp"><time datetime="2026-12-30">')

    def test_a_change_gets_its_kind_icon_and_picture(self):
        self.put("site/changes.json", json.dumps({"1.6.0": {"title": "For the test", "changes": {
            "Templates": ["New", "Notes", {"drawn": "templates", "ground": "success", "alt": "Four templates", "caption": "Choose one."}],
            "Lag": ["Fixed", "Monitor"]}}}))
        self.put("CHANGELOG.md", "# Changelog\n\n## 1.6.0\n\n- **Lag:** Gone.\n- **Templates:** Four.\n- **A change nobody sorted:** Better.\n")
        self.assertEqual(self.build()[1], [])
        page = self.built("docs/changelog/index.html").split('<section class="release-note">')[1]
        self.assertEqual(re.findall(r'</svg>(New|Improved|Fixed)</h3>', page), ["New", "Improved", "Fixed"])
        self.assertRegex(page, r'<p class="benefit">For the test</p>')
        self.assertRegex(page, r'(?s)<b>Templates</b><p>Four\.</p><figure class="pic">.*prefers-color-scheme: dark.*alt="Four templates".*Choose one\.</figcaption>')

    def test_changelog_archives_the_eighth_version_in_both_formats(self):
        history = self.text("CHANGELOG.md")
        first = history.index("## ")
        self.put("CHANGELOG.md", history[:first] + "## 9.9.9\n\n- A new release.\n\n" + history[first:])
        site, wrong = self.build()
        self.assertEqual(wrong, [])
        page = self.built("docs/changelog/index.html")
        contents = page.split('<details class="toc">', 1)[1].split("</details>", 1)[0]
        self.assertEqual(page.count('class="release-note"'), 7)
        self.assertIn('href="#999"', contents)
        self.assertNotIn('href="#130"', contents)
        self.assertNotIn('<h2 id="130"', page)
        archive = page.split("</section>")[-1]
        for anchor in ("130", "121", "100"):
            self.assertIn(f'id="{anchor}"', archive)
        self.assertEqual(archive.count(build.REPO + "/releases"), 1)
        self.assertIn("See earlier releases on GitHub", archive)
        path = site.docs.md(site.docs.at[build.CHANGELOG]).removeprefix("/")
        markdown = self.built(path)
        self.assertIn("## 9.9.9", markdown)
        self.assertNotIn("## 1.3.0", markdown)
        self.assertIn("[See earlier releases on GitHub](" + build.REPO + "/releases)", markdown)
        self.assertIn("https://example.org/lx1/docs/changelog/", self.built("sitemap.xml"))

    def test_changelog_keeps_both_kinds_of_pictures_on_the_web(self):
        self.put("CHANGELOG.md", """# Changelog

## 1.6.0

- First change.

  <!-- ![Web only](docs/media/steps/storage-review.webp "Web caption") -->

- Second change.

  <img src="docs/media/steps/storage-map.webp" alt="Both places" title="Both caption" width="280">
""")
        site, wrong = self.build()
        self.assertEqual(wrong, [])
        page = self.built("docs/changelog/index.html")
        self.assertRegex(page, r'(?s)First change\..*alt="Web only".*Web caption.*Second change\..*alt="Both places".*Both caption')
        self.assertNotIn("See earlier releases on GitHub", page)
        markdown = self.built(site.docs.md(site.docs.at[build.CHANGELOG]).removeprefix("/"))
        self.assertIn("![Web only](https://example.org/lx1/", markdown)
        self.assertIn("![Both places](https://example.org/lx1/", markdown)

    def test_subheadings_do_not_renumber_the_timeline(self):
        self.assertEqual(self.build()[1], [])
        page = self.built("docs/snippets/index.html")
        self.assertIn('<span class="number">03.1</span><span>Where LX1 does not listen</span>', page)
        self.assertIn('<span class="number">04</span><span>Fill in parts of the text</span>', page)

    def test_a_page_that_waits_is_nowhere(self):
        pages = json.loads(self.text("site/pages.json"))
        pages["groups"][1]["pages"].append(dict(at="/docs/tomorrow/", name="Tomorrow", asks="When?", title="Tomorrow", about="Not yet.",
                                                file="docs/tomorrow.md", heading="Tomorrow", icon="Notes", waits=True))
        self.put("site/pages.json", json.dumps(pages))
        self.assertEqual(self.build()[1], [])
        for name in ("sitemap.xml", "llms.txt", "search.json", "docs/index.html"):
            self.assertNotIn("omorrow", self.built(name))
        self.put("docs/tomorrow.md", "# Tomorrow\n\nToday.\n")
        self.assertEqual(self.build()[1], [])
        for name in ("sitemap.xml", "llms.txt", "search.json", "docs/index.html"):
            self.assertIn("omorrow", self.built(name))

    def test_the_search_finds_what_people_type(self):
        self.assertEqual(self.build()[1], [])
        pages = {}
        for at, name, asks, group, heads, *more in json.loads(self.built("search.json")):
            pages[at] = fold(" ".join([name, asks, group] + [text for _, text in heads] + more))
        for typed, at in (
            ("clipboard", "/docs/clipboard/"), ("clipboard history", "/docs/clipboard/"), ("monitor", "/docs/monitor/"), ("cpu", "/docs/monitor/"),
            ("force quit", "/docs/monitor/"), ("kill", "/docs/monitor/"), ("files", "/docs/files/"), ("notes", "/docs/notes/"), ("markdown", "/docs/notes/"),
            ("improve text", "/docs/improve/"), ("ask", "/docs/ask/"), ("chatgpt", "/docs/ask/"), ("google", "/docs/google/"), ("quick links", "/docs/quick-links/"),
            ("snippets", "/docs/snippets/"), ("telex", "/docs/snippets/"), ("calculator", "/docs/calculator/"), ("emoji", "/docs/emoji/"),
            ("lock screen", "/docs/system-commands/"), ("empty trash", "/docs/system-commands/"), ("theme", "/docs/look-and-sound/"),
            ("settings", "/docs/settings/"), ("shortcut", "/docs/shortcuts/"), ("update", "/docs/updates/"), ("brew", "/docs/install/"),
            ("import", "/docs/import/"), ("function", "/docs/functions/"), ("extension", "/docs/extensions/"), ("uninstall", "/docs/privacy/"),
            ("password", "/docs/privacy/"), ("caps lock", "/docs/privacy/"), ("accessibility", "/docs/clipboard/"), ("permission", "/docs/clipboard/"),
        ):
            found = [page for page, text in pages.items() if all(re.search(r"(?<![a-z0-9])" + w, text) for w in typed.split())]
            self.assertIn(at, found, typed)
        for name in os.listdir(self.path("extensions")):
            if name.startswith(("_", ".")):
                self.assertNotIn("/store/%s/" % name, pages)
                continue
            if os.path.isfile(self.path("extensions/%s/lx1.json" % name)):
                for word in json.loads(self.text("extensions/%s/lx1.json" % name)).get("words", []):
                    self.assertIn(fold(word), pages["/store/%s/" % name])

    def test_the_search_can_tell_a_title_from_a_description(self):
        self.assertEqual(self.build()[1], [])
        pages = {page[0]: page for page in json.loads(self.built("search.json"))}
        for word, at, title in (("cpu", "/docs/monitor/", True), ("cpu", "/raycast/", False), ("brew", "/docs/install/", True)):
            self.assertEqual(word in fold(pages[at][5]), title, at)
        self.assertIn("cpu", fold(pages["/raycast/"][6]))

    def test_words_for_the_search_are_a_list(self):
        pages = json.loads(self.text("site/pages.json"))
        pages["groups"][0]["pages"][0]["words"] = "telex"
        self.put("site/pages.json", json.dumps(pages))
        self.stops('site/pages.json: /docs/: "words" is a list of words')

    def test_notes_keeps_the_opening_demo_and_serves_the_vim_clip(self):
        self.build()
        page = self.built("docs/notes/index.html")
        self.assertIn("/assets/clips/notes.mp4?v=", page)
        self.assertRegex(page, r'href="/lx1/assets/clips/notes-vim\.mp4\?v=\w+"')
        self.assertIn("https://example.org/lx1/assets/clips/notes-vim.mp4?v=", self.built("docs/notes.md"))

    def test_a_clip_loads_nothing_before_it_is_seen(self):
        pages = json.loads(self.text("site/pages.json"))
        privacy = next(p for g in pages["groups"] for p in g["pages"] if p["at"] == "/docs/privacy/")
        privacy.pop("clip", None)
        self.put("site/pages.json", json.dumps(pages))
        self.invent("site/clips/extensions.webp", webp(800, 500))
        for name in ("extensions-s.webp", "extensions-s.mp4"):
            if os.path.exists(self.path("site/clips/" + name)):
                os.remove(self.path("site/clips/" + name))
        self.assertEqual(self.build()[1], [])
        clip = [a for tag, a in Tags(self.built("docs/extensions/index.html")).tags if tag == "video"]
        self.assertEqual(len(clip), 1)
        self.assertEqual({k: clip[0].get(k, "") for k in ("preload", "autoplay", "width", "height")}, {"preload": "none", "autoplay": "", "width": "800", "height": "500"})
        self.assertTrue({"muted", "controls", "playsinline"} <= set(clip[0]))
        self.assertRegex(clip[0]["src"], r"^/lx1/assets/clips/extensions\.mp4\?v=")
        self.assertNotIn("<video", self.built("docs/privacy/index.html"))
        os.remove(self.path("site/clips/extensions.mp4"))
        self.stops("site/clips/extensions.mp4: this file is missing")

    def test_a_phone_gets_its_own_clip(self):
        for name, body in (("extensions.webp", webp(1120, 1040)), ("extensions-s.webp", webp(960, 880)), ("extensions-s.mp4", b"small")):
            self.invent("site/clips/" + name, body)
        self.assertEqual(self.build()[1], [])
        clip = re.search(r'<figure class="clip">.*?</figure>', self.built("docs/extensions/index.html"))[0]
        self.assertRegex(clip, r'<source media="\(max-width: 599px\)" srcset="/lx1/assets/clips/extensions-s\.webp\?v=\w+" width="480" height="440">'
                               r'<img src="/lx1/assets/clips/extensions\.webp\?v=\w+" alt="" width="560" height="520"></picture>')
        self.assertRegex(clip, r'<video poster="/lx1/assets/clear-poster\.svg" muted playsinline controls preload="none" aria-labelledby="x-clip">'
                               r'<source src="/lx1/assets/clips/extensions-s\.mp4\?v=\w+" media="\(max-width: 599px\)">'
                               r'<source src="/lx1/assets/clips/extensions\.mp4\?v=\w+"></video>')
        self.assertEqual(self.built("assets/clear-poster.svg"), self.text("site/art/clear-poster.svg"))
        for name in ("extensions-s.webp", "extensions-s.mp4"):
            os.rename(self.path("site/clips/" + name), self.path("site/clips/away"))
            self.stops("site/clips/%s: this file is missing" % name)
            os.rename(self.path("site/clips/away"), self.path("site/clips/" + name))

    def test_every_guide_has_a_step_and_a_video(self):
        self.write_what_waits()
        self.build()
        for group in json.loads(self.text("site/pages.json"))["groups"]:
            for page in group["pages"]:
                if not page["at"].startswith("/docs/") or page["at"] == build.CHANGELOG:
                    continue
                with self.subTest(page=page["at"]):
                    html = self.built(page["at"].lstrip("/") + "index.html")
                    self.assertIn('<figure class="pic">', html)
                    self.assertEqual(html.count("<video "), 1)

    def test_a_picture_after_a_step(self):
        self.invent("docs/media/steps/a.webp", webp(1120, 1040))
        good = self.text("docs/privacy.md")
        self.put("docs/privacy.md", good + '\n1. Do this.\n\n   ![What it shows](media/steps/a.webp "The caption")\n2. Then that.\n')
        self.assertEqual(self.build()[1], [])
        image = r'<img src="/lx1/assets/docs/media/steps/a\.webp\?v=\w+" alt="What it shows" width="560" height="520" loading="lazy">'
        end = r"<figcaption>The caption</figcaption></figure></li><li>Then that\.</li></ol>"
        self.assertRegex(self.built("docs/privacy/index.html"), r'<ol><li><p>Do this\.</p>\n<figure class="pic">' + image + end)
        self.assertRegex(self.built("docs/privacy.md"), r'!\[What it shows\]\(https://example\.org/lx1/assets/docs/media/steps/a\.webp\?v=\w+ "The caption"\)')
        self.invent("docs/media/steps/a-s.webp", webp(960, 880))
        self.assertEqual(self.build()[1], [])
        small = r'<source media="\(max-width: 599px\)" srcset="/lx1/assets/docs/media/steps/a-s\.webp\?v=\w+" width="480" height="440">'
        self.assertRegex(self.built("docs/privacy/index.html"), r'<figure class="pic"><picture>' + small + image + "</picture>" + end)
        self.put("docs/privacy.md", good + '\n![](media/steps/a.webp "The caption")\n')
        self.stops("docs/privacy.md:%d: media/steps/a.webp: say in the [ ] what the picture shows" % (len(good.split("\n")) + 1))

    def test_no_section_stands_on_two_pages(self):
        self.build()
        words = "Each argument is one JSON object on one line."
        self.assertIn(words, self.built("docs/functions/answers/index.html"))
        self.assertNotIn(words, self.built("docs/functions/index.html"))
        self.assertIn('href="/lx1/docs/functions/answers/"', self.built("docs/functions/index.html"))
        self.assertIn(words, self.built("docs/functions.md"))
        self.assertNotIn("](#", self.built("docs/functions.md"))

    def test_the_markdown_has_full_addresses(self):
        with open(os.path.join(REAL, "site/art/icon.png"), "rb") as f:
            self.invent("docs/media/a.png", f.read())
        self.put("docs/privacy.md", self.text("docs/privacy.md") + "\n`[a](b.md)` [`code`](functions.md#answers) ![An icon](media/a.png)\n")
        self.assertEqual(self.build()[1], [])
        text = self.built("docs/privacy.md")
        self.assertIn("`[a](b.md)` [`code`](https://example.org/lx1/docs/functions/answers/) ![An icon](https://example.org/lx1/assets/docs/media/a.png?v=", text)
        self.assertIn('alt="An icon" width="90" height="90" loading="lazy"', self.built("docs/privacy/index.html"))

    def test_a_mistake_in_the_docs_stops_with_its_place(self):
        good = self.text("docs/privacy.md")
        at = len(good.split("\n")) + 1
        for text, words in (
            ("[a](nothing.md)", "docs/privacy.md:%d: nothing.md: there is no such file" % at),
            ("[a](functions.md#nothing)", "docs/privacy.md:%d: functions.md#nothing: this file has no such heading" % at),
            ("[a](#nothing)", "this file has no such heading"),
            ("[a](../../secret.md)", "there is no such file"),
            ("![a](media/nothing.png)", "docs/privacy.md:%d: media/nothing.png: there is no such file" % at),
            ("![](media/nothing.png)", "say in the [ ]"),
            ("[a](mailto:a@b.c)", "a link starts with https://"),
        ):
            self.put("docs/privacy.md", good + "\n" + text + "\n")
            self.stops(words)
        self.put("docs/privacy.md", good.replace("# Privacy", "# Private"))
        self.stops("docs/privacy.md has no heading “Privacy”")

    def test_a_link_goes_to_the_page_that_shows_the_heading(self):
        self.put("docs/privacy.md", self.text("docs/privacy.md") + "\n[a](functions.md#answers) [b](functions.md#what-it-may-do) [c](architecture.md) [d](functions.md)\n")
        self.assertEqual(self.build()[1], [])
        html = self.built("docs/privacy/index.html")
        for to in ("/lx1/docs/functions/answers/", "/lx1/docs/functions/#what-it-may-do", build.REPO + "/blob/main/docs/architecture.md", "/lx1/docs/functions/"):
            self.assertIn('href="%s"' % to, html)

    def test_store_samples_show_parts_instead_of_the_plain_fallback(self):
        self.assertEqual(self.build()[1], [])
        qr = self.built("store/qr-code/index.html")
        for i in (2, 3):
            shot = json.loads(self.text("extensions/qr-code/shots/%d.json" % i))
            code = shot["parts"][0]["parts"][1]
            side = code["box"][0]
            start = qr.index('viewBox="0 0 %d %d"' % (side, side))
            picture = qr[start:qr.index("</svg>", start)]
            self.assertEqual(picture.count("<rect "), len(code["shapes"]))
            self.assertIn('fill="#ffffff"', picture)
            self.assertIn('fill="#000000"', picture)
            card = qr[start:qr.index("</li>", start)]
            self.assertLess(card.index("<b>Information</b>"), card.index("<dl>"))
            self.assertEqual(card.count("<dl>"), 1)
            self.assertNotIn(" style=", card)
        rush = self.built("store/blood-rush/index.html")
        self.assertIn("<b>85 wpm</b>", rush)
        self.assertEqual(rush.count("part-bar"), 2)

    def test_store_uses_only_its_own_example_before_the_screens(self):
        pages = json.loads(self.text("site/pages.json"))
        for group in pages["groups"]:
            for page in group["pages"]:
                if page["at"] == "/docs/examples/ports/":
                    page.pop("clip", None)
        self.put("site/pages.json", json.dumps(pages))
        self.assertEqual(self.build()[1], [])
        store = self.built("store/blood-rush/index.html")
        guide = self.built("docs/examples/blood-rush/index.html")
        start = guide.index('<figure class="clip">')
        clip = guide[start:guide.index("</figure>", start) + len("</figure>")]
        self.assertIn("<video", clip)
        self.assertLess(store.index(clip), store.index('class="reel"'))
        ports = self.built("store/ports/index.html")
        self.assertNotIn("<video", ports)
        self.assertIn('class="reel"', ports)

    def test_every_extension_in_the_store_has_a_film(self):
        self.write_what_waits()
        self.assertEqual(self.build()[1], [])
        films = json.loads(self.text("site/pages.json"))["store"]["films"]
        names = [n for n in os.listdir(self.path("extensions")) if os.path.isfile(self.path("extensions/%s/lx1.json" % n)) and n[0] not in "_."]
        self.assertGreaterEqual(len(names), 10)
        self.assertEqual(films.keys() - set(names), set())
        for name in names:
            with self.subTest(extension=name):
                page = self.built("store/%s/index.html" % name)
                self.assertEqual(page.count("<video "), 1)
                # The film comes first. The screens stay below it for when it cannot play.
                self.assertLess(page.index("<video "), page.index('class="reel"'))
                # A guide that shows the extension keeps its film for both.
                guide = os.path.isfile(os.path.join(self.out, "docs/examples/%s/index.html" % name))
                self.assertNotEqual(guide, name in films)
                if name in films:
                    for end in ("-s.mp4", ".mp4", "-s.webp", ".webp"):
                        self.assertIn("/assets/clips/%s%s?v=" % (name, end), page)
                    self.assertIn(films[name], page)

    def test_no_extension_names_an_lx1_from_before_the_first(self):
        name = "extensions/ports/lx1.json"
        ports = json.loads(self.text(name))
        for said, shown in (("1.0", build.HERE_ON), ("1.5.1", build.HERE_ON), ("1.6", build.HERE_ON), ("1.6.0", "1.6.0"), ("1.10", "1.10"), ("2.0.1", "2.0.1")):
            self.put(name, json.dumps(dict(ports, **{"from": said})))
            self.assertEqual(self.build()[1], [])
            self.assertIn("<dt>Oldest LX1</dt><dd>%s</dd>" % shown, self.built("store/ports/index.html"), said)
        for wrong in ("soon", "1", "1.6.0-beta", "1..6"):
            self.put(name, json.dumps(dict(ports, **{"from": wrong})))
            self.stops("“from”")

    def test_a_bar_is_hidden_only_where_the_script_draws_one(self):
        drawn = ", ".join(re.findall(r"\$\$\('([^']+)'\)\.map\(box => rail\(", self.text("site/site.js")))
        hides = re.findall(r"([^{}]+)\{[^{}]*scrollbar-width: none", self.text("site/site.css") + self.text("site/home/home.css"))
        self.assertEqual([h.strip() for h in hides], [".js :is(%s)" % drawn])

    def test_what_an_extension_does_stands_only_where_it_is_written(self):
        name = "extensions/ports/lx1.json"
        lines = ["Finds a program by its port.", "Stops <b>one</b> of them.", "Opens it in your browser."]
        self.put(name, json.dumps(dict(json.loads(self.text(name)), features=lines)))
        name = "extensions/homebrew/lx1.json"
        homebrew = json.loads(self.text(name))
        homebrew.pop("features", None)
        self.put(name, json.dumps(homebrew))
        self.assertEqual(self.build()[1], [])
        self.assertIn("<h2>What it does</h2><ul><li>%s</li><li>Stops &lt;b&gt;one&lt;/b&gt; of them.</li>" % lines[0], self.built("store/ports/index.html"))
        self.assertNotIn("What it does</h2>", self.built("store/homebrew/index.html"))

    def test_an_extension_that_is_not_right_stops(self):
        name, good = "extensions/ports/lx1.json", json.loads(self.text("extensions/ports/lx1.json"))
        for change, words in (({"id": "homebrew"}, "“id”"), ({"author": 'a"b'}, "“author”"), ({"category": "games"}, "“category”"),
                              ({"uses": ["camera"]}, "“uses”"), ({"title": 3}, "“title”"), ({"about": "a" * 200}, "“about”"),
                              ({"features": ["Only one line."]}, "“features”"), ({"features": ["Fine to read."] * 2 + ["a" * 81]}, "“features”")):
            self.put(name, json.dumps(dict(good, **change)))
            self.stops(words)
        self.put(name, json.dumps(good))
        os.remove(self.path("extensions/ports/README.md"))
        os.symlink("/etc/hosts", self.path("extensions/ports/README.md"))
        self.stops("this is a link")

    def test_a_readme_cannot_reach_the_frame(self):
        self.put("extensions/ports/README.md", EVIL)
        self.put("extensions/ports/lx1.json", json.dumps(dict(json.loads(self.text("extensions/ports/lx1.json")), about='</title><script>x</script>" onload="x')))
        self.assertEqual(self.build()[1], [])
        for name in ("store/ports/index.html", "store/index.html"):
            scripts = [a for tag, a in Tags(self.built(name)).tags if tag == "script"]
            self.assertEqual([a.get("src", a.get("type")).split("?")[0] for a in scripts], ["application/ld+json", "/lx1/assets/site.js"])
        self.assertIn("[[README]] [[CSS]]", self.built("store/ports/index.html"))

    def test_a_withdrawn_extension_is_gone(self):
        self.put("extensions/stopped.json", '{"ports": "a test"}')
        self.assertEqual(self.build()[1], [])
        for name in ("sitemap.xml", "store/index.html"):
            self.assertNotIn("/store/ports/", self.built(name))
        home = self.built("index.html")
        self.assertNotIn("<figcaption>Ports</figcaption>", home)
        self.assertIn("<figcaption>Homebrew</figcaption>", home)

    def test_only_a_released_version_is_named(self):
        with open(self.path("app/Info.plist"), "wb") as f:
            plistlib.dump({"CFBundleShortVersionString": "9.8.7"}, f)
        self.put("CHANGELOG.md", "# Changelog\n\nNews.\n\n## 9.8.7\n\n- a\n")
        file = {"name": "LX1-9.8.7.dmg", "size": 5139867, "state": "uploaded"}
        good = {"tag_name": "v9.8.7", "draft": False, "prerelease": False, "assets": [file],
                "published_at": "2026-12-30T00:01:00Z"}
        said = os.path.join(self.tmp, "release.json")

        def now(**change):
            with open(said, "w", encoding="utf-8") as f:
                json.dump(dict(good, **change), f)
            return build.released(said)
        release = now()
        self.no_old_name()
        self.assertEqual(release, ("9.8.7", 5139867, "2026-12-30"))
        with self.assertRaisesRegex(Stop, "published_at"):
            now(published_at=None)
        self.assertEqual(self.build(release=release)[1], [])
        self.assertIn('<time datetime="2026-12-30">30 Dec 2026</time>', self.built("docs/changelog/index.html"))
        for change, words in (({"tag_name": "v9.8.6"}, "the newest release is v9.8.6"), ({"draft": True}, "Release the app first"),
                              ({"prerelease": True}, "Release the app first"), ({"assets": []}, "has no LX1-9.8.7.dmg"),
                              ({"assets": [dict(file, state="starter")]}, "has no LX1-9.8.7.dmg"),
                              ({"assets": [dict(file, name="LX1-9.8.6.dmg")]}, "has no LX1-9.8.7.dmg"), ({"assets": None}, "does not say")):
            with self.assertRaises(Stop, msg=words) as e:
                now(**change)
            self.assertIn(words, str(e.exception))
        self.put("CHANGELOG.md", "# Changelog\n\nNews.\n\n## Unreleased\n\n- b\n\n## 9.8.7\n\n- a\n")
        with self.assertRaises(Stop) as e:
            now()
        self.assertIn("ahead of the app", str(e.exception))
        self.assertEqual(self.build()[1], [])
        releases = build.REPO + "/releases/"
        self.assertEqual(self.built("index.html").count('<a data-release="%s" href="%slatest">Latest release</a> for' % (build.RELEASE_API, releases)), 1)
        self.assertNotIn("softwareVersion", self.built("index.html"))
        self.assertEqual(self.build(release=release)[1], [])
        self.assertEqual(self.built("index.html").count('<a data-release="%s" href="%stag/v9.8.7">Version 9.8.7</a> for' % (build.RELEASE_API, releases)), 1)
        self.assertIn("connect-src 'self' https://api.github.com/repos/louishuyng/LX1/releases/latest;", self.built("index.html"))
        self.assertIn("connect-src 'self';", self.built("store/index.html"))
        self.assertIn("connect-src 'self';", self.built("docs/index.html"))
        self.assertIn('"softwareVersion": "9.8.7", "fileSize": "5.1 MB"', self.built("index.html"))
        self.assertEqual(self.build(release=("9.8.7-rc1", 5139867, "2026-12-30"))[1], [])
        self.assertEqual(self.built("index.html").count('<a data-release="%s" href="%slatest">Latest release</a> for' % (build.RELEASE_API, releases)), 1)

    def test_a_release_stops_on_the_old_look_and_the_old_name(self):
        release = ("9.8.7", 5139867, "2026-12-30")
        self.no_old_name()
        self.assertEqual(self.build(release=release)[1], [])
        home = self.text("site/home/index.html")
        self.put("site/home/index.html", home + "<p>Mu\u1ed7i</p>")  # as codes, see build.OLD_NAME
        self.assertEqual(self.build()[1], [])
        with self.assertRaisesRegex(Stop, "(?s)the old name is still on these:.*index.html"):
            self.build(release=release)
        self.put("site/home/index.html", home)
        self.put("site/redraw.txt", self.old_look)
        site, wrong = self.build()
        self.assertEqual(wrong, [])
        if site.kept_back:
            with self.assertRaisesRegex(Stop, "(?s)these wait for a new drawing.*" + re.escape(min(site.kept_back))):
                self.build(release=release)

    def test_a_picture_with_the_old_look_stays_out_until_it_is_drawn_again(self):
        self.invent("docs/media/steps/a.webp", webp(1120, 1040))
        with open(self.path("docs/media/steps/a.webp"), "rb") as f:
            self.put("site/redraw.txt", "%s  docs/media/steps/a.webp\n" % build.hashlib.sha256(f.read()).hexdigest())
        self.put("docs/privacy.md", self.text("docs/privacy.md") + '\n![What it shows](media/steps/a.webp "The caption")\n')
        site, wrong = self.build()
        self.assertEqual((wrong, site.kept_back), ([], {"docs/media/steps/a.webp"}))
        for name in ("docs/privacy/index.html", "docs/privacy.md"):
            self.assertNotIn("What it shows", self.built(name))
        self.invent("docs/media/steps/a.webp", webp(1120, 1042))
        site, wrong = self.build()
        self.assertEqual((wrong, site.kept_back), ([], set()))
        self.assertIn('alt="What it shows"', self.built("docs/privacy/index.html"))

    def test_every_guide_has_an_icon_and_most_open_with_a_scene(self):
        pages = json.loads(self.text("site/pages.json"))
        self.write_what_waits()
        self.assertEqual(self.build()[1], [])
        for page in (p for group in pages["groups"] for p in group["pages"] if p["at"] != build.CHANGELOG):
            with self.subTest(page=page["at"]):
                made = self.built(page["at"].lstrip("/") + "index.html")
                self.assertRegex(made, r'<figure class="scene">.*role="img" aria-label="[^"]+')
        pages["groups"][1]["pages"][0].pop("icon")
        self.put("site/pages.json", json.dumps(pages))
        self.stops("icon")

    def test_the_policy_allows_every_style(self):
        self.build()
        for folder, _, files in os.walk(self.out):
            for name in files:
                if name.endswith(".html"):
                    styled = [t for t in Tags(self.built(os.path.relpath(os.path.join(folder, name), self.out))).tags if "style" in t[1] or t[0] == "style"]
                    self.assertEqual(styled, [], name)

    def test_shared_fonts(self):
        self.assertEqual(self.build()[1], [])
        css = self.built("assets/bar.css")
        licence = self.built("assets/fonts-licence.txt")
        for face in ("inter", "space-grotesk"):
            for subset in ("latin", "vietnamese"):
                name = f"{face}-{subset}.woff2"
                self.assertIn(f"url({name}?v=", css)
                self.assertIn(name, licence)
                with open(os.path.join(self.out, "assets", name), "rb") as font:
                    self.assertEqual(font.read(4), b"wOF2")

    def test_the_check_finds_what_a_build_could_get_wrong(self):
        self.build()
        page = os.path.join(self.out, "docs/privacy/index.html")
        good = self.built("docs/privacy/index.html")
        for old, new, words in (
            ('href="/lx1/docs/"', 'href="/docs/"', "leaves the site"),
            ('href="/lx1/docs/"', 'href="/lx1/nothing/"', "leads nowhere"),
            ('href="/lx1/docs/"', 'href="/lx1/docs/#nothing"', "no such heading"),
            ("<h1", "<h1>a</h1><h1", "2 headings"),
            ("</main>", '<script>x</script></main>', "a script stands"),
            ("</main>", '<img src="https://a.example/x.png" alt=""></main>', "another site"),
            ("</main>", '<img src="/lx1/assets/icon.png"></main>', "without alt"),
            ("</main>", '<p onclick="x">a</p></main>', "onclick"),
            ("</main>", '<video preload="none" src="/lx1/assets/clips/ask.mp4"></video></main>', "a film needs"),
            ("</main>", '<p id="x-main">a</p></main>', "twice"),
            ("https://example.org/lx1/docs/privacy/", "https://example.org/lx1/docs/", "canonical"),
            ('lang="en"', "", "language"),
        ):
            self.assertIn(old, good)
            with open(page, "w", encoding="utf-8") as f:
                f.write(good.replace(old, new, 1))
            self.assertTrue([w for w in check(self.out, "https://example.org/lx1")[0] if words in w], words)
        with open(page, "w", encoding="utf-8") as f:
            f.write(good)
        with open(os.path.join(self.out, "assets/inter-latin.woff2"), "ab") as f:
            f.write(b"0" * 600 * 1024)
        self.assertTrue([w for w in check(self.out, "https://example.org/lx1")[0] if "before the first scroll" in w])

    def test_the_first_view_counts_the_launcher_and_what_a_script_loads(self):
        self.assertEqual(self.build()[1], [])
        script = self.text("site/home/home.js")
        self.put("site/home/home.js", script + "new Image().src = 'nothing.webp';")
        self.assertEqual(self.build()[1], ["home.js: nothing.webp leads nowhere"])
        self.put("site/home/home.js", script)
        with open(self.path("site/home/media/launcher-dark.webp"), "ab") as f:
            f.write(b"0" * 600 * 1024)
        self.assertRegex("\n".join(self.build()[1]), r"^/: a phone loads \d+ KB before the first scroll$")

    def test_a_new_picture_of_the_launcher_needs_no_change_of_code(self):
        self.build()
        old = re.findall(r'src="(/lx1/assets/home/launcher-[^"]+)" width="(\d+)" height="(\d+)"', self.built("index.html"))
        self.assertEqual([(a.split("?")[0].split("-")[-1], w, h) for a, w, h in old], [("dark.webp", "772", "620"), ("light.webp", "772", "620"), ("glass.webp", "772", "620")])
        self.invent("site/home/media/launcher-light.webp", webp(1600, 1300))
        self.assertEqual(self.build()[1], [])
        new = re.findall(r'src="(/lx1/assets/home/launcher-[^"]+)" width="(\d+)" height="(\d+)"', self.built("index.html"))
        self.assertEqual((new[0], new[2]), (old[0], old[2]))
        self.assertNotEqual(new[1][0], old[1][0])
        self.assertEqual(new[1][1:], ("800", "650"))

    def test_home_says_what_search_engines_need(self):
        self.no_old_name()
        self.assertEqual(self.build("https://lx1.sh", ("9.8.7", 5139867, "2026-12-30"))[1], [])
        home = self.built("index.html")
        for words in ('<link rel="canonical" href="https://lx1.sh/">', '<meta property="og:image" content="https://lx1.sh/assets/share.jpg?v=', "<title>LX1: "):
            self.assertIn(words, home)
        site, app = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', home, re.S)[1])["@graph"]
        self.assertEqual((site["@type"], site["url"], app["@type"], app["softwareVersion"], app["fileSize"]), ("WebSite", "https://lx1.sh/", "SoftwareApplication", "9.8.7", "5.1 MB"))
        for address in (app["image"], app["screenshot"]):
            self.assertTrue(os.path.isfile(os.path.join(self.out, address.split("?")[0].removeprefix("https://lx1.sh/"))), address)
        self.assertIn("<loc>https://lx1.sh/</loc>", self.built("sitemap.xml"))

    def test_every_page_says_what_search_engines_and_chats_need(self):
        self.build("https://lx1.sh")
        kinds = {"/": "WebSite", "/docs/files/": "TechArticle", "/docs/changelog/": "WebPage", "/components/": "WebPage",
                 "/store/": "CollectionPage", "/store/ports/": "SoftwareApplication"}
        drawn = {"/": "share", "/docs/files/": "share/docs", "/docs/changelog/": "share/changelog", "/components/": "share/components",
                 "/store/": "share/store", "/store/ports/": "share/store-ports"}
        for at in re.findall("<loc>https://lx1.sh(.*?)</loc>", self.built("sitemap.xml")):
            with self.subTest(at=at):
                page = self.built(at.lstrip("/") + "index.html")
                title, about = (html.unescape(re.search(what, page)[1]) for what in ("<title>(.+?)</title>", '<meta name="description" content="(.+?)"'))
                self.assertLessEqual(len(title), 65, title)
                self.assertIn("LX1", title if len(title) <= 54 else "LX1")
                self.assertTrue((50 if "/store/" not in at else 20) <= len(about) <= 160, about)
                picture = re.search('<meta property="og:image" content="https://lx1.sh/(assets/share[^?"]+)', page)[1]
                with open(os.path.join(self.out, picture), "rb") as f:
                    high, wide = struct.unpack(">HH", re.search(rb"\xff[\xc0-\xc2]..\x08(....)", f.read(), re.S)[1])
                self.assertEqual((wide, high), (1200, 630))
                first = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)[1])["@graph"][0]
                self.assertEqual(first["url"], "https://lx1.sh" + at)
                if at in kinds:
                    self.assertEqual((first["@type"], picture), (kinds[at], "assets/%s.jpg" % drawn[at]))

    def test_a_new_extension_shows_the_picture_of_the_store(self):
        os.remove(self.path("site/art/share/store-ports.jpg"))
        self.assertEqual(self.build()[1], [])
        self.assertIn("/assets/share/store.jpg?v=", self.built("store/ports/index.html"))

    def test_pages_ask_only_whom_the_privacy_page_names(self):
        """Nothing is loaded from a different host, and only home may ask GitHub, and only for the newest version."""
        said = self.text("docs/privacy.md").split("\n## The website\n")[1].split("\n## ")[0]
        self.assertIn("The home page also asks GitHub for the latest version number.", said)
        self.build()
        for folder, _, files in os.walk(self.out):
            for name in files:
                path = os.path.relpath(os.path.join(folder, name), self.out)
                if name.endswith(".html"):
                    page = self.built(path)
                    policy = re.search(r'Content-Security-Policy" content="([^"]+)"', page)[1]
                    asked = set(re.findall(r"https?://[^ ;]+", policy))
                    self.assertEqual(asked, {build.RELEASE_API} if path == "index.html" else set(), path)
                    self.assertNotRegex(policy, r"\*|https?:(?!//)|data:|unsafe", path)
                    for tag, attrs in Tags(page).tags:
                        if tag in ("script", "img", "video", "audio", "source", "link", "iframe") and attrs.get("rel") not in ("canonical", "alternate"):
                            for address in [attrs.get(k) or "" for k in ("src", "href", "poster")] + [p.split()[0] for p in (attrs.get("srcset") or "").split(",") if p.strip()]:
                                self.assertNotRegex(address, r"^([a-z]+:|//)", path)
                elif name.endswith(".css"):
                    self.assertNotRegex(self.built(path), r"@import|url\([\"']?([a-z]+:|//)", path)
                elif name.endswith(".js"):
                    self.assertNotRegex(self.built(path), r"https?://|sendBeacon|WebSocket|EventSource", path)


class Look(unittest.TestCase):
    def test_text_has_a_contrast_of_seven(self):
        with open(os.path.join(HERE, "bar.css"), encoding="utf-8") as f:
            dark, light_ = f.read().split("@media (prefers-color-scheme: light)")
        looks = [dict(re.findall(r"--(\w+): (#[0-9a-f]{6}|#[0-9a-f]{3})\b", part)) for part in (dark, light_)]

        def light(c):
            v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            r, g, b = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
            return .2126 * r + .7152 * g + .0722 * b
        for colour in looks:
            colour = {k: v if len(v) == 7 else "#" + "".join(c * 2 for c in v[1:]) for k, v in colour.items()}
            for ground, texts in (("page", "ink sub tint"), ("win", "ink sub tint"), ("card", "ink sub tint"), ("sel", "ink")):
                for text in texts.split():
                    low, high = sorted((light(colour[ground]), light(colour[text])))
                    self.assertGreaterEqual((high + .05) / (low + .05), 7, "%s on %s" % (text, ground))
            # The bar of a box that scrolls, and the frame of a button.
            for ground in ("page", "win", "card", "sel"):
                low, high = sorted((light(colour[ground]), light(colour["edge"])))
                self.assertGreaterEqual((high + .05) / (low + .05), 3, "edge on %s" % ground)
            # The colours of the theme, for code, for “Preview” and for a state, have the limit of the app.
            for text in "info success warning danger secondary".split():
                for ground in ("page", "card", "win", "tile" + text.capitalize()):
                    low, high = sorted((light(colour[ground]), light(colour[text])))
                    self.assertGreaterEqual((high + .05) / (low + .05), 4.5, "%s on %s" % (text, ground))

    def test_space_takes_the_steps_of_the_standard(self):
        """4, 8, 12, 16, 24 and on by 8, and in a row or a card also 2, 6, 10, 14 and 18. A key, a word of code and a drawn screen have their own."""
        for name in ("bar.css", "site.css", "components.css", "home/home.css"):
            for rule, body in re.findall(r"([^{}]+)\{([^{}]*)\}", re.sub(r"(?s)/\*.*?\*/", "", build.read("site/" + name))):
                if re.search(r"\.panel|kbd|code|\.chord|\.caps", rule):
                    continue
                for space in re.findall(r"(?:^|;)\s*((?:row-|column-)?(?:gap|margin|padding)[a-z-]*: [^;]+)", body):
                    steps = [float(s) for s in re.findall(r"(?<![\w.])(\d*\.?\d+)px", space)]
                    self.assertEqual([s for s in steps if s % 8 and (s > 18 or s % 2)], [], "%s: %s { %s }" % (name, rule.strip(), space))

    def test_the_old_address_is_nowhere(self):
        """Only lx1.sh. LX1.app with a capital is the app itself, and app/Uninstall.swift compares that name in small letters."""
        listed = subprocess.run(["git", "-C", REAL, "ls-files", "-z", "--cached", "--others", "--exclude-standard"], capture_output=True, check=True).stdout
        old = OLD_ADDRESS.split("/")[2].encode()
        for path in sorted(filter(None, listed.decode("utf-8").split("\0"))):
            full = os.path.join(REAL, path)
            if path != "app/Uninstall.swift" and os.path.isfile(full):
                with open(full, "rb") as f:
                    self.assertFalse(re.search(rb"(?<![\w.-])" + re.escape(old) + rb"(?!\w)", f.read()), path)

    def test_our_own_words(self):
        for folder, _, names in os.walk(HERE):
            for name in names:
                if name.endswith((".html", ".json")) or name == "start.md":
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        self.assertNotRegex(f.read().lower(), r"\bothers?\b|coming soon", name)


if __name__ == "__main__":
    unittest.main()
