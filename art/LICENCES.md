# Licences

The drawings, sounds and code in this folder are part of Muỗi, under the [MIT licence](../LICENSE) of the repository. No stock picture, sample or generated image is used.

| From others | Where | Licence |
|---|---|---|
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), a computer voice | It spoke the five files in `film/voice/`. The model is not included | Apache 2.0 |
| [Bloodshot](https://github.com/anomalyco/bloodshot), a film studio written in Blood | It draws what `film/` describes. `film/draw.sh` downloads it, and it is not included | MIT |
| [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), a font | Its letters are drawn in the pictures and the chart. The font files are not included | SIL Open Font License 1.1 |
| Unicode Emoji 18.0 and Unicode CLDR 49 | The app's emoji and symbol catalogue | [Unicode License V3](../app/Unicode-LICENSE.txt) |

`film/voice.py` needs the Python package `kokoro-onnx`, which installs a version of `phonemizer` under the GPL 3. Neither is included here, and nothing in the app uses them.
