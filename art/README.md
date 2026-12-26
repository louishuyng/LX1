# How the Art Is Made

Everything Muỗi shows or plays is drawn by code. These are the sources. The results live in `app/`, `docs/media/`, `extensions/` and `src/look/`.

Run a command from the root of the repository. `OUT` is a folder that you make first, outside the repository. Look at the result first, then copy it over the old file.

| Command | Makes |
|---|---|
| `python3 art/app-icon/make.py OUT` | `app/AppIcon.icns` and `docs/media/icon.png` |
| `python3 art/icons/icons.py OUT/icons.json` | Twelve icons of `src/look/icon_art.blood`, pasted in by hand |
| `python3 art/extensions/icons.py OUT` | `extensions/*/icon.png`, and `ART_STORE` in `src/look/icon_art.blood` |
| `node art/sounds/export.mjs OUT` | `app/sounds/*.wav` |
| `art/film/draw.sh WORK film` | The film as `WORK/film.mp4`, and in the same way each clip and still picture of [the film folder](film/README.md). The clips need [recordings of the app](film/README.md#record-the-app) |
| `art/readme/media.sh WORK OUT` | The film, its loop, the clips, the hero and the social picture for `docs/media/`, from what is in `WORK` |
| `python3 art/readme/divider.py OUT` | The dividers |
| `python3 art/readme/chart.py OUT` | The file search chart, from the results in `bench/file-search` |
| `node art/readme/preview.mjs OUT` | A page that shows the README the way GitHub does, and a list of dead links |

The other icons in `icon_art.blood` are written there by hand, so that file is their source.

GitHub shows a player only for a video that was uploaded to it, not for a file of the repository. So the player at the top of the README shows a copy of `docs/media/muoi-film.mp4`. After a new film, drop the file into the description of the pull request, and put the address that GitHub writes there into the README.

## What to Install

- **Icons, sounds, dividers and chart:** Node 22 or newer, Python 3.12 or newer, and `brew install librsvg`. Then, in a Python environment, `pip install numpy contourpy pillow fonttools`.
- **App icon, hero, clips and film:** a Mac with Apple silicon, macOS 15 or later and the Xcode Command Line Tools, and `brew install ffmpeg imagemagick webp`. `draw.sh` downloads [Bloodshot](https://github.com/anomalyco/bloodshot) into `build/`.
- **Letters in the pictures:** [JetBrains Mono](https://www.jetbrains.com/lp/mono/), installed for your user.

The film and the app icon are drawn on the graphics card, so another Mac may give slightly different pixels.

Licences are in [LICENCES.md](LICENCES.md).
