# The Film and the Clips

The film is 17.8 seconds long. Every frame is computed from its time, so any size and frame rate can be drawn again.

`OUT` is one work folder for all steps. Run these from the root of the repository:

```sh
art/film/make.sh OUT      # 720p with sound and voice, OUT/film.mp4
art/film/final.sh OUT     # 1080p, OUT/muoi-film.mp4
art/film/teaser.sh OUT    # the silent loop, OUT/muoi-teaser.webp
```

After a change, draw only the seconds that changed: `art/film/make.sh OUT 5 8.4`. For a quick look, put a few stills side by side: `art/film/sheet.sh look.png weigh 640 360 8 1 4 7.5`.

| File | What it holds |
|---|---|
| `weigh.js` | The film: its three shots and their timing |
| `clips.js`, `more.js` | The README clips |
| `ink.js`, `world.js`, `end.js` | The engraved look, the letters and the name |
| `toy.js`, `toySwat.js` | The mosquito, the hand and how they move |
| `kit.js`, `common.glsl.js` | Camera, light and blur |
| `render.mjs` | Draws frames in Chrome |
| `sound.mjs`, `mix.mjs` | Music and effects, and the mix with the voice |
| `voice.py`, `lines.json`, `voice/` | The five spoken lines |

## Record the App

The clips show real windows. The recordings are too large for the repository, and no script here makes them. To make a clip, record the app yourself.

1. Use a test account on your Mac or made-up data. The window shows your apps, notes and clipboard.
2. Set the window to its medium size on a Retina display. The clips cut the picture at fixed places, so the size must match the table.
3. Save every frame as a PNG at **30 frames a second**, of the window alone and without its shadow. Name them `0000.png`, `0001.png` and so on, in one folder a clip.
4. Put a `keys.txt` beside the frames. Each line is the frame of a key press and the key, for example `16 ⌘K`. It may be empty.
5. Check the folder: `art/film/take.sh CAPTURES`. It stops when a frame is missing, and writes `keys.js`.
6. Draw the clip: `art/film/clip.sh OUT CAPTURES monitor`. `Q=50` makes a smaller file.

| Folder | Pixels | Frames | Keys in `keys.txt` | What happens |
|---|---|---|---|---|
| `monitor` | 1120 × 1040 | 207 | `⌘K`, `↓` five times, `↵`, `↵` | Force quit an app from its menu |
| `open` | 1120 × 1040 | 64 | `m`, `u`, `s`, `↵` | Type three letters, with Music as the first result |
| `clipboard` | 1120 × 1040 | 65 | `↓`, `↓`, `↵` | Choose a copied picture |
| `improve` | 920 × 344 | 121 | `↵` | A sentence is rewritten, then accepted |
| `notes` | 640 × 410, growing to 960 × 690 | 73 | none | A floating note, made larger from frame 21 to 58 |
| `ask` | 1120 × 1040 | 210 | `⌘J` | A question and its answer |
| `search` | 1120 × 1040 | 148 | `n`, `o`, `t`, `e`, `s`, then `down` six times | One word finds many kinds of things |
| `whats-new` | 1120 × 1040 | 239 | `↑`, `↵`, `↓` | The page after an update |

Two clips also need a still of their window beside the folders: `monitor.png` for the list, and `improve.png` for the finished sentence.

The clips cut around these key presses. When your timing is different, change the numbers in `clips.js` or `more.js`.

## Speak the Lines Again

The five lines are in `voice/`, so you need this only after a change to `lines.json`.

1. In a Python environment, run `pip install kokoro-onnx soundfile numpy`.
2. From the [releases of kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx/releases), download `kokoro-v1.0.fp16.onnx` and `voices-v1.0.bin` into one folder, about 206 MB.
3. Run `python3 art/film/voice.py MODEL_FOLDER art/film/voice`, then `node art/film/mix.mjs OUT` to mix it into the film that `make.sh` drew.
