# Licences

The drawings, sounds and code in this folder are part of Muỗi under the repository’s [MIT licence](../LICENSE). The five mascot drawings and their textless variants are in [punk/](punk/).

| From others | Where | Licence |
|---|---|---|
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), a computer voice | The five takes in [film/voice/](film/voice/) are part of the original [Weigh-in mix](film/weigh-in.m4a). The model is not included | Apache 2.0 |
| [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), a font | Its letters are drawn in the pictures and the chart. The font files are not included | SIL Open Font License 1.1 |
| [Simple Icons](https://github.com/simple-icons/simple-icons), the marks of ChatGPT and Claude | Beside their names in Settings. The marks belong to OpenAI and Anthropic | CC0 1.0 |
| Unicode Emoji 18.0 and Unicode CLDR 49 | The app's emoji and symbol catalogue | [Unicode License V3](../app/Unicode-LICENSE.txt) |

The [film renderer](film/punk.py) copies the original AAC stream without re-encoding it. Only `film/voice.py` needs the Python package `kokoro-onnx`, which installs a version of `phonemizer` under the GPL 3. Neither is included here, and nothing in the app uses them.
