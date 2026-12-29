# The site

One script turns `docs/`, `extensions/` and this folder into plain files: home, docs and store. It needs Python 3.9 or later and nothing else, and it downloads nothing.

```sh
python3 site/build.py                         # into build/site, for http://localhost:8000
python3 -m http.server -d build/site          # look at it there
python3 -m unittest discover site             # the tests
```

The build stops with file and line at anything it does not understand. Then it checks what it made: links, anchors, titles, sizes. Merging publishes nothing.

## SITE

`SITE` is the full address of the home page. It decides every link, canonical address and sitemap line. It is a local address unless you say so, which keeps a build by accident from claiming to be the real site.

```sh
python3 site/build.py --site https://muoi.app
```

`robots.txt` is made only when the site is at the root of its host, because nobody reads it in a folder.

## The release

The home page checks GitHub’s latest public release when it opens or returns from the browser’s back-forward cache. Both version links open the matching GitHub release. If the check fails, they say “Latest release” and use GitHub’s latest-release redirect. The request sends no credentials or referrer.

Publishing adds `--release FILE`, where the file is GitHub's answer about the newest release. The build stops unless that is the version in `app/Info.plist`, its `.dmg` is there, and `CHANGELOG.md` starts with it. Only then does home name the version, in the place of `<li class="release"></li>`.

## Files

| File | What it is |
|---|---|
| `pages.json` | The map of the docs: which heading of which file stands at which address |
| `start.md` | The first page of the docs. A line `:::/docs/list/ /docs/files/` is a list of links to those pages |
| `build.py` | Reads everything, writes the pages |
| `markdown.py` | Markdown to HTML, strict for our docs, without trust for a README of an extension |
| `screen.py` | Draws a screen of Muỗi from its line of JSON |
| `check.py` | Looks at the finished folder as a visitor would |
| `frame/` | The HTML around the pages |
| `site.css`, `site.js` | One stylesheet and one script for all pages |
| `clips/` | One clip for each feature: `NAME.mp4`, 1080 × 676 at 60 frames a second without sound, and `NAME.webp`, its still |
| `art/` | Fonts, cut to the letters we use, their licences, the touch icon and the picture for sharing. The site reads the five stickers and Blood’s small mark from [art/punk](../art/punk/) |
| `home/` | Home. See below |

## A page of the docs

Write it in `docs/`, then give it an entry in `pages.json`.

- A page is the part of the file under its `heading`. A heading inside it that has a page of its own becomes a link to that page, so no text stands on two pages.
- `"waits": true` is for a page that is not written yet. It is left out everywhere until its heading is there. Then it appears, and the build asks you to remove the line.
- Without `waits`, a missing file or heading stops the build.
- `"clip": ["monitor", "What it shows."]` puts a clip above the text. It loads and plays once when it is in view. With Reduce Motion or Save Data only the still is there, and the controls play it.
- `"words": ["telex", "uninstall"]` is what people type into the search and the page does not say in its name, `asks`, `title`, `about` or headings. Add a word only when the page answers it.
- `![What it shows](media/steps/clipboard-start.webp "The caption")` on a line of its own is a picture, also inside a step when it is indented like the step's text. Draw it at twice the size it is shown at, and put `clipboard-start-s.webp` beside it when phones need a smaller one.
- A clip can have a film and a still for phones too: `NAME-s.mp4` and `NAME-s.webp`.
- Links between files stay as they are on GitHub, such as `functions.md#answers`. The build finds the page that shows the heading. What the site does not show is linked on GitHub.

The docs may use headings, paragraphs, lists, tables, quotes, `> [!NOTE]`, `> [!WARNING]`, bold, emphasis, code, links, `<kbd>`, `<sub>`, and PNG or WebP pictures with words that say what they show. Code is `sh`, `json`, `python`, `ruby` or `text`. A line of JSON with `"show"` gets its screen drawn above it.

## Home

Home has its own folder, and nothing else has to change for it.

| File | What it is |
|---|---|
| `home/index.html` | What stands inside `<main>`: one `<h1>`, and no `<main>`, `<head>` or `<script>` |
| `home/home.css` | Loaded on home only, after `site.css`, whose colours and fonts it can use, such as `var(--bone)` and `var(--big)` |
| `home/home.js` | Loaded on home only, with `defer`. Optional |
| `home/bar.html` | More for the bar at the top, before the star: a download link, a sound button. Optional |
| `home/media/` | Pictures, films, sounds. Copied as they are |

- Write addresses from the root: `href="/docs/"`, `src="/home/media/a.webp"`. The build moves them under `SITE`. In `home.css`, write `url(media/a.webp)`. A script takes addresses from the page, for example from `img.src`, or puts `document.documentElement.dataset.base` in front.
- The page forbids `<script>`, `<style>`, `style="…"`, `onclick="…"` and anything from another site. Set styles from a script with `element.style`.
- All words, links and commands are in `index.html`, not only in a script. An `<a href>` leads to a page, a `<button>` does something.
- A first view may weigh 600 KB with fonts, styles and scripts. Pictures further down have `loading="lazy"`. A film has `poster`, `width`, `height` and `preload="none"`. The check also counts the pictures a script names by their whole path from the script, such as `'media/a.webp'`. It cannot see a name that is put together, or a film or sound, so load none of those before the first scroll or tap. Only the demo of the app on the first screen may: it loads after everything else has arrived, never with Save Data or Reduce Motion, plays once and weighs at most 200 KB.
- `/docs/`, `/store/`, `/docs/install/` and `/docs/monitor/` have to be linked. An item of a list, `<li><a href="/docs/install/">…</a></li>`, is left out while its page waits, and `<li><a href="/store/ports/">…</a></li>` when that extension is withdrawn.
- Ids that start with `x-` belong to the frame.

## Extensions

Strangers write them, so nothing in them is trusted. HTML in a README is shown as text, links go only to `http` and `https`, pictures are left out, and no code runs. An extension in `stopped.json` is not shown. Dates come from git, so the build needs the whole history.
