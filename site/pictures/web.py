"""The pictures that are made of web pages: python3 site/pictures/web.py [share] [steps]   (requires Chrome and cwebp).

  share  site/art/share/*.jpg         what a chat or a search engine shows for a guide, the store, one extension,
                                      Components or the changelog, 1200 × 630. Home has site/art/share.jpg, see outside.py
  steps  docs/media/steps/NAME.webp   pages of this site for the changelog, each with a version for phones

It builds the site first, so a page is shown as it is now. Run `steps` after the pictures and films on those pages are drawn.
"""
import base64
import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "site"))
import build  # noqa: E402
from browser import Browser, chrome, served  # noqa: E402

ART, STEPS = ROOT / "site/art", ROOT / "docs/media/steps"
# name: page, and what stands at the top of the picture. The page is calm and dark, and the pictures have the sizes of the other steps.
PAGES = {
    "release-1-6-0-web": ("", ""),
    "release-1-6-0-web-store": ("store/blood-rush/", ""),
    "release-1-6-0-docs": ("docs/themes/", ""),
    "release-1-6-0-components": ("components/", "#small-storage"),
    "release-1-6-0-components-copy": ("components/", "#list"),
}
SIZES = {"": (1080, 740, 2), "-s": (480, 560, 2.5)}
WIDE = (1280, 877, 1.6875)  # home has two columns from here on, and the picture is as large as the others


def data(path, kind):
    return "data:%s;base64,%s" % (kind, base64.b64encode(path.read_bytes()).decode())


def drawing(name):
    return (ART / name).read_text(encoding="utf-8").strip()


STYLE = """
@font-face { font-family: Grotesk; src: url(%s); font-weight: 300 700 }
@font-face { font-family: Inter; src: url(%s); font-weight: 100 900 }
@font-face { font-family: Mono; src: url(%s); font-weight: 100 900 }
* { box-sizing: border-box; margin: 0 }
:root { --tint: #ccd2e1; --info: #92c7ee; --success: #a1d2b1; --warning: #f2c16c; --danger: #ff8778; --secondary: #bfabff }  /* dark, as in bar.css */
body { width: 1200px; height: 630px; overflow: hidden; background: #141416; color: #f4f4f5; font-family: Inter }
.name { position: absolute; left: 56px; top: 48px; display: flex; align-items: center; gap: 18px }
.name svg { display: block; height: 52px; width: auto }
.words { position: absolute; left: 56px; bottom: 56px; width: 560px }
h1 { font: 600 76px/1.02 Grotesk; letter-spacing: -.03em; text-wrap: balance }
p { margin-top: 20px; color: #c2c2c9; font-size: 32px; line-height: 1.35; text-wrap: pretty }
.side { position: absolute; left: 656px; right: 56px; top: 0; bottom: 0; display: grid; align-content: center; justify-content: end; gap: 28px }
.side img, .side svg { display: block }
.icons { grid-template-columns: repeat(3, 136px) }
.icons img { width: 136px; height: 136px }
.signs { grid-template-columns: repeat(3, 148px); gap: 20px }
.signs span { display: grid; place-items: center; height: 148px; border-radius: 28px; background: #232326 }
.signs svg { width: 84px; height: 84px }
.one img { width: 340px; height: 340px }
pre { padding: 32px 36px; border-radius: 24px; background: #232326; font: 500 24px/1.6 Mono }
pre i { color: #8fd6a5; font-style: normal }
pre b { color: #a9bcf5; font-weight: 500 }
.art { position: absolute; inset: 0 0 auto 400px; width: 1060px }
.art svg { display: block; width: 100%% }
"""
CODE = """{
  <b>"show"</b>: <i>"list"</i>,
  <b>"title"</b>: <i>"Projects"</i>,
  <b>"items"</b>: [
    { <b>"title"</b>: <i>"Sea"</i> },
    { <b>"title"</b>: <i>"Bay"</i> }
  ]
}"""


