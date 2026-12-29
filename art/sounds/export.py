"""Render the B cues as mono 16-bit PCM at 44.1 kHz."""

from pathlib import Path
import sys
from math import exp, pi, sin
import io, wave, random, struct

RATE = 44100
# Peak dBFS, then (delay ms, length ms, initial Hz, final Hz, amplitude, edge).
spec = {
    "move1": (-14, [(0, 59, 925, 570, 1, 0.13)]),
    "move2": (-14, [(0, 61, 980, 610, 1, 0.12)]),
    "move3": (-14, [(0, 56, 875, 525, 1, 0.15)]),
    "held": (-21, [(0, 39, 690, 446, 1, 0.055)]),
    "show": (-11, [(0, 148, 228, 497, 1, 0.19), (35, 150, 535, 785, 0.51, 0.095)]),
    "open": (-11, [(0, 68, 1190, 565, 0.6, 0.28), (18, 109, 430, 970, 1, 0.17)]),
    "turn": (-14, [(0, 73, 540, 355, 1, 0.22), (31, 54, 699, 490, 0.65, 0.24)]),
    "done": (-10, [(0, 115, 575, 635, 0.75, 0.14), (78, 168, 900, 954, 1, 0.09)]),
    "delete": (-11, [(0, 61, 1470, 580, 0.63, 0.38), (47, 134, 515, 155, 1, 0.32)]),
    "no": (-9, [(0, 89, 416, 315, 1, 0.44), (104, 106, 345, 255, 0.91, 0.48)]),
}


def samples(ms):
    return round(ms * RATE / 1000)


def tone(name):
    peak, parts = spec[name]
    rng = random.Random(name)
    audio = [0.0] * max(samples(d) + samples(length) for d, length, *_ in parts)
    for delay, length, start, end, amp, edge in parts:
        offset = samples(delay)
        count = samples(length)
        decay = length * 0.00019
        noise = 0
        for i in range(count):
            t = i / RATE
            u = i / (count - 1)
            phase = 2 * pi * (end * t + (start - end) * decay * (1 - exp(-t / decay)))
            env = sin(min(1, t / 0.0024) * pi / 2) ** 2 * exp(-4.1 * u) * min(1, (1 - u) * 5) ** 2
            noise = 0.77 * noise + 0.23 * rng.uniform(-1, 1)
            grain = sin(2.71 * phase) + 0.55 * sin(1.47 * phase) + noise * 1.35
            audio[offset + i] += amp * env * (
                sin(phase + 0.25 * exp(-22 * u) * sin(2 * phase)) + edge * exp(-6 * u) * grain
            )

    scale = 32767 * 10 ** (peak / 20) / max(map(abs, audio))
    vals = [round(v * scale) for v in audio]
    assert max(map(abs, vals)) < 24000 and vals[-1] == 0 and max(vals) > 1400
    out = io.BytesIO()
    with wave.open(out, "wb") as fp:
        fp.setnchannels(1)
        fp.setsampwidth(2)
        fp.setframerate(RATE)
        fp.writeframes(struct.pack("<%dh" % len(vals), *vals))
    return out.getvalue()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 art/sounds/export.py OUT")
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in spec:
        (out / f"{name}.wav").write_bytes(tone(name))
