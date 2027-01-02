"""Home in a real browser: python3 -m unittest site/test_home.py

Where there is no Chrome, or where it may not start, the tests are skipped. On GitHub they never are."""
import os
import sys
import unittest
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402
from browser import start  # noqa: E402

WIDTHS = ((320, 700), (390, 844), (820, 1100), (1280, 900))


class Home(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        start(cls)

    def open(self, wide=1280, high=900, calm=False):
        b = self.browser
        b.size(wide, high)
        b.go(calm=calm)
        return b

    def test_nothing_runs_over_sideways(self):
        for wide, high in WIDTHS:
            with self.subTest(wide=wide):
                b = self.open(wide, high)
                # The lines behind the launcher reach out on purpose, and .home cuts them. Without both, the rest has to fit by itself.
                over = b.js("(() => { document.querySelector('.record > svg').style.display = 'none'; document.querySelector('.home').style.overflowX = 'visible';"
                            "return [document.documentElement.scrollWidth, innerWidth]; })()")
                self.assertEqual(over, [wide, wide])
                cut = b.js("[...document.querySelectorAll('h1, h2, h3, p, a, button, figcaption, strong')].filter(e => e.getClientRects().length && !e.closest('.screens, .capture, .film')"
                           " && (e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline' || e.getBoundingClientRect().right > innerWidth + .5)).map(e => e.textContent)")
                self.assertEqual(cut, [])
                self.assertEqual(b.errors, [])

    def test_what_is_wider_than_its_box_has_a_bar(self):
        for wide, high in WIDTHS:
            b = self.open(wide, high)
            for box in (".capture", ".screens", ".results"):
                with self.subTest(wide=wide, box=box):
                    over, bar = b.js("(() => { const e = document.querySelector('%s'); return [e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1, !e.nextElementSibling.hidden]; })()" % box)
                    self.assertEqual(over, bar)
            self.assertEqual(b.js("document.querySelector('.capture').tabIndex"), 0 if wide < 804 else -1)

    def test_the_search(self):
        b = self.open()
        rows = "[...document.querySelectorAll('.results button')].filter(r => !r.hidden).map(r => r.textContent)"
        shown = "document.querySelector('.answers article:not([hidden]) h3')?.textContent"
        self.assertEqual(len(b.js(rows)), 9)
        b.click(".hero .go")
        b.rests(.2)
        self.assertEqual(b.js("[document.activeElement.matches('.query input'), Math.round(document.querySelector('#try').getBoundingClientRect().top)]"), [True, 24])
        for typed, found in (("wi-fi", ["System commands"]), ("DISK clean", ["Storage"]), ("notes", ["Notes"]), ("zzz", [])):
            with self.subTest(typed=typed):
                b.js("document.querySelector('.query input').select()")
                b.send("Input.insertText", text=typed)
                self.assertEqual(b.js(rows), found)
                self.assertEqual(b.js("getComputedStyle(document.querySelector('.empty')).display !== 'none'"), not found)
        b.js("document.querySelector('.query input').select()")
        b.key("Backspace", 8)
        self.assertEqual(b.js(shown), "Find room on your Mac.")
        b.key("ArrowDown", 40)
        b.key("ArrowDown", 40)
        self.assertEqual(b.js(shown), "Find a file by name.")
        for _ in range(3):
            b.key("ArrowUp", 38)
        self.assertEqual(b.js(shown), "Switch headphones from the keyboard.")
        b.key("Enter", 13, "\r")
        self.assertEqual(b.js("document.activeElement.textContent"), "Read the system commands guide")
        self.assertEqual(b.errors, [])

    def test_the_three_looks(self):
        for wide, high in ((390, 844), (1280, 900)):
            b = self.open(wide, high)
            press = b.tap if wide == 390 else b.click
            tall = b.js("document.documentElement.scrollHeight")
            for k, look in enumerate(("dark", "light", "glass"), 1):
                with self.subTest(wide=wide, look=look):
                    press(".looks button:nth-child(%d)" % k)
                    b.until("(() => { const e = document.querySelector('.capture img:not([hidden])'); return e.src.includes('launcher-%s') && e.complete && e.naturalWidth; })()" % look)
                    self.assertEqual(b.js("document.querySelectorAll('.capture img:not([hidden])').length"), 1)
                    self.assertEqual(b.js("[...document.querySelectorAll('.looks button')].map(l => l.getAttribute('aria-pressed'))"), ["true" if i == k else "false" for i in (1, 2, 3)])
                    # Two pixels for a point, so it is never scaled.
                    self.assertEqual(b.js("(() => { const e = document.querySelector('.capture img:not([hidden])'); return [e.naturalWidth / e.width, e.naturalHeight / e.height]; })()"), [2, 2])
                    self.assertEqual(b.js("document.documentElement.scrollHeight"), tall)

    def test_the_opening_plays_once_and_rests(self):
        b = self.open()
        b.click(".play")
        self.assertFalse(b.js("document.querySelector('.film').hidden"))
        b.until("document.querySelector('.found').style.opacity === '1'")
        b.until("document.querySelector('.film').hidden")
        self.assertEqual(b.js("document.getAnimations().filter(a => a.playState === 'running').length"), 0)
        b.click(".play")
        b.click(".looks button:nth-child(2)")
        self.assertTrue(b.js("document.querySelector('.film').hidden"))
        self.assertEqual(b.errors, [])

    def test_reduce_motion(self):
        b = self.open(calm=True)
        self.assertEqual(b.js("document.getAnimations().length"), 0)
        self.assertEqual(b.js("document.querySelectorAll('.wait, .settle').length"), 0)
        b.click(".play")
        self.assertEqual(b.js("document.querySelector('.found').style.opacity"), "1")
        self.assertEqual(b.js("document.querySelector('.iris').getAttribute('transform')"), "translate(0 0) scale(1 1)")
        b.until("document.querySelector('.film').hidden")
        b.js("document.querySelector('.screens').focus()")
        b.key("ArrowRight", 39)
        self.assertGreater(b.js("document.querySelector('.screens').scrollLeft"), 100)

    def test_the_sound_button(self):
        b = self.open()
        b.js("localStorage.clear()")
        b = self.open()
        sounds = [u for u in b.asked if "/sounds/" in u]
        self.assertEqual(sounds, [], "a sound loads before anybody did something")
        self.assertEqual(b.js("document.querySelector('#sound').getAttribute('aria-pressed')"), "true")
        b.click(".looks button:nth-child(2)")
        b.until("heard.length === 1")
        b.click("#sound")
        self.assertEqual(b.js("[document.querySelector('#sound').getAttribute('aria-pressed'), document.querySelector('#sound').title]"), ["false", "Sound off"])
        b.click(".looks button:nth-child(3)")
        b.click(".play")
        b.rests(.4)
        self.assertEqual(b.js("heard.length"), 1)
        b = self.open()
        self.assertEqual(b.js("document.querySelector('#sound').getAttribute('aria-pressed')"), "false", "the choice is kept")
        b.click("#sound")
        b.until("heard.length === 1")
        b.click(".play")
        b.until("heard.length === 2 && heard[1] > 3")
        self.assertEqual(b.errors, [])
        b.js("localStorage.clear()")

    def test_the_keyboard_reaches_everything(self):
        b = self.open(390, 844)
        want = b.js("[...document.querySelectorAll('a, button, input, [tabindex=\"0\"]')].filter(e => e.getClientRects().length).length")
        b.js("window.seen = new Set()")
        for _ in range(want + 2):
            b.key("Tab", 9)
            ring = b.js("(() => { const e = document.activeElement; if (e === document.body) return true; seen.add(e);"
                        "return getComputedStyle(e.matches('.query input') ? e.parentElement : e).outlineStyle !== 'none'; })()")
            self.assertTrue(ring, b.js("document.activeElement.outerHTML").split(">")[0])
        self.assertEqual(b.js("seen.size"), want)
        b.js("document.querySelector('.capture').focus()")
        for _ in range(3):
            b.key("ArrowRight", 39)
        b.until("document.querySelector('.capture').scrollLeft > 40")

    def test_a_finger_moves_what_runs_over(self):
        b = self.open(390, 844)
        for box in (".capture", ".screens"):
            x, y = b.place(box)
            b.send("Input.synthesizeScrollGesture", x=x, y=y, xDistance=-160, yDistance=0, gestureSourceType="touch")
            b.until("document.querySelector('%s').scrollLeft > 40" % box)
        b.js("document.querySelector('.screens').scrollLeft = 0")
        b.tap(".screens li:nth-child(1)")
        small = b.js("[...document.querySelectorAll('.home button, .home a:not(.minor a), .last a, .bar a, .bar button')].filter(e => e.getClientRects().length && e.getBoundingClientRect().height < 43.5).map(e => e.textContent)")
        self.assertEqual(small, [], "too small for a finger")

    def test_the_version_comes_from_github(self):
        b = self.open()
        b.until("document.querySelector('[data-release]').textContent === 'Version 9.8.7'")
        self.assertEqual(b.js("document.querySelector('[data-release]').href"), build.REPO + "/releases/tag/v9.8.7")

    def test_no_page_asks_anybody_else(self):
        """docs/privacy.md says who is asked: this site, and GitHub for the newest version, on home only."""
        b = self.browser
        b.size(1280, 900)
        for at in ("", "docs/", "docs/storage/", "docs/changelog/", "store/", "store/ports/", "components/", "404.html"):
            with self.subTest(page=at):
                b.go(at)
                b.js("(async () => { for (let y = 0; y < document.documentElement.scrollHeight; y += 700) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } })()")
                b.rests(.3)
                away = sorted({u for u in b.asked if urlsplit(u).scheme.startswith("http") and not u.startswith(b.home)})
                self.assertEqual(away, [build.RELEASE_API] if at == "" else [])
                self.assertEqual(b.errors, [])


if __name__ == "__main__":
    unittest.main()
