"""Draw the ten action sounds as mono 16-bit PCM: a soft paw on a wooden table. Standard library only."""

from array import array
from math import cos, exp, log10, pi, sin, tan
from pathlib import Path
import random
import sys
import wave

RATE = 44100
# Loudness of the loudest 125 ms in dB, K-weighted. What is heard most often is the quietest.
LOUD = {"move1": -31.5, "move2": -31.5, "move3": -31.5, "held": -37, "turn": -27}
MAIN = -24.5


class Track:
    def __init__(self, ms, rate, seed):
        self.rate, self.x = rate, [0.0] * round(ms * rate / 1000)
        self.rng = random.Random(seed)

    def span(self, at, ms):
        a = round(at * self.rate / 1000)
        return a, min(len(self.x), a + round(ms * self.rate / 1000))

    def rub(self, at, ms, hz, env, level, width):
        """Noise through a moving band. hz and env are functions of 0..1, width is the damping."""
        a, b = self.span(at, ms)
        state, y = [0.0] * 4, []
        for i in range(a - round(6 * self.rate / 1000), b):  # the filter settles before it is heard
            u = max(0.0, (i - a) / max(1, b - a))
            g = 2 * sin(pi * min(hz(u), self.rate / 7) / self.rate)
            v = self.rng.uniform(-1, 1)
            for k in (0, 2):  # twice the same band leaves little hiss above it
                state[k] += g * state[k + 1]
                state[k + 1] += g * (v - state[k] - width * state[k + 1])
                v = state[k + 1]
            if i >= a:
                y.append(v)
        rms = (sum(v * v for v in y) / max(1, len(y))) ** 0.5 or 1.0
        for k, v in enumerate(y):
            self.x[a + k] += level * 0.25 * env(k / max(1, b - a)) * v / rms

    def pad(self, at, hz, give, level=1.0, soft=5.5):
        """One step: wood that gives for a few ms under a contact `soft` ms wide, and a little fur."""
        for ratio, decay, weight in ((1, give, 1), (1.72, give * 0.65, 0.55), (2.63, give * 0.42, 0.34), (3.9, give * 0.25, 0.10)):
            a, b = self.span(at, soft + decay * 7)
            p = 0.0
            for i in range(a, b):
                t = (i - a) * 1000 / self.rate
                p += 2 * pi * (hz * ratio) * (1 + 0.07 * exp(-t / 9)) / self.rate
                up = 0.5 - 0.5 * cos(pi * min(1, t / soft))
                self.x[i] += level * weight * up * exp(-max(0, t - soft) / decay) * sin(p)
        ms = soft + 30
        self.rub(at, ms, lambda u: 950, lambda u: (0.5 - 0.5 * cos(pi * min(1, u * ms / soft))) * exp(-u * 6), level * 0.42, 1.1)

    def fur(self, at, ms, a, b, level):
        self.rub(at, ms, lambda u: a * (b / a) ** u, lambda u: sin(pi * u) ** 2, level, 1.15)


# Length in ms, and what happens in it.
CUES = {
    "move1": (56, lambda t: t.pad(0, 430, 9, 1, 4.6)),
    "move2": (56, lambda t: t.pad(0, 458, 8.5, 1, 4.6)),
    "move3": (56, lambda t: t.pad(0, 405, 9.5, 1, 4.6)),
    "held": (38, lambda t: t.pad(0, 380, 6, 1, 4.6)),
    "show": (190, lambda t: (t.pad(0, 345, 20), t.pad(54, 418, 22, 0.75), t.fur(0, 110, 600, 1000, 0.3))),
    "open": (170, lambda t: (t.pad(0, 385, 12, 0.8, 4.6), t.fur(6, 84, 600, 1500, 0.6), t.pad(66, 560, 20, 1, 5))),
    "turn": (104, lambda t: (t.pad(0, 420, 8, 0.7, 4.6), t.fur(0, 100, 1250, 700, 1.1))),
    "done": (250, lambda t: (t.pad(0, 400, 17, 0.8), t.pad(98, 520, 30, 1, 5))),
    "delete": (270, lambda t: (t.pad(0, 400, 8, 0.4, 4.6), t.fur(6, 128, 1000, 520, 1.0), t.pad(148, 262, 24, 1, 6.5))),
    "no": (196, lambda t: (t.pad(0, 352, 11, 1, 4.6), t.pad(98, 304, 13, 0.95, 5))),
}


def biquad(x, b, a):
    u = v = 0.0
    out = []
    for s in x:
        y = b[0] * s + u
        u = b[1] * s - a[1] * y + v
        v = b[2] * s - a[2] * y
        out.append(y)
    return out


def loudness(x, rate):
    """The loudest 125 ms after the K filter of ITU-R BS.1770: about as long as the ear adds up a short sound."""
    k, q = tan(pi * 1681.974450955533 / rate), 0.7071752369554196
    vh = 10 ** (3.999843853973347 / 20)
    vb = vh ** 0.4996667741545416
    d = 1 + k / q + k * k
    x = biquad(x, [(vh + vb * k / q + k * k) / d, 2 * (k * k - vh) / d, (vh - vb * k / q + k * k) / d], [1, 2 * (k * k - 1) / d, (1 - k / q + k * k) / d])
    k, q = tan(pi * 38.13547087602444 / rate), 0.5003270373238773
    d = 1 + k / q + k * k
    n = round(rate * 0.125)
    power = [v * v for v in biquad(x, [1, -2, 1], [1, 2 * (k * k - 1) / d, (1 - k / q + k * k) / d])]
    s = best = 0.0
    for i, v in enumerate(power):
        s += v
        if i >= n:
            s -= power[i - n]
        best = max(best, s)
    return 10 * log10(max(best / n, 1e-12)) - 0.691


def finish(x, rate, level, tail=10):
    """Take away the lows that a laptop cannot play, set the loudness and let the end reach zero."""
    w = 2 * pi * 130 / rate
    c, al = cos(w), sin(w) / 2 / 0.7071
    x = biquad(x, [(1 + c) / 2 / (1 + al), -(1 + c) / (1 + al), (1 + c) / 2 / (1 + al)], [1, -2 * c / (1 + al), (1 - al) / (1 + al)])
    n = round(rate * tail / 1000)
    for i in range(n):
        x[-1 - i] *= 0.5 - 0.5 * cos(pi * i / n)
    gain = 10 ** ((level - loudness(x, rate)) / 20)
    x = [v * gain for v in x]
    assert max(map(abs, x)) < 0.5
    return x


def cue(name, rate=RATE):
    ms, draw = CUES[name]
    t = Track(ms, rate, name)
    draw(t)
    return finish(t.x, rate, LOUD.get(name, MAIN))


def save(path, x, rate):
    pcm = array("h", (round(v * 32767) for v in x))
    if sys.byteorder != "little":
        pcm.byteswap()
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, rate, 0, "NONE", ""))
        f.writeframes(pcm.tobytes())


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 art/sounds/export.py OUT")
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name in CUES:
        save(out / f"{name}.wav", cue(name), RATE)
