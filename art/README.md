# How the Art Is Made

The [illustration gallery](readme/gallery.md) keeps the previous feature artwork separate from the live launcher preview in the main README.

The [five SVG masters](punk/) supply the mascots. Blood uses M70, Bone M66, Amber M67, Swamp M69 and Vein M68. Use the full drawing for illustrations and the textless `-app.svg`, the Mask on black, for small marks. `make.py` draws it from `-mask.svg`.

Run commands from the repository root. Use scratch folders for `WORK` and `OUT`. Check the results before copying them into the repository. The `site` command also writes directly into `site/`.

| Command | Makes |
|---|---|
| `python3 art/app-icon/make.py OUT` | Five `-app.svg` for `art/punk/` and their PNGs for `art/icons/`, Finder’s `app/AppIcon.icns`, optional ICNS exports, `icon.png` for `docs/media/` and `site-icon.png` for `site/art/icon.png` |
| `python3 art/icons/icons.py OUT/icons.json` | Twelve icons of `src/look/icon_art.blood`, pasted in by hand |
| `python3 art/extensions/icons.py OUT` | `extensions/*/icon.png`, and `ART_STORE` in `src/look/icon_art.blood` |
| `python3 art/sounds/export.py OUT` | `app/sounds/*.wav` |
| `art/film/draw.sh WORK film` | [Weigh-in](film/README.md) as `WORK/film.mp4` (1080p, 60 fps, 17.8 seconds) |
| `art/film/draw.sh WORK site` | Also replaces the home film, title image, Ask clips and posters in `site/` |
| `art/readme/media.sh WORK OUT` | The film, a silent five-second preview and a still for `docs/media/` |
| `art/film/draw.sh OUT cards` | The README banner, feature illustrations, reduced-motion stills and social image |
| `python3 art/readme/stories.py OUT` | The clips that tell a story: `background`, `storage`, `system-controls` and `notes-undo`, with their stills |
| `python3 art/readme/divider.py OUT` | The dividers |
| `python3 art/readme/chart.py OUT` | The file search chart, from the results in `bench/file-search` |
| `node art/readme/preview.mjs OUT` | A page that shows the README the way GitHub does, and a list of dead links |

The other icons in `icon_art.blood` are written there by hand, so that file is their source.

The README links to `docs/media/muoi-film.mp4` and shows the silent preview. Its keyboard examples are illustrations, not recordings. The app preview, step images and linked UI videos are separate assets.

## What to Install

- **Icons, sounds, dividers and chart:** Node 22 or newer, Python 3.12 or newer, and `brew install librsvg`. Then, in a Python environment, `pip install numpy contourpy pillow fonttools`.
- **App icon, README illustrations and film:** on macOS, install the Xcode Command Line Tools and run `brew install ffmpeg imagemagick webp librsvg`. The story clips also need `pip install numpy pillow`.
- **Letters in the pictures:** [JetBrains Mono](https://www.jetbrains.com/lp/mono/), installed for your user.

The story clips draw the app again, in [app.py](readme/app.py) and [stickers.json](readme/stickers.json). When a window, a colour or a sticker of the app changes, change it there and render the clips again.

The animated illustrations and their stills come from the same drawings. Check both before replacing the files in `docs/media/`.

Licences are in [LICENCES.md](LICENCES.md).
