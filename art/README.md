# How the Art Is Made

Run commands from the repository root. Use a scratch folder for `OUT`, and check the results before you copy them into the repository.

| Command | Makes |
|---|---|
| `python3 art/app-icon/make.py OUT` | Finder’s `app/AppIcon.icns`, from `silver.png`. [outside.py](../site/pictures/outside.py) draws the site’s icon for phones from `silver.svg` |
| `python3 art/pages/make.py` | `src/look/page_art.blood`, written in place from `art/app-icon/silver.svg` and the masters in `art/pages/` |
| `rsvg-convert -w 512 -h 512 art/pages/ports.svg -o OUT/icon.png` | `extensions/ports/icon.png`. Blood Rush, Color Picker, Homebrew and Unix Time have their masters there too |
| `python3 art/sounds/export.py OUT` | The ten action sounds of `app/sounds/`. `python3 art/sounds/intro.py OUT` draws `intro.wav` |

The icons in `src/look/icon_art.blood` are written there by hand, so that file is their source.

## What to Install

- **Sounds and page drawings:** Python 3.12 or newer.
- **Icons of extensions:** `brew install librsvg`.
- **App icon:** macOS, which has `sips` and `iconutil`.

Licences are in [LICENCES.md](LICENCES.md).
