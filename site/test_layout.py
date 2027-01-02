"""The layout standard on the pages, in a real browser: python3 -m unittest discover -s site -p test_layout.py

The rules are in README.md under “Layout”. Each test goes over one page of every kind, so a new page or a new style is held to them too.
Without Chrome they are skipped, as in test_home.py."""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(sys.path[0], "pictures"))
import draw  # noqa: E402
from browser import start  # noqa: E402

PAGES = ("", "docs/storage/", "docs/extensions/", "docs/reference/layout/", "docs/changelog/", "docs/privacy/", "components/", "store/", "store/ports/", "404.html")
# What is seen, and not read out only.
TOOLS = """
const S = (e, part) => getComputedStyle(e, part), R = e => e.getBoundingClientRect(), all = (s, in_ = document) => [...in_.querySelectorAll(s)];
const seen = e => e.checkVisibility({ visibilityProperty: true, opacityProperty: true }) && R(e).width > 2 && !e.closest('.sr, .skip, dialog:not([open]), thead');
const name = e => e.tagName.toLowerCase() + (e.id && '#' + e.id) + [...e.classList].map(c => '.' + c).join('') + ' “' + e.textContent.trim().slice(0, 30) + '”';
const clear = s => /, 0\\)$|^transparent$/.test(s);
const DRAWN = '.sci, .lx, .panel, .news, .film, .capture, .record, svg', ICON = 'svg, img:not(.pic img)';
"""

EDGES = TOOLS + """
const lines = [];
for (const e of all('main *, .foot, .foot p')) {
  if (!seen(e) || e.closest(DRAWN + ', pre, kbd, table, .rail')) continue;
  // What stands at the right of something, in the middle or in a list that scrolls sideways is not at the left edge.
  let beside = false;
  for (let p = e; p.parentElement && p.tagName !== 'MAIN'; p = p.parentElement) {
    const c = S(p.parentElement), before = p.previousElementSibling, row = /flex/.test(c.display) && !/column/.test(c.flexDirection);
    if (row && p.previousSibling?.nodeType === 3 && p.previousSibling.data.trim()) beside = true;
    if (/center|right/.test(S(p).textAlign) || before && seen(before) && !before.matches(ICON) && R(before).right <= R(p).x + 1 && R(before).bottom > R(p).y + 1 || /^"./.test(S(p, '::before').content)) beside = true;
    if (/auto|scroll/.test(c.overflowX) && p.parentElement.scrollWidth > p.parentElement.clientWidth) beside = true;
  }
  if (beside) continue;
  const c = S(e), r = R(e);
  const ground = !clear(c.backgroundColor);
  if ((ground || e.matches('img, .scene')) && c.display !== 'inline') lines.push({ e, ground, x: r.x, top: r.top, end: r.bottom });
  if (c.display === 'inline') continue;
  // The words after an icon are a column too.
  const first = [...e.childNodes].find(n => n.nodeType === 3 ? n.data.trim() : n.nodeType === 1 && seen(n) && !n.matches(ICON));
  if (!first || first.nodeType === 1 && S(first).display !== 'inline') continue;
  const range = document.createRange(); range.selectNodeContents(first);
  const words = first.nodeType === 1 ? R(first) : [...range.getClientRects()].find(q => q.width);
  if (words) lines.push({ e, x: words.left, top: r.top, end: r.bottom });
}
lines.sort((a, b) => a.top - b.top);
const bad = [];
lines.forEach((a, i) => {
  // The next thing in the same column. What starts 12 or more beside it is a column of its own.
  const b = lines.slice(i + 1).find(b => b.top >= a.end - 2 && Math.abs(a.x - b.x) < 11.5 && !a.e.contains(b.e) && !b.e.contains(a.e));
  if (!b || b.top > a.end + 120) return;
  const step = Math.abs(a.x - b.x);
  // A chosen row starts 10 before the words over and under it.
  if (step > .9 && !(Math.abs(step - 10) < .6 && !a.ground !== !b.ground)) bad.push(`${step.toFixed(1)}: ${name(a.e)} and ${name(b.e)}`);
});
return bad;"""

