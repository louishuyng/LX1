"""Draw intro.wav, the sound of the opening in which the eye opens. It follows the curves of that picture."""

from math import pi, sin
from pathlib import Path
import sys

from export import MAIN, Track, cue, finish, save

# The opening lasts as long. 32 kHz keeps the file as small as before, and nothing here is above 10 kHz.
MS, RATE = 3140, 32000


def smooth(t): return t * t * (3 - 2 * t)
def out(t): return 1 - (1 - t) ** 3
def phase(ms, at, length): return max(0.0, min(1.0, (ms - at) / length))


def breath(u):
    """Waking: as open as the lid is, with a purr of 24 beats a second under it."""
    ms = u * 900
    lid = out(phase(ms, 180, 510))
    purr = 0.62 + 0.38 * sin(2 * pi * 24 * ms / 1000)
    return smooth(phase(ms, 0, 30)) * (0.26 + 0.78 * lid) * purr * smooth(1 - phase(ms, 470, 430))


def intro():
    t = Track(MS, RATE, "intro")

    def play(name, at, level=1.0):
        a = round(at * RATE / 1000)
        for i, v in enumerate(cue(name, RATE)):
            if a + i < len(t.x):
                t.x[a + i] += v * level / 10 ** (-10 / 20)

    t.rub(0, 900, lambda u: 420 + 420 * out(phase(u * 900, 180, 510)), breath, 0.62, 1.0)
    t.pad(180, 410, 10, 0.34, 5)
    t.rub(720, 720, lambda u: 520 + 700 * smooth(u), lambda u: 4 * u * (1 - u), 0.50, 1.1)  # the strap runs out
    play("show", 1440)  # the search bar
    for name, at in (("move1", 1950), ("move2", 2145), ("move3", 2340)):  # m, u, s
        play(name, at)
    t.fur(2570, 190, 800, 1100, 0.30)  # the rest of the word
    play("done", 2820, 0.95)  # the row
    return finish(t.x, RATE, MAIN, 40)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python3 art/sounds/intro.py OUT")
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    save(out_dir / "intro.wav", intro(), RATE)
