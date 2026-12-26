"""Speaks the lines of the film. Usage: voice.py MODEL_FOLDER OUT_FOLDER  (one WAV per line of lines.json, ready for score.blood, and how long it lasts; needs ffmpeg)

The voice is Kokoro-82M, a computer voice. README.md says how to install it.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

MODEL, OUT = Path(sys.argv[1]), Path(sys.argv[2])
NAME = "mˈuːɔɪ"  # Muỗi, as close as an English voice gets
# Fuller, more even, and as loud as the film wants it.
STUDIO = "highpass=f=70,bass=g=3:f=160,acompressor=threshold=.08:ratio=4:attack=4:release=120:makeup=2.2,loudnorm=I=-15:TP=-2:LRA=5,aresample=48000"
k = Kokoro(str(MODEL / "kokoro-v1.0.fp16.onnx"), str(MODEL / "voices-v1.0.bin"))


def phonemes(text):
    return k.tokenizer.phonemize(text, "en-us") if text.strip(" .,") else text


OUT.mkdir(parents=True, exist_ok=True)
for i, line in enumerate(json.loads((Path(__file__).parent / "lines.json").read_text())):
    mix = line["voice"].split("+")
    style = sum(k.get_voice_style(v) for v in mix) / len(mix)
    x, rate = k.create(NAME.join(phonemes(part) for part in line["say"].split("Muỗi")), voice=style, speed=line["speed"], is_phonemes=True, trim=True)
    x = np.interp(np.arange(0, len(x) - 1, line["low"]), np.arange(len(x)), x).astype(np.float32)  # a slower tape makes a deeper voice
    plain = OUT / f"{i}-plain.wav"
    sf.write(plain, x, rate)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", plain, "-af", f"aresample=48000,{STUDIO}", OUT / f"{i}.wav"], check=True)
    plain.unlink()
    print(f"{i}  {len(x) / rate:.2f} s  {line['say']}")
