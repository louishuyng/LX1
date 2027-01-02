# The site

One script turns `docs/`, `extensions/` and this folder into plain files: home, docs, components and store. It needs Python 3.9 or later and nothing else, and it downloads nothing.

```sh
python3 site/build.py                         # into build/site, for http://localhost:8000
python3 -m http.server -d build/site          # look at it there
python3 -m unittest discover site             # the tests. Those of home and of the layout need Chrome, and open no window
```

The build stops with file and line at anything it does not understand. Then it checks what it made: links, anchors, titles, sizes. Merging publishes nothing.

## SITE

`SITE` is the full address of the home page. It decides every link, canonical address and sitemap line. It is a local address unless you say so, which keeps a build by accident from claiming to be the real site.

```sh
python3 site/build.py --site https://lx1.sh
```

`robots.txt` is made only when the site is at the root of its host, because nobody reads it in a folder.

## The release

The home page asks GitHub for the latest public release when it opens or returns from the browser’s back-forward cache. The version links to that release. If the check fails, the version of the build stays. The request sends no credentials or referrer.

Publishing adds `--release FILE`, where the file is GitHub's answer about the newest release. The build stops unless that is the version in `app/Info.plist`, its `.dmg` is there, and `CHANGELOG.md` starts with it. Only then does home name the version, in the place of `[[release now]]`. A build without it says “Latest release”.