BARS = TOOLS + """
const over = [], bare = [];
for (const e of all('body *')) {
  if (!seen(e)) continue;
  const c = S(e), down = /auto|scroll/.test(c.overflowY) && e.scrollHeight > e.clientHeight + 1, across = /auto|scroll/.test(c.overflowX) && e.scrollWidth > e.clientWidth + 1;
  const bars = all(':scope > .rail:not([hidden])', e.parentElement);
  if (down) over.push(['#x-pages', '.toc ul', '#x-hits', '.catalogue nav', '.samples pre', '#x-filters'].find(s => e.matches(s)));
  if (down && !bars.some(b => b.matches('.down') && Math.abs(R(b).height - R(e).height) < 10 && Math.abs(R(b).y - R(e).y) < 10 && R(b).right <= innerWidth) || across && !bars.some(b => !b.matches('.down'))) bare.push(name(e));
}
return [over, bare];"""

CONTRAST = TOOLS + """
const ink = s => { const m = s.match(/[\\d.]+/g).map(Number); return [m[0], m[1], m[2], m[3] ?? 1]; };
const light = c => { const [r, g, b] = c.map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4); return .2126 * r + .7152 * g + .0722 * b; };
const probe = document.body.appendChild(document.createElement('i')), theme = ['info', 'success', 'warning', 'danger', 'secondary', 'tint'].map(k => { probe.style.color = `var(--${k})`; return S(probe).color; });
probe.remove();
const bad = new Set();
for (const e of all('body *')) {
  if (e.closest('svg, .film, script') || ![...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) || !seen(e)) continue;
  let p = e;
  while (p && clear(S(p).backgroundColor)) p = p.parentElement;
  const [a, b] = [light(ink(S(e).color).slice(0, 3)), light(ink(S(p || document.documentElement).backgroundColor).slice(0, 3))], k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
  // The colours of the theme, and drawings of the app, have the limit of the app.
  if (k < (theme.includes(S(e).color) || e.closest(DRAWN) ? 4.5 : 7)) bad.add(k.toFixed(2) + ' ' + name(e));
}
return [...bad];"""

CLICKS = TOOLS + """
const acts = all('a[href], button, summary, [role=button]').filter(e => seen(e) && !e.closest(DRAWN));
const box = e => { const r = R(e), a = S(e, '::after'), n = v => Math.min(0, parseFloat(v) || 0), on = /^"/.test(a.content) && a.position === 'absolute' ? [n(a.left), n(a.top), n(a.right), n(a.bottom)] : [0, 0, 0, 0];
  return { x: r.x + on[0], y: r.y + on[1], r: r.right - on[2], b: r.bottom - on[3] }; };
const block = e => { while (S(e).display === 'inline') e = e.parentElement; return e; };
return acts.filter(e => {
  const q = box(e), x = (q.x + q.r) / 2, y = (q.y + q.b) / 2;
  if (q.r - q.x >= 23.5 && q.b - q.y >= 23.5) return false;
  // Two links in one sentence are as near as its words.
  return acts.some(o => { if (o === e || block(o) === block(e)) return false; const p = box(o); return Math.hypot(Math.max(p.x - x, 0, x - p.r), Math.max(p.y - y, 0, y - p.b)) < 12; });
}).map(name);"""

