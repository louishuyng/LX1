"""Render README illustrations from art/punk. Usage: python3 cards.py OUT."""
from concurrent.futures import ThreadPoolExecutor
from math import cos, pi, sin
from pathlib import Path
from subprocess import run
import sys
import tempfile

PUNK = Path(__file__).resolve().parents[1] / "punk"
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
GROUND = "#100e16"
COLOUR = {70: "#ff4354", 66: "#ff61bd", 67: "#ff8951", 69: "#74fa62", 68: "#4cecff"}
CARDS = """monitor 70 CPU usage|Safari 42%
open 66 mus|Music
search 67 hop dong|2 files
clipboard 69 Clipboard|Paste image
notes 68 New note|# Set list
notes-vim 68 dd   A|Bring water
uninstall 70 Uninstall|Trash
calculator 70 80 + 10%|88
emoji 66 muỗi|Mosquito
improve 67 They is|They are
ask 69 Ask|Why am I itchy?
translate 68 Xin chào|Hello
snippets 70 ;ty|Thank you!
functions 66 Say Hello|Hello, Fern!
import 67 From Raycast|Import snippet
quick-links 69 /links|Harbor Map
google 68 tide pools|Search Google
system-commands 70 Empty Trash?|Esc to cancel
settings 66 sound|Actions
look-and-sound 67 Glass|Glow on
resize 69 560 × 520|720 × 600
shortcuts 68 Shortcut taken|Try new keys
whats-new 70 Update ready|What’s new
extensions 66 Blood Rush|Start typing"""


def draw(*args):
    run(["magick", *args], check=True)


def mascot(number, size):
    path = work / f"{number}-{size}.png"
    if not path.exists():
        run(["rsvg-convert", "-w", str(size), "-o", path, PUNK / f"M{number}.svg"], check=True)
    return path


def animate(name, base, width, scene):
    # Reuse the same pixels on the return trip. Lossless deltas keep still ink still.
    frames = []
    svg = work / f"{name}.svg"
    for i in range(43):
        frame = work / f"{name}-{i}.png"
        svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                       f'width="{width}" height="340" font-family="Menlo" font-weight="bold">'
                       f'<image width="{width}" height="340" xlink:href="{base.name}"/>'
                       f'{scene((1 - cos(pi * i / 42)) / 2)}</svg>')
        run(["rsvg-convert", "-o", frame, svg], check=True)
        frames.append(frame)
    args = []
    for i, frame in enumerate(frames + frames[-2:0:-1]):
        delay = 1200 if i == 42 else 450 if not i else (17, 16, 17)[i % 3]
        args.extend(["-d", str(delay), frame])
    run(["img2webp", "-loop", "0", "-kmin", "0", "-lossless", "-m", "2",
         *args, "-o", OUT / f"{name}.webp"], check=True)
    draw(frames[-1], "-quality", "93", OUT / f"{name}-still.webp")


def lineup(width, height):
    args = ["-size", f"{width}x{height}", "xc:" + GROUND]
    for i, number in enumerate([67, 66, 70, 69, 68]):
        size = [226, 246, 300, 246, 226][i]
        x = width // 2 + (i - 2) * 246 - size // 2
        y = (height - size) // 2
        args.extend([mascot(number, size), "-geometry", f"+{x}+{y}", "-composite"])
    return args


def banner():
    base = work / "band.png"
    draw(*lineup(1280, 340), base)

    def wave(t):
        bars = []
        for i, number in enumerate([67, 66, 70, 69, 68]):
            for j in range(-6, 7):
                h = 4 + (25 - 3 * abs(j)) * sin(pi * (t + i / 5 + j / 9)) ** 2
                bars.append(f'<rect x="{637 + (i-2)*246 + j*12}" y="{328-h}" '
                            f'width="6" height="{h}" rx="3" fill="{COLOUR[number]}"/>')
        return "".join(bars)

    animate("hero", base, 1280, wave)
    draw(mascot(70, 640), "-background", GROUND, "-gravity", "center", "-extent", "960x660",
         "-quality", "92", OUT / "hero-narrow.webp")