With `--release` the build also stops while a page still has the name or a picture from before LX1. See [Pictures that wait](#pictures-that-wait).

## Files

| File | What it is |
|---|---|
| `pages.json` | The map of the docs: which heading of which file stands at which address |
| `start.md` | The first page of the docs. A line `:::/docs/list/ /docs/files/` is a list of links to those pages |
| `build.py` | Reads everything, writes the pages |
| `markdown.py` | Markdown to HTML, strict for our docs, without trust for a README of an extension |
| `scenes.py` | Draws the scene that opens each guide, the launcher of the 404 page and the panel in a release note, as HTML |
| `changes.json` | The title of each release, and for each change its kind, its icon and its picture. A change without an entry is shown as *Improved*, so add one for each |
| `redraw.txt` | The pictures and films that wait for a new drawing. See below |
| `screen.py` | Draws a screen of LX1 from its line of JSON |
| `components.py`, `components.css` | The [Components gallery](https://lx1.sh/components/). Each example pairs a preview with JSON and describes what triggers each reply. The build reads the [Small Storage source](../extensions/_storage/main.rb) as text and never runs it. |
| `check.py` | Looks at the finished folder as a visitor would |
| `frame/` | The HTML around the pages |
| `site.css`, `site.js` | One stylesheet and one script for all pages, home too. `bar.css` has the colours, the fonts and the bar at the top |
| `clips/` | One clip for each feature: `NAME.mp4`, 60 frames a second with the sounds of the app, and `NAME.webp`, its still. [Draw the pictures again](../CONTRIBUTING.md#draw-the-pictures-again) has the command |
| `art/` | Fonts, cut to the letters we use, their licences, the icons, the favicon and the pictures for sharing. [outside.py](pictures/outside.py) makes the favicon, the picture of home and the ground of the disk image. [web.py](pictures/web.py) makes the other pictures in `share/` |
| `browser.py` | A Chrome without a window, for `test_home.py`, `test_layout.py` and `web.py` |
| `home/` | Home. See below |

## A page of the docs

Write it in `docs/`, then give it an entry in `pages.json`.

- A page is the part of the file under its `heading`. A heading inside it that has a page of its own becomes a link to that page, so no text stands on two pages.
- `"waits": true` is for a page that is not written yet. It is left out everywhere until its heading is there. Then it appears, and the build asks you to remove the line.
- Without `waits`, a missing file or heading stops the build.
- `"clip": ["monitor", "What it shows."]` puts a clip above the text. It loads and plays once when it is in view. With Reduce Motion or Save Data only the still is there, and the controls play it.
- `"words": ["telex", "uninstall"]` is what people type into the search and the page does not say in its name, `asks`, `title`, `about` or headings. Add a word only when the page answers it.
- `![What it shows](media/steps/clipboard-start.webp "The caption")` on a line of its own is a picture, also inside a step when it is indented like the step's text. Draw it at twice the size it is shown at, and put `clipboard-start-s.webp` beside it when phones need a smaller one.
- An extension shows the clip of its guide in the store. One without a guide has its words under `store.films` in `pages.json`, by its id, and its clip is `ID.mp4`. A test asks for a clip for every extension.
- A clip can have a film and a still for phones too: `NAME-s.mp4` and `NAME-s.webp`.
- Links between files stay as they are on GitHub, such as `functions.md#answers`. The build finds the page that shows the heading. What the site does not show is linked on GitHub.

The docs may use headings, paragraphs, lists, tables, quotes, `> [!NOTE]`, `> [!WARNING]`, bold, emphasis, code, links, `<kbd>`, `<sub>`, and PNG or WebP pictures with words that say what they show. Code is `sh`, `json`, `python`, `ruby` or `text`. A line of JSON with `"show"` gets its screen drawn above it.

## Pictures that wait

A picture can show an old look, an old file name or a mended fault. Until it is drawn again, `redraw.txt` names it by its SHA-256 and its path, and the site leaves it out, with its caption.

- **Draw it again at the same path.** The content is another one then, so the page shows it at once. `draw.py` takes its line out of `redraw.txt`. Do it by hand for what it does not draw.
- **The build says how many it kept back.** Without `--release` that is a note. With `--release` the build stops, so an unfinished site is never published.
- **Older releases are no reason to stop.** The Changelog leaves their old pictures out and keeps their words.
- **[check_media.py](check_media.py) counts them too:** a page whose film waits is a “missing published video”.

## Diagrams

Eleven guides explain steps that are not a screen of the app, such as what `uses` has to say. Their films are drawn by [diagrams.py](pictures/diagrams.py) from the parts in `scenes.py`. It needs ffmpeg, cwebp and Google Chrome, and it opens no window.

```sh
python3 site/pictures/diagrams.py                          # the ones that are not drawn yet
python3 site/pictures/diagrams.py guide-limits --again     # one of them, once more
```

- **The words come from the page.** When a limit, a field or a command changes there, change the film in `diagrams.py` and draw it again.
- **`diagrams.css` and `diagrams.js`** hold the layout and the motion. Time is a parameter of the page, so each frame is exact and a run does not depend on the speed of the Mac.
- **One thing moves at a time,** and the end stands still for 2.8 seconds. The end is also the still.

## Opening scenes

Each guide opens with a scene in `scenes.py`: one thing the page teaches, drawn with the app’s own signs. It follows the appearance of the reader and it is not a screenshot, so it never shows a feature the app does not have. A test fails when a guide has no scene or no icon.

- A length in `u` is a point of the page. One in `v` is a point of the scene, which is 330 wide on a phone and 480 on a desk.
- Write `style="…"` there. `Sheet` turns each one into a class, because the page’s policy forbids inline styles.
- Look at a new scene at 320, 390 and 1280, in both appearances.

## Home

Home is a page of its own in `home/`. It shares the bar, the colours, the fonts, the base styles and the scrolling bars with every page.

| File | What it is |
|---|---|
| `home/index.html` | What stands inside `<main>`, with all its words and links |
| `home/home.css`, `home/home.js` | Loaded on home only, after `site.css` and `site.js`. Without the script nothing is missing but motion, sound and the search |
| `home/bar.html` | The sound button in the bar |
| `home/media/` | The three pictures of the launcher, and the icon of Music in the opening |
| `frame/home.html` | The frame, with the footer. Home is always dark, as its pictures are |

The build puts the drawings in, so none stands there twice:

| In `index.html` | Becomes |
|---|---|
| `[[launcher dark]]` | `home/media/launcher-dark.webp` at half its pixels |
| `[[icon Notes 32]]` | `art/icons/64/Notes.svg` at 32 points. `[[icon Files 32 48]]` takes the one drawn on 48 |
| `[[situation access]]` | `art/situations/access.svg` |
| `[[drawing etch.svg]]` | `art/etch.svg` |
| `[[keys ⇧⌘⌫]]` | One cap for each key. `[[keys esc]]` is one cap with a word |
| `[[extensions ports qr-code]]` | Their icons and titles from `extensions/`. One that is withdrawn is left out |
| `[[release latest]]`, `[[release now]]` | The address of the newest release, and the link with its version |

The sounds are the app’s own, from `app/sounds/`. They load after the first click or key.

### New pictures of the launcher

Photograph the launcher on a Retina screen, in *Dark*, *Light* and *Glass*, as `launcher-dark.png`, `launcher-light.png` and `launcher-glass.png` of 1824 × 1504 pixels with the window in the middle. Then run one command:

```sh
python3 site/pictures/launcher.py FOLDER
```

It cuts and packs every picture it finds in the folder, also when that is only one. Nothing else changes: the build reads the size from the file and gives the new picture a new address. When different words are typed in the pictures, change the three descriptions in `look` in `build.py`.

### Rules

- The page forbids `<script>`, `<style>`, `style="…"`, `onclick="…"` and anything from a different host. Set styles from a script with `element.style`.
- [Privacy](../docs/privacy.md#the-website) says whom the website asks. Two tests hold every page to it, so change that text first when a page needs somebody else.
- [Layout](#layout) holds for home too. The page itself never scrolls sideways.
- A first view may weigh 600 KB. Pictures further down have `loading="lazy"`.
- `/docs/`, `/store/`, `/docs/install/` and `/docs/monitor/` have to be linked.
- Ids that start with `x-` belong to the frame.

## Layout

These rules hold on every page, home too. The app has its own in [docs/layout.md](../docs/layout.md), and the site follows them as far as a page can. Where a drawing says something else, the rule wins. `test_layout.py` measures the ones with a tick in Chrome.

| Rule | Test |
|---|---|
| **The bar** stands at the same places on every page. Every page starts on its line, `--side` in `bar.css`. Never give a page a width or a `--side` of its own. A column in the middle starts at least 12 beside that line | ✓ |
| **One left edge:** what stands in one column starts on one line. Only a chosen row or a card may start 10 before its words. Code, notes, tables and quotes have 12 inside, and words in a list stand 24 in | ✓ |
| **Pictures and films of a window** end where the window ends, with no clear points around it, so they start on the line of the words. Words under a picture or a film stand 12 below it, and 8 in the Changelog | ✓ |
| **Space:** 4, 8, 12, 16, 24, and on by 8. In a row, a card or a key also 2, 6, 10, 14 and 18 | ✓ `test_site.py` |
| **What is longer or wider than its box** scrolls under a bar that stays, beside the rows. The bar has the colour `--edge`, 3 : 1 on every ground. Add a new box to `rails` in `site.js` and to the rule in `site.css` | ✓ |
| **Contrast:** 7 : 1 for words. 4.5 : 1 for the colours of the theme, as in code, *Preview* and a state, and for drawings of the app, because they show the app’s own colours. On the ground of what is chosen, grey words turn into `--ink` | ✓ |
| **Rows** of one list are equally high. When a name is too long for its row, give the list more width or the page a shorter `name` in `pages.json` | ✓ |
| **A click** has 24 × 24 points, or 12 free points from its middle. Links in one sentence are free | ✓ |
| **The ring of the focus** is whole. In a box that scrolls or cuts, draw it inside with `outline-offset: -2px` | ✓ |
| **No line between two areas.** Space and a title part them | |
| **Light and dark** have the same places and sizes. Only colours change | |
| **Nothing moves** with Reduce Motion, and nothing lies on anything else, except a menu and the contents of a page | |
| **Icons side by side** look equally large. Compare what is drawn, not the boxes | |

Look at a changed page at 360, 768, 1024 and 1440, in light and dark, before you say that it is done.

## Search engines and shared links

The build writes a title, a description, the canonical address, a picture and structured data into every page, and `sitemap.xml`, `robots.txt` and `llms.txt` beside them. `test_every_page_says_what_search_engines_and_chats_need` holds each page to it: a title of at most 65 letters and a description of 50 to 160.

A new extension shows the picture of the store until it has its own. Draw it with:

```sh
python3 site/pictures/web.py share
```

## Extensions

Strangers write them, so nothing in them is trusted. HTML in a README is shown as text, links go only to `http` and `https`, pictures are left out, and no code runs. An extension in `stopped.json` is not shown. Dates come from git, so the build needs the whole history.
