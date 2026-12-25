# How the Art Is Made

Everything Muỗi shows or plays is drawn by code. These are the sources. The results live in `app/`, `docs/media/`, `extensions/` and `src/look/`.

Run a command from the root of the repository. `OUT` is a folder that you make first, outside the repository. Look at the result first, then copy it over the old file.

| Command | Makes |
|---|---|
| `python3 art/app-icon/make.py OUT` | `app/AppIcon.icns` and `docs/media/icon.png` |
| `python3 art/icons/icons.py OUT/icons.json` | Twelve icons of `src/look/icon_art.blood`, pasted in by hand |
| `python3 art/extensions/icons.py OUT` | `extensions/*/icon.png`, and `ART_STORE` in `src/look/icon_art.blood` |
| `node art/sounds/export.mjs OUT` | `app/sounds/*.wav` |
| `art/film/make.sh OUT`, then `art/film/final.sh OUT` | `docs/media/muoi-film.mp4` |
| `art/film/teaser.sh OUT`, after `make.sh` | `docs/media/muoi-teaser.webp` |
| `art/film/clip.sh OUT CAPTURES open` | `docs/media/clip-open.webp`, and so on for each clip. It needs [recordings of the app](film/README.md#record-the-app) |
| `art/readme/make.sh OUT` | The hero pictures, the social picture and the dividers |
| `python3 art/readme/divider.py OUT` | Only the dividers |
| `python3 art/readme/chart.py OUT` | The file search chart, from the results in `bench/file-search` |
| `art/readme/teaser.sh WORK OUT` | The film loop with round corners, and its still. `WORK` is the `OUT` of `film/make.sh` |
| `art/readme/clips.sh WORK OUT` | The clips with round corners, and their stills |
| `node art/readme/preview.mjs OUT` | A page that shows the README the way GitHub does, and a list of dead links |

The other icons in `icon_art.blood` are written there by hand, so that file is their source.

## What to Install

- **Icons, sounds, dividers and chart:** Node 22 or newer, Python 3.12 or newer, and `brew install librsvg`. Then, in a Python environment, `pip install numpy contourpy pillow fonttools`.
- **App icon, hero, clips and film:** also Google Chrome, and `brew install ffmpeg imagemagick webp`.
- **Letters in the pictures:** [JetBrains Mono](https://www.jetbrains.com/lp/mono/), installed for your user. Without it Chrome quietly takes another font.

The film and the app icon are drawn on the graphics card, so another Mac may give slightly different pixels.

Licences are in [LICENCES.md](LICENCES.md).
