"""Speaks the lines of the film. Usage: voice.py MODEL_FOLDER OUT_FOLDER  (one WAV per line of lines.json, and how long it lasts)

The voice is Kokoro-82M, a computer voice. README.md says how to install it.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

MODEL, OUT = Path(sys.argv[1]), Path(sys.argv[2])
NAME = "mˈuːɔɪ"  # Muỗi, as close as an English voice gets
k = Kokoro(str(MODEL / "kokoro-v1.0.fp16.onnx"), str(MODEL / "voices-v1.0.bin"))


def phonemes(text):
    return k.tokenizer.phonemize(text, "en-us") if text.strip(" .,") else text


OUT.mkdir(parents=True, exist_ok=True)
for i, line in enumerate(json.loads((Path(__file__).parent / "lines.json").read_text())):
    mix = line["voice"].split("+")
    style = sum(k.get_voice_style(v) for v in mix) / len(mix)
    x, rate = k.create(NAME.join(phonemes(part) for part in line["say"].split("Muỗi")), voice=style, speed=line["speed"], is_phonemes=True, trim=True)
    x = np.interp(np.arange(0, len(x) - 1, line["low"]), np.arange(len(x)), x).astype(np.float32)  # a slower tape makes a deeper voice
    sf.write(OUT / f"{i}.wav", x, rate)
    print(f"{i} from {line['at']:5.2f} to {line['at'] + len(x) / rate:5.2f}  {line['say']}")