def scene(name, number, q, answer, t):
    ink = COLOUR[number]
    paper = "#fff9ee"
    parts = []
    jump = sin(pi * t)

    def label(x, y, words, size=36, fill=paper):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" fill="{fill}">{words}</text>')

    def box(x, y, w, h, fill=GROUND, radius=10):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
                     f'fill="{fill}" stroke="{ink}" stroke-width="5"/>')

    def line(points, fill=ink, width=6):
        parts.append(f'<polyline points="{points}" fill="none" stroke="{fill}" stroke-width="{width}" '
                     'stroke-linecap="round" stroke-linejoin="round"/>')

    def dot(x, y, r, fill=ink):
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')

    def stamp(x, y, size):
        parts.append(f'<image x="{x}" y="{y}" width="{size}" height="{size}" xlink:href="M{number}-app.svg"/>')

    if name == "monitor":
        label(530, 70, q, 40, ink)
        line("320,211 760,211", paper, 3)
        x = 344 + 300*t
        line(f"320,183 {x},183 {x+22},{159-65*t} {x+48},199 {x+64},151 760,151")
        dot(x+22, 159-65*t, 10, paper)
        label(536, 276, answer, 42)
    elif name == "open":
        label(416, 94, q, 46, ink)
        box(336, 125, 162, 100)
        label(417, 188, answer)
        x, y = 533+146*t, 197-50*t-65*jump
        for i in range(5):
            line(f"514,{160+i*19} 760,{160+i*19}", paper, 2)
        dot(x, y, 20)
        line(f"{x+16},{y} {x+16},{y-78} {x+48},{y-65}", ink, 10)
    elif name == "search":
        label(536, 70, q, 42, ink)
        for i in range(2):
            x = 475 + (2*i-1)*90*t
            box(x, 99, 108, 126)
            for j in range(3):
                line(f"{x+21},{130+j*26} {x+83},{130+j*26}", paper, 4)
        x = 320+400*t
        line(f"{x},183 {x+37},221", ink, 14)
        box(x-48, 135, 62, 62, "none", 31)
        label(530, 286, answer)
    elif name == "clipboard":
        label(530, 64, q, 40, ink)
        box(546, 102, 203, 139)
        x, y = 330+241*t, 119-54*jump
        box(x, y, 151, 105, paper)
        dot(x+109, y+28, 14, GROUND)
        line(f"{x+12},{y+87} {x+54},{y+34} {x+94},{y+81} {x+124},{y+60} {x+140},{y+87}", GROUND)
        label(530, 298, answer)
    elif name == "notes":
        box(337, 42, 393, 254, paper)
        for i in range(6):
            line(f"{363+i*68},32 {363+i*68},62", ink, 11)
        label(534, 113, q, 34, GROUND)
        label(534, 178, answer, 42, GROUND)
        x = 383+272*t
        line(f"383,207 {x},207")
        line(f"{x},207 {x+37},249", ink, 18)
        dot(x, 207, 7, GROUND)
    elif name == "notes-vim":
        label(518, 65, "Camp checklist", 36, ink)
        label(503, 128, answer)
        parts.append(f'<g opacity="{max(0, 1-2*t)}">')
        label(503+140*t, 178, answer)
        parts.append('</g>')
        label(503, 228-50*min(1, 2*t), "Pack tent")
        x = 380+254*max(0, 2*t-1)
        line(f"{x},96 {x},135")
        box(337, 242, 400, 56, ink)
        label(537, 282, "dd    NORMAL" if t < .54 else "A    INSERT", 32, GROUND)
    elif name in ("uninstall", "system-commands"):
        label(530, 63, q, 40, ink)
        if name == "uninstall":
            for i, item in enumerate(("Preferences", "Cache")):
                box(318, 151+i*64, 26, 26, GROUND, 3)
                label(464, 175+i*64, item, 29)
            y = 85+66*t*t
            box(641, y, 61, 61, paper)
            label(671, y+40, "App", 25, GROUND)
        else:
            stamp(649, 129-54*t, 100)
            box(321, 135+16*jump, 240, 80, ink)
            label(441, 186+16*jump, answer, 28, GROUND)
            line(f"592,182 {754-121*t},{182-99*t}", paper, 12)
        box(601, 191, 144, 98, ink)
        label(673, 253, "Trash", 33, GROUND)
    elif name == "calculator":
        label(534, 70, q, 42, ink)
        for i in range(8):
            box(326+i*49, 119, 36, 73, paper, 4)
        box(718, 119-30*jump, 31, 73, ink, 4)
        label(733, 166-30*jump, "+", 28, GROUND)
        label(531, 281, f"= {80+round(8*t)}", 62)
    elif name == "emoji":
        label(529, 69, q, 46, ink)
        for i, face in enumerate((":)", ":P", ":D")):
            box(333+i*141, 110, 116, 110)
            label(391+i*141, 178, face, 42)
        x = 331+282*t
        box(x, 109-36*jump, 120, 112, paper)
        stamp(x+17, 121-36*jump, 86)
        label(532, 286, answer)
    elif name == "improve":
        label(515, 111, q, 56)
        line(f"544,97 {544+119*t},97", ink, 10)
        label(535, 230-31*jump, answer, 60, ink)
        line(f"553,252 {553+163*t},252", paper)
    elif name == "ask":
        box(302, 36, 458, 99, GROUND, 39)
        label(532, 99, answer, 38)
        for i in range(3):
            dot(316+i*34, 148+i*13, 6+i*3)
        label(463, 239, q, 48, ink)
        for i in range(3):
            dot(551+48*i, 224-34*sin(pi*t+i)**2, 13)
    elif name == "translate":
        for i, phrase in enumerate((q, answer)):
            x = 476+112*(t if not i else 1-t)
            y = 45+144*i
            box(x-151, y, 302, 100, ink if i else GROUND, 42)
            label(x, y+65, phrase, 42, GROUND if i else paper)
        label(535, 180, "↕", 36)
    elif name == "snippets":
        label(528, 81, q, 50, ink)
        box(335, 118, 390, 142, paper)
        label(528, 196, answer, 44, GROUND)
        x = 336+387*t
        box(x, 116, 423-387*t, 149, GROUND, 4)
        box(x-11, 102, 31, 176, ink)
    elif name == "functions":
        label(531, 63, q, 42, ink)
        box(319, 102, 166, 80)
        label(402, 156, "Fern", 40)
        line("491,142 602,142")
        dot(498+95*t, 142, 13, paper)
        box(612, 102, 121, 80, ink)
        label(672, 155, "f(x)", 34, GROUND)
        label(528, 269-23*jump, answer, 47)
    elif name == "import":
        label(528, 65, q, 39, ink)
        for i in range(3):
            x = 330+246*min(1, max(0, 1.6*t-i*.3))+14*i
            box(x, 102+14*i, 143, 88, paper)
            label(x+71, 160+14*i, ";ty", 38, GROUND)
        line("559,184 559,231 761,231 761,184", ink, 12)
        label(529, 296, answer)
    elif name == "quick-links":
        label(526, 65, q, 40, ink)
        line("320,206 433,123 495,196 683,121", paper)
        x, y = 320+363*t, 206-85*t-39*jump
        line(f"{x},86 {x},{y}")
        dot(x, 86, 25)
        dot(x, 86, 9, GROUND)
        dot(x, y, 10)
        label(528, 278, answer, 42)
    elif name == "google":
        box(312, 44, 443, 90, GROUND, 45)
        label(529, 103, q, 41)
        for i in range(3):
            line(" ".join(f"{330+j*8},{168+i*23+10*sin(j*.5+6*t+i)}" for j in range(51)), ink, 4)
        label(530, 287, answer)
    elif name == "settings":
        label(528, 60, q, 42, ink)
        for i in range(3):
            y = 107+i*49
            line(f"342,{y} 720,{y}", paper)
            dot(376+300*(1-t if i == 1 else t), y, 19)
        label(526, 285, answer, 42)
    elif name == "look-and-sound":
        for i in range(5):
            d = i*10
            parts.append(f'<g opacity="{(1-i/5)*t}">')
            box(380-d, 83-d, 300+2*d, 165+2*d, "none", 22+d)
            parts.append("</g>")
        label(530, 151, q, 50)
        label(530, 214, answer, 38, ink)
    elif name == "resize":
        w, h = 276+154*t, 137+117*t
        box(313, 42, w, h)
        for i in range(3):
            dot(337+i*22, 64, 6)
        label(451, 119, q, 32)
        label(451+77*t, 161+68*t, answer, 32, ink)
        line(f"{283+w},{32+h} {303+w},{12+h}", paper)
    elif name == "shortcuts":
        label(528, 73, q, 39, ink)
        for x, key in [(334, "⌘"), (464, "K"), (594, "K" if t < .5 else "J")]:
            y = 115+22*jump if x != 594 else 115-27*jump
            box(x, y, 116, 98, ink if x == 594 else GROUND)
            label(x+58, y+69, key, 55, GROUND if x == 594 else paper)
        label(528, 289, answer)
    elif name == "whats-new":
        label(526, 61, q, 39, ink)
        y = 159-66*t
        box(354, y, 347, 114, paper)
        label(527, y+51, answer, 38, GROUND)
        box(331, 217, 394, 81, ink)
        line("333,219 527,273 723,219", GROUND)
    elif name == "extensions":
        label(528, 68, q, 44, ink)
        for i, key in enumerate("RUSH"):
            y = 135+22*max(0, 1-abs(3*t-i))
            box(335+i*101, y, 86, 70)
            label(378+i*101, y+49, key, 40)
        dot(378+303*t, 104-19*abs(sin(3*pi*t)), 15)
        label(529, 291, answer)
    else:
        raise ValueError(name)
    return "".join(parts)


def card(line):
    name, number, words = line.split(" ", 2)
    number = int(number)
    base = work / f"base-{name}.png"
    draw("-size", "800x340", "xc:" + GROUND, mascot(number, 288), "-geometry", "+5+26",
         "-composite", base)
    animate("clip-" + name, base, 800, lambda t: scene(name, number, *words.split("|"), t))


with tempfile.TemporaryDirectory() as folder:
    work = Path(folder)
    banner()
    for number in COLOUR:
        mascot(number, 288)
        mark = f"M{number}-app.svg"
        (work / mark).write_bytes((PUNK / mark).read_bytes())
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(card, CARDS.splitlines()))
