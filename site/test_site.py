"""python3 -m unittest discover site"""
import contextlib
import io
import json
import os
import plistlib
import re
import shutil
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
        self.assertIn('\n  &quot;items&quot;', page)
        self.assertIn('\n      &quot;title&quot;', page)
        self.assertIn('data-line="{&quot;show&quot;:&quot;list&quot;,&quot;items&quot;:[{&quot;title&quot;:&quot;Muỗi &lt;x&gt;&quot;}]}"', page)
        self.assertIn('>Copy line</button>', page)
        self.assertIn('>Copy line</button>', ours('```json\n{"on":"pick","id":"1"}\n```'))
        manifest = ours('```json\n{"muoi":1}\n```')
        self.assertIn('\n  &quot;muoi&quot;', manifest)
        self.assertNotIn('data-line=', manifest)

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
            ("```rust\nx\n```", 1, "code in"),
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
                shutil.copytree(os.path.join(REAL, name), os.path.join(self.root, name), ignore=self.no_art)
            elif name.endswith(".md"):
                shutil.copy(os.path.join(REAL, name), self.root)
        shutil.copytree(os.path.join(REAL, "art", "punk"), os.path.join(self.root, "art", "punk"))
        old = build.ROOT, build.HERE, build.history
        self.addCleanup(lambda: [setattr(build, k, v) for k, v in zip(("ROOT", "HERE", "history"), old)])
        build.ROOT, build.HERE, build.history = self.root, os.path.join(self.root, "site"), dict

    @staticmethod
    def no_art(folder, names):
        """Of docs/media only the pictures of the steps stand on the site. The art of the README is large."""
        return [n for n in names if n != "steps"] if folder == os.path.join(REAL, "docs", "media") else []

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

    def build(self, address="https://example.org/muoi", release=None):
        shutil.rmtree(self.out, ignore_errors=True)
        with contextlib.redirect_stdout(io.StringIO()):
            site = build.Site(address, self.out, release)
            site.build()
        return site, check(self.out, address)[0]

    def stops(self, words):
        with self.assertRaises(Stop) as e:
            self.build()
        self.assertIn(words, str(e.exception))

    def test_is_right_at_a_root_and_in_a_folder(self):
        for address in ("https://example.org", "https://example.org/muoi"):
            self.assertEqual(self.build(address)[1], [])
            home = self.built("index.html")
            self.assertIn('id="audio"', home)
            for name in ("index.html", "docs/index.html", "docs/changelog/index.html",
                         "store/index.html", "store/ports/index.html", "404.html"):
                page = self.built(name)
                self.assertEqual(page.count('<nav aria-label="Site">'), 1, name)
                header = page.split('<header class="bar">', 1)[1].split("</header>", 1)[0]
                self.assertIn('class="word"', header)
                self.assertEqual(re.findall(r'>([^<>]+)</a>', header),
                                 ["Muỗi", "Docs", "Extensions", "changelog", "☆ Star on GitHub"])
                self.assertEqual('id="audio"' in header, name == "index.html")
                self.assertEqual('id="x-find"' in header, name != "index.html")
                self.assertEqual('id="x-menu"' in header, name == "docs/index.html")
        self.assertFalse(os.path.exists(os.path.join(self.out, "robots.txt")))
        self.assertIn('href="/muoi/docs/"', self.built("404.html"))

    def test_docs_index_opens_only_the_current_group(self):
        self.assertEqual(self.build()[1], [])
        page = self.built("docs/list/index.html")
        index = page.split('id="x-pages"')[1].split('</nav>')[0]
        self.assertEqual(index.count('<summary>'), 8)
        self.assertEqual(index.count('<details open>'), 1)
        self.assertIn('<strong>Setlist</strong>', index)
        self.assertEqual(index.count('<svg aria-hidden="true"'), 8)
        self.assertIn('</svg>Use Muỗi<span>21</span></summary>', index.split('<details open>')[1].split('<ul>')[0])
        self.assertIn('aria-label="Find a guide"', index)
        self.assertIn('href="/muoi/docs/list/" aria-current="page"><span aria-hidden="true">02</span>', index)

    def test_changelog_has_its_own_navigation_at_the_original_address(self):
        self.assertEqual(self.build()[1], [])
        link = 'href="/muoi/docs/changelog/"'
        for path in ("index.html", "docs/index.html", "store/index.html"):
            self.assertIn(link + '>changelog</a>', self.built(path))
        page = self.built("docs/changelog/index.html")
        self.assertIn(link + ' aria-current="page">changelog</a>', page)
        self.assertNotIn('id="x-pages"', page)
        self.assertNotIn('class="near"', page)
        self.assertIn('class="toc"', page)
        contents = page.split('<details class="toc">', 1)[1].split('</details>', 1)[0]
        self.assertIn('aria-label="Reading progress"', contents)
        self.assertIn('<span class="number">01</span> / ', contents)
        self.assertIn('href="#121"', contents)
        self.assertNotIn(link, self.built("docs/index.html").split('id="x-pages"')[1].split('</nav>')[0])

    def test_preview_has_no_date_and_each_clip_belongs_to_its_version(self):
        history = self.text("CHANGELOG.md")
        if "## 1.3.0\n" not in history:
            history = history.replace("## 1.2.1", "## 1.3.0\n\n- **Notes:** Vim mode.\n\n## 1.2.1", 1)
            self.put("CHANGELOG.md", history)
        self.build()
        page = self.built("docs/changelog/index.html")
        preview = page.split('<h2 id="130"', 1)[1].split("</section>", 1)[0]
        self.assertIn(">Preview<", preview)
        self.assertNotIn("<time", preview)
        self.assertIn("notes-vim-s.mp4", preview)
        self.assertIn('class="kind new">New', preview)
        translate = page.split('<h2 id="120"', 1)[1].split("</section>", 1)[0]
        self.assertIn('datetime="2026-12-28"', translate)
        self.assertIn("guide-changelog.mp4", translate)
        self.assertIn('class="kind fixed">Fixed', translate)
        self.assertIn('class="kind improved">Improved', translate)

    def test_subheadings_do_not_renumber_the_timeline(self):
        self.assertEqual(self.build()[1], [])
        page = self.built("docs/snippets/index.html")
        self.assertIn('<span class="number">03.1</span><span>Where Muỗi does not listen</span>', page)
        self.assertIn('<span class="number">04</span><span>Fill in parts of the text</span>', page)

    def test_a_page_that_waits_is_nowhere(self):
        pages = json.loads(self.text("site/pages.json"))
        pages["groups"][1]["pages"].append(dict(at="/docs/tomorrow/", name="Tomorrow", asks="When?", title="Tomorrow", about="Not yet.",
                                                file="docs/tomorrow.md", heading="Tomorrow", waits=True))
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
            if os.path.isfile(self.path("extensions/%s/muoi.json" % name)):
                for word in json.loads(self.text("extensions/%s/muoi.json" % name)).get("words", []):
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
        self.assertRegex(page, r'href="/muoi/assets/clips/notes-vim\.mp4\?v=\w+"')
        self.assertIn("https://example.org/muoi/assets/clips/notes-vim.mp4?v=", self.built("docs/notes.md"))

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
        self.assertRegex(clip[0]["src"], r"^/muoi/assets/clips/extensions\.mp4\?v=")
        self.assertNotIn("<video", self.built("docs/privacy/index.html"))
        os.remove(self.path("site/clips/extensions.mp4"))
        self.stops("site/clips/extensions.mp4: this file is missing")

    def test_a_phone_gets_its_own_clip(self):
        for name, body in (("extensions.webp", webp(1120, 1040)), ("extensions-s.webp", webp(960, 880)), ("extensions-s.mp4", b"small")):
            self.invent("site/clips/" + name, body)
        self.assertEqual(self.build()[1], [])
        clip = re.search(r'<figure class="clip">.*?</figure>', self.built("docs/extensions/index.html"))[0]
        self.assertRegex(clip, r'<source media="\(max-width: 599px\)" srcset="/muoi/assets/clips/extensions-s\.webp\?v=\w+" width="480" height="440">'
                               r'<img src="/muoi/assets/clips/extensions\.webp\?v=\w+" alt="" width="560" height="520"></picture>')
        self.assertRegex(clip, r'<video poster="/muoi/assets/clear-poster\.svg" muted playsinline controls preload="none" aria-labelledby="x-clip">'
                               r'<source src="/muoi/assets/clips/extensions-s\.mp4\?v=\w+" media="\(max-width: 599px\)">'
                               r'<source src="/muoi/assets/clips/extensions\.mp4\?v=\w+"></video>')
        self.assertEqual(self.built("assets/clear-poster.svg"), self.text("site/art/clear-poster.svg"))
        for name in ("extensions-s.webp", "extensions-s.mp4"):
            os.rename(self.path("site/clips/" + name), self.path("site/clips/away"))
            self.stops("site/clips/%s: this file is missing" % name)
            os.rename(self.path("site/clips/away"), self.path("site/clips/" + name))

    def test_every_guide_has_a_step_and_a_video(self):
        self.build()
        for group in json.loads(self.text("site/pages.json"))["groups"]:
            for page in group["pages"]:
                if not page["at"].startswith("/docs/"):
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
        image = r'<img src="/muoi/assets/docs/media/steps/a\.webp\?v=\w+" alt="What it shows" width="560" height="520" loading="lazy">'
        end = r"<figcaption>The caption</figcaption></figure></li><li>Then that\.</li></ol>"
        self.assertRegex(self.built("docs/privacy/index.html"), r'<ol><li><p>Do this\.</p>\n<figure class="pic">' + image + end)
        self.assertRegex(self.built("docs/privacy.md"), r'!\[What it shows\]\(https://example\.org/muoi/assets/docs/media/steps/a\.webp\?v=\w+ "The caption"\)')
        self.invent("docs/media/steps/a-s.webp", webp(960, 880))
        self.assertEqual(self.build()[1], [])
        small = r'<source media="\(max-width: 599px\)" srcset="/muoi/assets/docs/media/steps/a-s\.webp\?v=\w+" width="480" height="440">'
        self.assertRegex(self.built("docs/privacy/index.html"), r'<figure class="pic"><picture>' + small + image + "</picture>" + end)
        self.put("docs/privacy.md", good + '\n![](media/steps/a.webp "The caption")\n')
        self.stops("docs/privacy.md:%d: media/steps/a.webp: say in the [ ] what the picture shows" % (len(good.split("\n")) + 1))

    def test_no_section_stands_on_two_pages(self):
        self.build()
        words = "Each argument is one JSON object on one line."
        self.assertIn(words, self.built("docs/functions/answers/index.html"))
        self.assertNotIn(words, self.built("docs/functions/index.html"))
        self.assertIn('href="/muoi/docs/functions/answers/"', self.built("docs/functions/index.html"))
        self.assertIn(words, self.built("docs/functions.md"))
        self.assertNotIn("](#", self.built("docs/functions.md"))

    def test_the_markdown_has_full_addresses(self):
        with open(os.path.join(REAL, "site/art/icon.png"), "rb") as f:
            self.invent("docs/media/a.png", f.read())
        self.put("docs/privacy.md", self.text("docs/privacy.md") + "\n`[a](b.md)` [`code`](functions.md#answers) ![An icon](media/a.png)\n")
        self.assertEqual(self.build()[1], [])
        text = self.built("docs/privacy.md")
        self.assertIn("`[a](b.md)` [`code`](https://example.org/muoi/docs/functions/answers/) ![An icon](https://example.org/muoi/assets/docs/media/a.png?v=", text)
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
        for to in ("/muoi/docs/functions/answers/", "/muoi/docs/functions/#what-it-may-do", build.REPO + "/blob/main/docs/architecture.md", "/muoi/docs/functions/"):
            self.assertIn('href="%s"' % to, html)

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

    def test_an_extension_that_is_not_right_stops(self):
        name, good = "extensions/ports/muoi.json", json.loads(self.text("extensions/ports/muoi.json"))
        for change, words in (({"id": "homebrew"}, "“id”"), ({"author": 'a"b'}, "“author”"), ({"category": "games"}, "“category”"),
                              ({"uses": ["camera"]}, "“uses”"), ({"title": 3}, "“title”"), ({"about": "a" * 200}, "“about”")):
            self.put(name, json.dumps(dict(good, **change)))
            self.stops(words)
        self.put(name, json.dumps(good))
        os.remove(self.path("extensions/ports/README.md"))
        os.symlink("/etc/hosts", self.path("extensions/ports/README.md"))
        self.stops("this is a link")

    def test_a_readme_cannot_reach_the_frame(self):
        self.put("extensions/ports/README.md", EVIL)
        self.put("extensions/ports/muoi.json", json.dumps(dict(json.loads(self.text("extensions/ports/muoi.json")), about='</title><script>x</script>" onload="x')))
        self.assertEqual(self.build()[1], [])
        for name in ("store/ports/index.html", "store/index.html"):
            scripts = [a for tag, a in Tags(self.built(name)).tags if tag == "script"]
            self.assertEqual([a.get("src", a.get("type")).split("?")[0] for a in scripts], ["application/ld+json", "/muoi/assets/site.js"])
        self.assertIn("[[README]] [[CSS]]", self.built("store/ports/index.html"))

    def test_a_withdrawn_extension_is_gone(self):
        self.put("extensions/stopped.json", '{"ports": "a test"}')
        self.put("site/home/index.html", self.text("site/home/index.html") +
                 '<ul><li><a href="/store/ports/"><b>Ports</b></a></li>\n<li><a href="/store/homebrew/"><b>Homebrew</b></a></li></ul>\n')
        self.assertEqual(self.build()[1], [])
        for name in ("sitemap.xml", "store/index.html", "index.html"):
            self.assertNotIn("/store/ports/", self.built(name))
        self.assertIn('<ul>\n<li><a href="/muoi/store/homebrew/"><b>Homebrew</b></a></li></ul>', self.built("index.html"))

    def test_only_a_released_version_is_named(self):
        os.mkdir(self.path("app"))
        with open(self.path("app/Info.plist"), "wb") as f:
            plistlib.dump({"CFBundleShortVersionString": "9.8.7"}, f)
        self.put("CHANGELOG.md", "# Changelog\n\nNews.\n\n## 9.8.7\n\n- a\n")
        file = {"name": "Muoi-9.8.7.dmg", "size": 5139867, "state": "uploaded"}
        good = {"tag_name": "v9.8.7", "draft": False, "prerelease": False, "assets": [file],
                "published_at": "2026-12-30T00:01:00Z"}
        said = os.path.join(self.tmp, "release.json")

        def now(**change):
            with open(said, "w", encoding="utf-8") as f:
                json.dump(dict(good, **change), f)
            return build.released(said)
        release = now()
        self.assertEqual(release, ("9.8.7", 5139867, "2026-12-30"))
        with self.assertRaisesRegex(Stop, "published_at"):
            now(published_at=None)
        self.assertEqual(self.build(release=release)[1], [])
        self.assertIn('<time datetime="2026-12-30">30 Dec 2026</time>', self.built("docs/changelog/index.html"))
        for change, words in (({"tag_name": "v9.8.6"}, "the newest release is v9.8.6"), ({"draft": True}, "Release the app first"),
                              ({"prerelease": True}, "Release the app first"), ({"assets": []}, "has no Muoi-9.8.7.dmg"),
                              ({"assets": [dict(file, state="starter")]}, "has no Muoi-9.8.7.dmg"),
                              ({"assets": [dict(file, name="Muoi-9.8.6.dmg")]}, "has no Muoi-9.8.7.dmg"), ({"assets": None}, "does not say")):
            with self.assertRaises(Stop, msg=words) as e:
                now(**change)
            self.assertIn(words, str(e.exception))
        self.put("CHANGELOG.md", "# Changelog\n\nNews.\n\n## Unreleased\n\n- b\n\n## 9.8.7\n\n- a\n")
        with self.assertRaises(Stop) as e:
            now()
        self.assertIn("ahead of the app", str(e.exception))
        self.assertEqual(self.build()[1], [])
        releases = "https://github.com/louishuyng/muoi/releases/"
        self.assertEqual(self.built("index.html").count('<li><a data-release href="' + releases + 'latest">Latest release</a></li>'), 2)
        self.assertNotIn("softwareVersion", self.built("index.html"))
        self.assertEqual(self.build(release=release)[1], [])
        self.assertEqual(self.built("index.html").count('<li><a data-release href="' + releases + 'tag/v9.8.7">Version 9.8.7</a></li>'), 2)
        self.assertIn("connect-src 'self' https://api.github.com/repos/louishuyng/muoi/releases/latest;", self.built("index.html"))
        self.assertIn("connect-src 'self';", self.built("store/index.html"))
        self.assertIn("connect-src 'self';", self.built("docs/index.html"))
        self.assertIn('"softwareVersion": "9.8.7", "fileSize": "5.1 MB"', self.built("index.html"))
        self.assertEqual(self.build(release=("9.8.7-rc1", 5139867, "2026-12-30"))[1], [])
        self.assertEqual(self.built("index.html").count('<li><a data-release href="' + releases + 'latest">Latest release</a></li>'), 2)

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
            ('href="/muoi/docs/"', 'href="/docs/"', "leaves the site"),
            ('href="/muoi/docs/"', 'href="/muoi/nothing/"', "leads nowhere"),
            ('href="/muoi/docs/"', 'href="/muoi/docs/#nothing"', "no such heading"),
            ("<h1", "<h1>a</h1><h1", "2 headings"),
            ("</main>", '<script>x</script></main>', "a script stands"),
            ("</main>", '<img src="https://a.example/x.png" alt=""></main>', "another site"),
            ("</main>", '<img src="/muoi/assets/icon.png"></main>', "without alt"),
            ("</main>", '<p onclick="x">a</p></main>', "onclick"),
            ("</main>", '<video preload="none" src="/muoi/assets/clips/ask.mp4"></video></main>', "a film needs"),
            ("</main>", '<p id="x-main">a</p></main>', "twice"),
            ("https://example.org/muoi/docs/privacy/", "https://example.org/muoi/docs/", "canonical"),
            ('lang="en"', "", "language"),
        ):
            self.assertIn(old, good)
            with open(page, "w", encoding="utf-8") as f:
                f.write(good.replace(old, new, 1))
            self.assertTrue([w for w in check(self.out, "https://example.org/muoi")[0] if words in w], words)
        with open(page, "w", encoding="utf-8") as f:
            f.write(good)
        with open(os.path.join(self.out, "assets/inter-latin.woff2"), "ab") as f:
            f.write(b"0" * 600 * 1024)
        self.assertTrue([w for w in check(self.out, "https://example.org/muoi")[0] if "before the first scroll" in w])

    def test_the_first_view_counts_what_a_script_loads(self):
        os.makedirs(self.path("site/home/media"), exist_ok=True)
        with open(self.path("site/home/media/heavy.webp"), "wb") as f:
            f.write(b"0" * 600 * 1024)
        self.assertEqual(self.build()[1], [])
        self.assertFalse(os.path.exists(os.path.join(self.out, "home/media/heavy.webp")))
        self.put("site/home/home.js", "new Image().src = 'media/heavy.webp';")
        self.assertRegex("\n".join(self.build()[1]), r"^/: a phone loads \d+ KB before the first scroll$")
        self.put("site/home/home.js", "new Image().src = 'media/nothing.webp';")
        self.assertEqual(self.build()[1], ["home.js: media/nothing.webp leads nowhere"])


class Look(unittest.TestCase):
    def test_text_has_a_contrast_of_seven(self):
        with open(os.path.join(HERE, "site.css"), encoding="utf-8") as f:
            colour = dict(re.findall(r"--(\w+): (#[0-9a-f]{6})", f.read()))

        def light(c):
            v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            r, g, b = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
            return .2126 * r + .7152 * g + .0722 * b
        for ground, texts in (("ground", "bone ink dim rose"), ("step", "bone ink dim rose"), ("row", "bone ink dim")):
            for text in texts.split():
                low, high = sorted((light(colour[ground]), light(colour[text])))
                self.assertGreaterEqual((high + .05) / (low + .05), 7, "%s on %s" % (text, ground))

    def test_our_own_words(self):
        for folder, _, names in os.walk(HERE):
            for name in names:
                if name.endswith((".html", ".json")) or name == "start.md":
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        self.assertNotRegex(f.read().lower(), r"\bothers?\b|coming soon", name)


if __name__ == "__main__":
    unittest.main()
