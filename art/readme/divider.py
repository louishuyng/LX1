# divider.py OUT   Three dividers for the README, into the folder OUT. Seven engraved lines are pulled down to one bite. The blood runs further each time, so the page fills as you read.
# The grey reads on white and on GitHub's dark page (#0d1117), and there is no background.
import math, os, sys
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H, GREY, RED = 1280, 64, "#85858a", "#d81f3f"
def draw(name, b, reach, drop):
    n, out = 7, []
    def y(i, x):
        k = i / (n - 1); a = 34 + 60 * (1 - k)
        return 5 + 3.6 * i + (3 + 14 * k ** 1.3) / (1 + ((x - b) / a) ** 2)
    def thick(i, x):
        ends = min(1, x / 90, (W - x) / 90); return (1.35 + 1.0 * math.exp(-((x - b) / 150) ** 2)) * max(0, ends) ** .5
    def band(i, x0, x1, f):
        xs = []; x = x0
        while x < x1: xs.append(x); x += 2.5 + min(18, abs(x - b) / 9)
        xs.append(x1); up = [(x, y(i, x) - f(i, x) / 2) for x in xs]; dn = [(x, y(i, x) + f(i, x) / 2) for x in reversed(xs)]
        return "M" + "L".join(f"{p:.1f} {q:.2f}" for p, q in up + dn) + "Z"
    out.append(f'<path fill="{GREY}" d="{"".join(band(i, 0, W, thick) for i in range(n))}"/>')
    reds = []
    for i in range(n):
        r = reach * (.35 + .65 * (i / (n - 1))); a, z = max(0, b - r), min(W, b + r)
        reds.append(band(i, a, z, lambda i, x: (thick(i, x) + 1.1) * min(1, (r - abs(x - b)) / (r * .55)) ** .6 if abs(x - b) < r else 0))
    out.append(f'<path fill="{RED}" d="{"".join(reds)}"/>')
    t = y(n - 1, b); r = 4.6; cy = t + drop
    out.append(f'<path fill="{RED}" d="M{b} {t - 1:.1f}C{b + 1.2} {cy - 7:.1f} {b + r} {cy - 4:.1f} {b + r} {cy:.1f}A{r} {r} 0 0 1 {b - r} {cy:.1f}C{b - r} {cy - 4:.1f} {b - 1.2} {cy - 7:.1f} {b} {t - 1:.1f}Z"/>')
    open(os.path.join(OUT, name), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{"".join(out)}</svg>\n')
draw("divider-1.svg", 320, 90, 7); draw("divider-2.svg", 640, 230, 8); draw("divider-3.svg", 960, 520, 9)
