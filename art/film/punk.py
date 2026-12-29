"""Draw the weigh-in and Ask from the five print masters. No audio synthesis."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import argparse

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "art/punk"
HOME = ROOT / "site/home/media"
CLIPS = ROOT / "site/clips"
CAST = (66, 67, 70, 69, 68)
RED = "#ff1744"


def ff(*args):
    run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], check=True)


def plate(path, content, w=1920, h=1080):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">
    <rect width="100%" height="100%" fill="#0c090f"/>
    <g fill="none" stroke="#302431" stroke-width="3">
    {''.join(f'<circle cx="{w//2}" cy="{h*0.43}" r="{r}"/>' for r in range(60, w, 36))}
    </g>{content}</svg>"""
    run(["rsvg-convert", "-o", path], input=svg.encode(), check=True)


def label(x, y, size, words, color="#fff6dc"):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="Menlo, monospace" '
            f'font-weight="bold" text-anchor="middle" font-size="{size}">{words}</text>')


def master(tmp, n, size, small=False):
    src = ART / f"M{n}{'-app' if small else ''}.svg"
    out = tmp / f"{src.stem}-{size}.png"
    run(["rsvg-convert", "-w", str(size), "-o", out, src], check=True)
    return out


def overlay(layers, image, x, y, start, stop):
    i = len(layers) + 1
    layers.append((image, f"[v{i-1}][{i}:v]overlay=x='{x}':y='{y}':"
                   f"enable='gte(t,{start})*lt(t,{stop})'[v{i}]"))


def movie(target, base, layers, frames, sound=None):
    inputs = ["-loop", "1", "-framerate", "60", "-i", base]
    for image, _ in layers:
        inputs.extend(["-i", image])
    audio = []
    if sound:
        inputs.extend(["-i", sound])
        audio = ["-map", f"{len(layers)+1}:a", "-c:a", "copy"]
    graph = "[0:v]format=yuv420p[v0];" + ";".join(f for _, f in layers)
    ff(*inputs, "-filter_complex", graph, "-map", f"[v{len(layers)}]", *audio,
       "-t", str(frames / 60), "-c:v", "libx264", "-crf", "17" if sound else "22",
       "-movflags", "+faststart", target)


def film(tmp, target):
    layers = []
    base = tmp / "scale.png"
    plate(base, f'<rect x="340" y="798" width="1240" height="270" rx="84" fill="#fff6dc"/>'
          '<rect x="367" y="821" width="1186" height="222" rx="66" fill="#130e18"/>')
    # Land on the voice beats, overload the scale on the first impact.
    beats = (0, 2.3, 3.65, 5.1, 6.35, 7.45)
    for i, n in enumerate(CAST):
        start, end = beats[i:i+2]
        phase = f"(t-{start})"
        overlay(layers, master(tmp, n, 760), f"580+24*sin(6*{phase})",
                f"45-650*pow(max(0,1-3*{phase}),2)-abs(48*sin(10*{phase}))", start, end)
        screen = tmp / f"dial{i}.png"
        plate(screen, label(380, 132, 126, f"0.00{i} g", RED), 760, 176)
        overlay(layers, screen, 580, 842, start, end)
    broken = tmp / "broken.png"
    plate(broken, label(960, 993, 194, "ERR", RED) +
          '<path d="M0 820H800L948 784 895 846 1020 791 1110 820H1920" '
          'fill="none" stroke="#fff6dc" stroke-width="14"/>')
    overlay(layers, broken, 0, 0, 7.45, 11.5)
    title = tmp / "title.png"
    plate(title, label(960, 545, 440, "Muỗi", RED) +
          label(960, 987, 66, "A small launcher that bites."))
    overlay(layers, title, 0, 0, 11.5, 17.8)
    for i, n in enumerate(CAST):
        drift = f"sin(5*t+{i})"
        overlay(layers, master(tmp, n, 370), 35 + 370*i,
                f"390-64*{drift}-790*pow(max(0,1-2*(t-7.45)-{i}*.14),2)", 7.45, 11.5)
        overlay(layers, master(tmp, n, 280), 260 + 280*i,
                f"594+15*{drift}+500*pow(max(0,1-2*(t-11.5)+{i}*.25),2)", 11.5, 16.95)
    movie(target, base, layers, 1068, Path(__file__).with_name("weigh-in.m4a"))


def poster(video, second):
    with TemporaryDirectory() as folder:
        frame = Path(folder) / "poster.png"
        ff("-ss", second, "-i", video, "-frames:v", "1", frame)
        run(["cwebp", "-quiet", "-q", "76", frame, "-o", video.with_suffix(".webp")], check=True)


def ask(tmp):
    base = tmp / "ask.png"
    plate(base, label(540, 585, 73, "why am i itchy?"), 1080, 676)
    layers = []
    overlay(layers, master(tmp, 69, 458), "311+28*sin(4*t)+1100*pow(max(0,t-3.1),2)",
            "35+22*sin(6*t)-280*pow(max(0,t-3.1),2)", 0, 4)
    overlay(layers, master(tmp, 69, 135, True), 472, "50+700*pow(max(0,1-3*(t-4)),2)", 4, 6.24)
    overlay(layers, Path(__file__).with_name("answer.png"), 28,
            "232+444*pow(max(0,1-2*(t-4)),3)", 4, 6.24)
    target = CLIPS / "ask.mp4"
    movie(target, base, layers, 374)
    small = CLIPS / "ask-s.mp4"
    ff("-i", target, "-vf", "scale=840:526:flags=lanczos", "-crf", "23", "-movflags", "+faststart", small)
    poster(target, "1")
    poster(small, "5")


def home(tmp, source):
    target = tmp / "film.mp4"
    ff("-i", source, "-vf", "scale=960:540:flags=lanczos", "-crf", "22", "-c:a", "copy",
       "-movflags", "+faststart", target)
    (HOME / "film.mp4").write_bytes(target.read_bytes())
    poster(HOME / "film.mp4", "14")
    name = tmp / "name.png"
    plate(name, label(360, 825, 194, "Muỗi", RED), 720, 900)
    run(["magick", name, master(tmp, 70, 610), "-geometry", "+55+10", "-composite",
         "-quality", "87", HOME / "name.webp"], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--site", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as folder:
        work = Path(folder)
        path = args.out / "film.mp4"
        film(work, path)
        if args.site:
            home(work, path)
            ask(work)