# The ring of what has the focus, when a box cuts it: [what it is on, the box], [what it is on] without a ring, or null.
RING = TOOLS + """
const e = document.activeElement;
if (e === document.body || window.met?.has(e)) return 'end';
(window.met ??= new Set()).add(e);
let on = e;
for (let i = 0; i < 3 && on && (S(on).outlineStyle === 'none' || S(on).opacity === '0'); i++) on = on.parentElement;
if (!on || S(on).outlineStyle === 'none') return [name(e)];
const r = R(on), out = parseFloat(S(on).outlineWidth) + parseFloat(S(on).outlineOffset) - .5;
for (let p = on.parentElement; p; p = p.parentElement) {
  const c = S(p), q = R(p);
  if (!/visible/.test(c.overflowX) && p !== document.body && p !== document.documentElement && (r.x - out < q.x || r.right + out > q.right || r.y - out < q.y || r.bottom + out > q.bottom)) return [name(e), name(p)];
  if (c.position === 'fixed') break;
}
return null;"""


class Layout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        start(cls)

    def open(self, at, wide=1280, high=900, dark=False):
        b = self.browser
        b.size(wide, high, 1)
        b.go(at, calm=True, dark=dark)
        b.js("document.fonts.ready.then(() => {})")
        return b

    def settle(self):
        self.browser.js("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

    def ask(self, what):
        return self.browser.js("(() => {%s})()" % what)

    def test_the_bar_stands_still_and_the_page_starts_on_its_line(self):
        for wide in (360, 768, 1024, 1440, 1920):
            first = None
            for at in PAGES:
                with self.subTest(wide=wide, page=at):
                    self.open(at, wide)
                    # Sound has the place of Search on home, and only the docs have the menu of pages.
                    places = self.ask(TOOLS + "return all('.bar a:not(#x-menu), .bar button').map(e => [R(e).x, R(e).y, R(e).width, R(e).height])")
                    first = first or places
                    self.assertEqual(places, first)
                    words, page = self.ask(TOOLS + "return [R(all('.bar .word')[0]).x, Math.min(...all('main h1, main .pages').filter(seen).map(e => R(e).x))]")
                    if at not in ("store/ports/", "404.html") or page - words < 12:  # these two stand in the middle when there is room
                        self.assertAlmostEqual(words, page, delta=.5)

    def test_one_column_has_one_left_edge(self):
        for wide in (390, 768, 1024, 1440):
            for at in PAGES:
                with self.subTest(wide=wide, page=at):
                    self.open(at, wide)
                    self.assertEqual(self.ask(EDGES), [])

    def test_a_picture_of_a_window_starts_on_the_line_of_the_words(self):
        """The window starts at the left edge of every picture and film that any page shows, and that edge is on the line of the words.
        A drawing on a ground of its own has the ground there."""
        b = self.open("docs/storage/")
        found, late = b.js("""(async () => {
  const pages = [...new DOMParser().parseFromString(await (await fetch('/sitemap.xml')).text(), 'text/xml').querySelectorAll('loc')].map(l => new URL(l.textContent).pathname);
  const found = new Set(), late = [];
  for (const page of pages) for (const e of new DOMParser().parseFromString(await (await fetch(page)).text(), 'text/html').querySelectorAll('.pic :is(source, img), .clip > .film :is(source[srcset], img)')) if (!e.closest('.face, .card1')) found.add(e.getAttribute('srcset') || e.getAttribute('src'));
  const list = [...found];
  await Promise.all([0, 1, 2, 3].map(async () => { while (list.length) {
    const src = list.pop(), i = await createImageBitmap(await (await fetch(src)).blob()), c = new OffscreenCanvas(i.width, 1), x = c.getContext('2d');
    x.drawImage(i, 0, -(i.height >> 1));
    const first = x.getImageData(0, 0, i.width, 1).data.findIndex((v, k) => k % 4 === 3 && v) >> 2;
    if (first) late.push(src);
  } }));
  return [[...found], late.sort()];
})()""")
        # Nobody draws the pictures of older releases again, and the logo of their time stands beside the window.
        old = {src for src in found if re.sub(r"(-s)?\.webp.*", "", src.rpartition("/")[2]) in draw.old_only()}
        self.assertTrue(old & set(late), "no old picture has clear points any more: take this exception out")
        for wide in (360, 768, 1280):
            for at, kinds, under in (("docs/storage/", (".pic img", ".clip > .film", ".film img"), 12), ("docs/changelog/", (".pic img", ".pic > .seat"), 8)):
                with self.subTest(wide=wide, page=at):
                    self.open(at, wide)
                    for kind in kinds:
                        steps = self.ask(TOOLS + "return all('.page %s').filter(e => e.matches('.seat') || !e.closest('.face, .card1')).map(e => { const p = e.closest('figure').parentElement; return Math.abs(R(e).x - R(p).x - parseFloat(S(p).paddingLeft)); })" % kind)
                        self.assertTrue(steps, kind)
                        self.assertLess(max(steps), .6, kind)
                    gaps = self.ask(TOOLS + "return all(':is(.pic, .clip) > figcaption').map(e => Math.round(R(e).y - R(e.previousElementSibling).bottom))")
                    self.assertEqual(set(gaps), {under})
        self.assertEqual([src for src in late if src not in old], [], "clear points before the window: draw them again")

    def test_what_is_longer_than_its_box_has_a_bar(self):
        def has(*boxes):
            over, bare = self.ask(BARS)
            self.assertEqual(bare, [])
            self.assertEqual([b for b in boxes if b not in over], [], "these are not longer than their box any more, so this test does not see their bar")
        b = self.open("docs/storage/", 1280, 420)
        has("#x-pages")
        b.js("document.querySelector('.toc summary').click()")
        self.settle()
        has(".toc ul")
        b.click("#x-find")
        b.send("Input.insertText", text="a")
        b.until("document.querySelector('#x-hits').children.length > 5")
        self.settle()
        has("#x-hits")
        self.open("components/", 1280, 420)
        has(".catalogue nav", ".samples pre")
        b = self.open("docs/storage/", 390, 420)
        b.tap("#x-menu")
        self.settle()
        has("#x-pages")
        b = self.open("store/", 390, 420)
        b.tap("#x-filter")
        self.settle()
        has("#x-filters")

    def test_the_words_have_contrast_on_every_ground(self):
        for dark in (False, True):
            for at in PAGES:
                with self.subTest(dark=dark, page=at):
                    b = self.open(at, dark=dark)
                    if at == "docs/storage/":
                        b.js("document.querySelector('.toc').open = true")
                    self.assertEqual(self.ask(CONTRAST), [])
                    if at == "docs/privacy/":
                        b.click("#x-find")
                        b.send("Input.insertText", text="note")
                        b.until("document.querySelector('#x-hits [aria-selected=true] small') !== null")
                        self.assertEqual(self.ask(CONTRAST), [])

    def test_a_list_has_rows_of_one_height(self):
        for wide in (900, 1280):
            b = self.open("docs/storage/", wide)
            b.js("document.querySelectorAll('.pages details').forEach(d => { d.open = true; d.querySelectorAll('a').forEach(a => { a.style.fontWeight = 600; }); })")
            self.assertEqual(self.ask(TOOLS + "return all('.pages li a').filter(e => R(e).height > 36.5).map(name)"), [], "too long for its row, also in bold")

    def test_a_small_target_has_room_around_it(self):
        for wide in (390, 768, 1280):
            for at in PAGES:
                with self.subTest(wide=wide, page=at):
                    self.open(at, wide)
                    self.assertEqual(self.ask(CLICKS), [])

    def test_no_box_cuts_the_ring_of_the_focus(self):
        for wide in (390, 1280):
            for at in ("docs/storage/", "components/", "store/", "store/ports/", "docs/changelog/"):
                with self.subTest(wide=wide, page=at):
                    b, bad = self.open(at, wide), []
                    for _ in range(300):
                        b.key("Tab", 9)
                        got = self.ask(RING)
                        if got == "end":
                            break
                        bad += [got] if got else []
                    self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
