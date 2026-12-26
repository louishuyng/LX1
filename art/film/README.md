# The Film and the Clips

The film, the nine clips of the README, its still pictures and the big app icon are one program, written in Blood with [Bloodshot](https://github.com/anomalyco/bloodshot). Every frame and every sound is computed from its time, so any of them can be drawn again.

You need a Mac with Apple silicon, macOS 15 or later, the Xcode Command Line Tools, and [JetBrains Mono](https://www.jetbrains.com/lp/mono/) installed for your user. `OUT` is a work folder outside the repository. Run these from the root of the repository:

```sh
art/film/draw.sh OUT film                            # OUT/film.mp4, 1080p at 60 frames a second, with sound and voice
TAKES=RECORDINGS art/film/draw.sh OUT monitor        # OUT/monitor.mp4, with sound
TAKES=RECORDINGS art/film/draw.sh OUT monitor 3 7.5  # two moments as pictures, for a quick look
art/readme/media.sh OUT MEDIA                        # what the README shows, from everything in OUT
```

`draw.sh` keeps its own copy of Bloodshot in `build/bloodshot`, at the commit it names, because Bloodshot still changes a lot. Bloodshot brings its own version of Blood, so the version in `package.blood` stays that of the app. The first run downloads both. After that, on a Mac that is also in use, the film takes about 16 minutes and a clip 2 to 6. Keep the Mac awake, because a render stops while it sleeps.

| File | What it holds |
|---|---|
| `shows.blood` | What can be drawn, how long it is, and the moment of everything that happens in it |
| `pose.blood` | How the mosquito and the hand move |
| `ink.metal` | The engraved look: the mosquito, the hand, the block and the blood |
| `words.blood` | What is written on the block, on the keys and over the picture |
| `window.blood`, `backdrop.metal` | The recorded window, and the dots behind it |
| `letters.blood`, `letters.png` | The body of the letters in the name |
| `sound.blood`, `score.blood` | The instruments, and what each show plays |
| `voice.py`, `lines.json`, `voice/` | The five spoken lines |
| `muoi.blood` | Puts a show together for Bloodshot |

The main moments of each show are in `shows.blood`. Move one there, and most of the picture, the words and the sound move with it. Some times do not move, because they are plain numbers:

- **`score.blood`:** the five spoken lines (`LINES`), the two beeps after the blow in the film, the heartbeats and often the shadow before a blow, and the clicks of the first keys in a clip.
- **`pose.blood`, `words.blood` and `window.blood`:** parts of a movement, the first keys of a clip, and how its window comes in.

So after a move, look for plain numbers in the same show in these four files, then watch and listen to the result.

## Record the App

The clips show real windows. The recordings are too large for the repository, and no script here makes them. To draw a clip, record the app yourself.

1. Use a test account on your Mac or made-up data. The window shows your apps, notes and clipboard.
2. Set the window to its medium size on a Retina display. The clips cut the picture at fixed places, so the size must match the table.
3. Save every frame as a PNG at **30 frames a second**, of the window alone and without its shadow. Name them `0000.png`, `0001.png` and so on, in one folder a clip.
4. Draw the clip: `TAKES=RECORDINGS art/film/draw.sh OUT monitor`. It stops and names the picture when one is missing.

| Folder | Pixels | Frames | Keys | What happens |
|---|---|---|---|---|
| `monitor` | 1120 × 1040 | 207 | `⌘K`, `↓` five times, `↵`, `↵` | Force quit an app from its menu |
| `open` | 1120 × 1040 | 64 | `m`, `u`, `s`, `↵` | Type three letters, with Music as the first result |
| `clipboard` | 1120 × 1040 | 65 | `↓`, `↓`, `↵` | Choose a copied picture |
| `improve` | 920 × 344 | 121 | `↵` | A sentence is rewritten, then accepted |
| `notes` | 640 × 410, growing to 960 × 690 | 73 | none | A floating note, made larger from frame 21 to 58 |
| `ask` | 1120 × 1040 | 210 | `⌘J` | A question and its answer |
| `search` | 1120 × 1040 | 148 | `n`, `o`, `t`, `e`, `s`, then `↓` six times | One word finds many kinds of things |
| `extensions` | 1120 × 1040 | 390 | `↵`, `↵`, then the words of the game | Blood Rush is installed from the store and played |
| `whats-new` | 1120 × 1040 | 239 | `↑`, `↵`, `↓` | The page after an update |

Two clips also need a still of their window beside the folders: `monitor.png` for the list, and `improve.png` for the finished sentence.

The clips cut around the frames where the keys are pressed. When your timing is different, change the numbers at the top of `window.blood`.

## Speak the Lines Again

The five lines are in `voice/`, so you need this only after a change to `lines.json`.

1. In a Python 3.12 environment, run `pip install kokoro-onnx==0.6.1 onnxruntime==1.32.0 phonemizer==3.6.0 soundfile==0.14.0 numpy==2.5.5`, and `brew install ffmpeg`. The lines in `voice/` were made with these versions.
2. From the release [model-files-v1.0](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) of kokoro-onnx, download the first two files below into one folder, about 206 MB. Take them from this release: `model-files-v1.1` has a different model under the same name. Compare what `shasum -a 256` prints:

   | File | SHA-256 |
   |---|---|
   | `kokoro-v1.0.fp16.onnx` | `c1610a859f3bdea01107e73e50100685af38fff88f5cd8e5c56df109ec880204` |
   | `voices-v1.0.bin` | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |
   | `kokoro_onnx-0.6.1-py3-none-any.whl`, which pip downloads | `50c8de4950d601df41428ee5462a48c8a78bef441bf671f2492e070ef44d8a32` |

3. Run `python3 art/film/voice.py MODEL_FOLDER art/film/voice`. When a line starts is in `score.blood`.