def cards():
    """name: title, line under it, and what stands at the right."""
    def sign(name):
        return "<span>%s</span>" % drawing("icons/64/%s.svg" % name)
    icons = {d.name: d for d in sorted((ROOT / "extensions").iterdir()) if d.name[0] not in "_." and (d / "lx1.json").is_file()}
    shown = ("color-picker", "homebrew", "qr-code", "time-zones", "blood-rush", "json-tools", "git-worktrees", "unix-time", "case-converter")
    out = {
        "docs": ("Docs", "Use LX1, run your own scripts and write extensions.",
                 '<div class="side signs">%s</div>' % "".join(map(sign, ("Notes", "Files", "Translate", "Storage", "Monitor", "Clipboard", "Functions", "Links", "System")))),
        "store": ("Extensions", "Small tools for LX1, each one read by a person.",
                  '<div class="side icons">%s</div>' % "".join('<img src="%s">' % data(icons[n] / "icon.png", "image/png") for n in shown if n in icons)),
        "components": ("Components", "Copy a screen for your LX1 extension.", '<div class="side"><pre>%s</pre></div>' % CODE),
        "changelog": ("Changelog", "What is new in LX1.", '<div class="art">%s</div>' % drawing("changes/1-6-0-wide.svg")),
    }
    for name, folder in icons.items():
        said = json.loads((folder / "lx1.json").read_text(encoding="utf-8"))
        out["store-" + name] = (said["title"], said["about"], '<div class="side one"><img src="%s"></div>' % data(folder / "icon.png", "image/png"))
    return out


def share(browser):
    fonts = tuple(data(ART / n, "font/woff2") for n in ("space-grotesk-latin.woff2", "inter-latin.woff2", "mono.woff2"))
    browser.size(1200, 630, 1)
    browser.go("404.html", calm=True, dark=True)
    browser.send("Page.setBypassCSP", enabled=True)
    browser.go("404.html", calm=True, dark=True)
    frame = browser.send("Page.getFrameTree")["frameTree"]["frame"]["id"]
    mark = '<div class="name">%s%s</div>' % (re.sub(r'viewBox="[^"]+"', 'viewBox="9 9 82 82"', drawing("logo.svg"), count=1), drawing("wordmark.svg"))
    (ART / "share").mkdir(exist_ok=True)
    for name, (title, line, side) in cards().items():
        words = '<div class="words"><h1>%s</h1><p>%s</p></div>' % (html.escape(title), html.escape(line))
        browser.send("Page.setDocumentContent", frameId=frame, html="<!doctype html><html lang=en><meta charset=utf-8><style>%s</style><body>%s%s%s" % (STYLE % fonts, side, mark, words))
        browser.js("document.fonts.ready.then(() => Promise.all([...document.images].map(i => i.decode()))).then(() => 1)")
        over = browser.js("[...document.querySelectorAll('h1, p, pre')].filter(e => e.scrollWidth > e.clientWidth + 1).length || document.querySelector('.words').offsetTop < 120")
        if over:
            sys.exit("%s: the words do not fit" % name)
        with tempfile.TemporaryDirectory() as folder:
            png = Path(folder) / "a.png"
            png.write_bytes(browser.picture())
            subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "88", png, "--out", ART / "share" / (name + ".jpg")], check=True, stdout=subprocess.DEVNULL)
        print("drawn", name)


def steps(browser):
    for name, (page, place) in PAGES.items():
        for end, (wide, high, sharp) in SIZES.items():
            if not page and not end:
                wide, high, sharp = WIDE
            browser.size(wide, high, sharp)
            browser.go(page, calm=True, dark=True)
            if place:
                browser.js("document.querySelector(%s).scrollIntoView({ block: 'start', behavior: 'instant' }); scrollBy(0, -24)" % json.dumps(place))
            # A film stands as its poster, without the controls and the ring of a player that loads.
            browser.js("document.querySelectorAll('video').forEach(v => { v.controls = false })")
            browser.js("Promise.all([...document.images].filter(i => i.getClientRects().length && i.getBoundingClientRect().top < innerHeight && i.getBoundingClientRect().bottom > 0).map(i => i.decode().catch(() => 0))).then(() => document.fonts.ready).then(() => 1)")
            browser.rests(.4)
            # A guide ends before its next part, and before the bar with the contents would lie on the words.
            cut = browser.js("Math.min(innerHeight, ...[[document.querySelector('.page .body h2'), 20], [document.querySelector('.page .toc'), 2]].filter(([e]) => e).map(([e, gap]) => e.getBoundingClientRect().top - gap))")
            with tempfile.TemporaryDirectory() as folder:
                png = Path(folder) / "a.png"
                png.write_bytes(browser.picture())
                subprocess.run(["cwebp", "-quiet", "-q", "88", "-sharp_yuv", "-crop", "0", "0", str(round(wide * sharp)), str(int(cut * sharp)), png, "-o", STEPS / (name + end + ".webp")], check=True)
            print("drawn", name + end)


def main():
    asked = sys.argv[1:] or ["share", "steps"]
    if set(asked) - {"share", "steps"}:
        sys.exit(__doc__)
    program = chrome()
    if not program:
        sys.exit("there is no Chrome")
    with served(build.history) as home:
        browser = Browser(program, home)
        browser.latest = None  # the version in a picture would be old with the next release
        try:
            for what in asked:
                {"share": share, "steps": steps}[what](browser)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
