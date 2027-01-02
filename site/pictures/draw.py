"""Draw the pictures and films of the docs and the changelog with this checkout's app, without a window.

    python3 site/pictures/draw.py                    all that is new or whose source changed
    python3 site/pictures/draw.py notes release      only these
    python3 site/pictures/draw.py --list             what is left, without drawing
    python3 site/pictures/draw.py --check            only check the types of all scripts, without drawing
    python3 site/pictures/draw.py --sheet            one page with everything that is drawn, to look through

All scripts are compiled into one program, because the compiler takes most of the time. Each script counts as drawn when it
passed and all its files are there. Start it again after a stop or a failure, and it draws what is left.
"""

import argparse
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rail_export

ROOT = Path(__file__).resolve().parents[2]
PICTURES = ROOT / "site/pictures"

# What each script draws: its pictures in docs/media/steps/, unless a name has a folder, then its films in site/clips/.
# This is the only list. Each name has a version for phones, which ends in -s.
FEATURES = {
    "clipboard": (["clipboard-start", "clipboard-list", "clipboard-search", "clipboard-access", "clipboard-images", "clipboard-menu"], ["clipboard"]),
    "open": (["list-find", "list-actions"], ["open"]),
    "search": (["files-results", "files-filters"], ["search"]),
    "monitor": (["monitor-list", "monitor-confirm"], ["monitor"]),
    "notes": (["notes-list", "notes-write"], ["notes"]),
    "import": (["import-kind", "import-review"], ["import"]),
    "quick-links": (["quick-links-form", "quick-links-saved"], ["quick-links"]),
    "calculator": (["calculator-sum", "calculator-convert"], ["calculator"]),
    "emoji-still": (["emoji-search"], []),
    "emoji-demo": ([], ["emoji"]),
    "google": (["google-query"], []),
    "tabs": (["release-1-6-0-tabs"], []),
    "storage": (["storage-map", "storage-inside", "storage-review"], ["storage"]),
    "small-storage": (["site/art/small-storage"], []),
    "uninstall": (["uninstall-confirm", "uninstall-delete"], []),
    "system-commands": (["system-commands-trash", "system-commands-confirm"], []),
    "system-controls": (["system-controls-list", "system-controls-page", "system-controls-wifi", "system-controls-menu", "system-controls-password",
                         "system-controls-audio", "system-controls-awake", "system-controls-settings"], []),
    "permission-dock": (["permission-location", "permission-automation", "permission-full-disk"], []),
    "settings": (["settings-index", "settings-shortcuts", "updates-check", "release-1-6-0-sound"], []),
    "functions-still": (["make-your-own-choose", "function-make", "function-find"], []),
    "extension-reference": (["extension-list", "extension-page", "extension-form", "extension-type"], []),
    "functions-pages": (["function-made", "function-answer", "function-output"], []),
    "extension-hello": (["extension-hello-trust", "extension-hello-page"], []),
    "extension-examples": (["blood-rush-result", "homebrew-list", "ports-confirm"], []),
    "extension-find": (["extension-find"], []),
    "extensions-demo": ([], ["extensions"]),
    "extension-films": ([], ["case-converter", "color-picker", "git-worktrees", "json-tools", "qr-code", "time-zones", "unix-time"]),
    "extension-first": ([], ["extension-first"]),
    "first-function": ([], ["first-function"]),
    "ask-still": (["ask-answer", "release-1-6-0-code"], []),
    "notes-templates": (["release-1-6-0-notes-templates", "release-1-6-0-notes-templates-list", "release-1-6-0-notes-actions",
                         "release-1-6-0-note-title", "release-1-6-0-note-media", "release-1-6-0-notes-input"], []),
    "notes-float": (["notes-float"], []),
    "release": (["release-1-4-1-files", "release-1-4-1-functions", "release-1-4-1-empty", "release-1-4-1-update", "release-1-5-0-background",
                 "release-1-5-0-background-list", "release-1-5-0-mask", "release-1-5-0-cut-short", "release-1-5-1-empty", "release-1-5-1-checking",
                 "release-1-6-0-notify", "release-1-6-0-notify-refused", "release-1-6-0-notify-step", "release-1-6-0-signs"], []),
    "release-waits": (["release-1-6-0-waits", "release-1-6-0-uninstall", "release-1-6-0-result", "release-1-6-0-cleanup"], []),
    "release-marks": (["release-1-6-0-improve", "release-1-6-0-improve-changes", "release-1-6-0-monitor", "release-1-6-0-note-pictures",
                       "release-1-6-0-small-signs"], []),
    "release-lists": (["release-1-6-0-devices", "release-1-6-0-networks", "release-1-6-0-templates"], []),
    "series": (["release-1-6-0-series"], []),
    "release-fixes": (["release-1-6-0-page-scroll", "release-1-6-0-link-scroll", "release-1-6-0-translate-empty", "release-1-6-0-settings-return"], []),
    "release-badge": (["release-1-6-0-search-badge", "release-1-6-0-function-badge"], []),
    "pages": (["release-1-6-0-news", "release-1-6-0-extension-page", "release-1-6-0-translate-letters", "release-1-6-0-translate-missing",
               "release-1-6-0-uninstall-sizes", "release-1-6-0-restart", "release-1-6-0-version", "release-1-6-0-extensions-none",
               "release-1-6-0-store-strip", "release-1-6-0-version-sign"], []),
    "release-extensions": (["release-1-6-0-color-picker", "release-1-6-0-qr-code", "release-1-6-0-case-converter", "release-1-6-0-json-tools",
                            "release-1-6-0-unix-time", "release-1-6-0-time-zones", "release-1-6-0-git-worktrees",
                            "release-1-6-0-extension-settings", "release-1-6-0-memory-limit"], []),
    "brand": (["release-1-6-0-look", "release-1-6-0-themes", "release-1-6-0-theme-editor", "release-1-6-0-situation",
               "release-1-6-0-situation-empty", "release-1-6-0-opening"], []),
    "store": (["store-window", "store-filters"], []),
    "theme-film": ([], ["themes"]),
    "calm": (["release-1-6-0-calm", "release-1-6-0-cards"], []),
    "snippets-still": (["snippets-form", "snippets-find"], []),
    "vim": (["notes-vim"], ["notes-vim"]),
    "setup-guide": (["look-step-1", "look-step-4", "look-step-5", "look-step-6", "fieldnote"], []),
    "scenes0": (["intro-window", "version-now"], ["install", "look-and-sound", "settings", "shortcuts", "troubleshooting", "updates"]),
    "scenes1": ([], ["extensions-try", "homebrew", "ports", "reference-form", "reference-list", "reference-page", "reference-requests", "reference-type"]),
    "scenes2": ([], ["functions", "functions-answers", "functions-keys", "functions-raycast-script-commands", "functions-troubleshooting", "skills"]),
    "scenes3": (["improve-review"], ["ask", "google", "improve", "system-commands", "translate"]),
    "scenes4": (["look-compact", "look-large-icons", "look-mascot", "look-native", "look-size", "look-style"], ["snippets"]),
}
# A picture that is one frame of a film of the same script: the film, and the frame.
FRAMES = {"intro-window": ("install", 239), "improve-review": ("improve", -1), "notes-vim": ("notes-vim", 280), "version-now": ("updates", 0)}
# The still of a film is its last frame, unless it is this one. A film that ends with a smaller window shows its larger one,
# so that the still starts on the line of the words.
STILLS = {"install": 239, "look-and-sound": 161, "snippets": 113}
# A script with films leaves that much at most while it runs. See “Draw the pictures again” in CONTRIBUTING.md.
ROOM = 12_000_000_000


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def sunset(path, hills=False):
    # Invented image data, never a photograph from the user's Mac.
    w, h = 1600, 1000
    rows = []
    for y in range(h):
        start, end, part = ((240, 105, 98), (135, 55, 135), y) if y < 500 else ((135, 55, 135), (35, 60, 92), y - 500)
        pixel = bytes((start[i] * (500 - part) + end[i] * part) // 500 for i in range(3))
        rows.append(b"\x00" + pixel * w)

    if hills:
        for y in range(185, 485):
            span = int(math.sqrt(150**2 - (335 - y)**2))
            row = bytearray(rows[y])
            row[1 + 3 * (1070 - span):1 + 3 * (1070 + span)] = bytes((255, 230, 170)) * (2 * span)
            rows[y] = bytes(row)
        for i, colour in enumerate(((118, 58, 108), (74, 43, 89), (38, 32, 65))):
            ridge = [int(480 + 145*i + 104*math.sin(x/233 + i*2) + 36*math.cos(x/89) + 6*math.sin(x/7)) for x in range(w)]
            for y in range(min(ridge), h):
                row = bytearray(rows[y])
                for x, top in enumerate(ridge):
                    if top <= y:
                        row[1 + 3*x:4 + 3*x] = bytes(colour)
                rows[y] = bytes(row)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))


def require_build_slot(waits=False):
    """`waits`: a command in front of each build waits for its turn, so other builds are no reason to stop."""
    if Path("/private/tmp/lx1-filming").exists():
        raise SystemExit("Filming is active; no build started.")
    if Path("/private/tmp/muoi-mac-busy").exists():
        raise SystemExit("The Mac is reserved; no build started.")
    if shutil.disk_usage(tempfile.gettempdir()).free < ROOM:
        raise SystemExit("Less than %d GB free; no build started." % (ROOM // 10**9))
    if waits:
        return
    processes = subprocess.run(["pgrep", "-fl", "blood (test|build)"], text=True, capture_output=True).stdout.splitlines()
    if len([line for line in processes if "/blood test " in line or "/blood build " in line]) >= 2:
        raise SystemExit("Two Blood builds are active; no build started.")


# ---- What is left to draw

def old_only():
    """The pictures that only an older release in the changelog shows. Nobody draws them again."""
    parts = re.split(r"^## ", read(ROOT / "CHANGELOG.md"), flags=re.M)
    today = parts[:2] + [read(ROOT / name) for name in ("README.md", "art/readme/gallery.md", "site/pages.json", "site/start.md", "site/home/index.html")]
    today += [read(path) for path in sorted((ROOT / "docs").rglob("*.md"))]

    def shown(text):
        return set(re.findall(r"media/steps/([\w-]+)\.webp", text))
    return shown("".join(parts[2:])) - shown("".join(today))


def target(name, suffix, kind="webp"):
    return f"{name}{suffix}.{kind}" if "/" in name else f"docs/media/steps/{name}{suffix}.{kind}"


def outputs(feature, skip):
    """The files of a script, without the pictures in `skip`."""
    stills, films = FEATURES[feature]
    return [target(name, suffix) for name in stills if name not in skip for suffix in ("", "-s")] + [
        target("site/clips/" + film, suffix, kind) for film in films for suffix in ("", "-s") for kind in ("mp4", "webp")]


def scripts(feature):
    """The scripts to compile for a feature, by name: its own, the stage, and those whose functions they call."""
    texts = {path.stem: path.read_text() for path in PICTURES.glob("*.blood")}
    makers = {name: stem for stem, text in texts.items() for name in re.findall(r"^(?:fn|struct|const) (\w+)", text, re.M)}
    wanted, left = {}, ["release" if feature == "release-fixes" else feature, "stage"]
    while left:
        stem = left.pop()
        if stem not in wanted:
            wanted[stem] = texts[stem]
            left += {makers[word] for word in re.findall(r"\w+", texts[stem]) if word in makers}
    return wanted


def helpers(feature):
    """The files beside the scripts that these scripts name: a program to run, or data to show."""
    text = "".join(scripts(feature).values())
    return sorted(path for kind in ("*.rb", "*.json") for path in PICTURES.glob(kind) if path.name != "drawn.json" and path.name in text)


def sources(feature):
    """What the app is drawn from: its source, and the sounds and the extensions when the scripts use them."""
    folders = ["src"] + ["app/sounds"] * bool(FEATURES[feature][1])
    if any('"extensions/' in text for text in scripts(feature).values()):
        folders.append("extensions")
    files = [ROOT / name for name in ("package.blood", "package.lock", "app/LX1Paper.m", "app/LX1Paste.h")]
    return files + sorted(path for folder in folders for path in (ROOT / folder).rglob("*") if path.is_file() and path.name != ".DS_Store")


def drawn_from(feature, known=None):
    """The hash of the scripts and that of the app. `known`: keeps the hashes of the files, to ask for many scripts at once."""
    known = {} if known is None else known
    def whole(parts):
        return hashlib.sha256("".join(f"{name}\0{part}\n" for name, part in parts).encode()).hexdigest()
    for path in sources(feature):
        if path not in known:
            known[path] = digest(path)
    texts = dict(scripts(feature), **{path.name: path.read_text() for path in helpers(feature)})
    return {"script": whole(sorted((name, hashlib.sha256(text.encode()).hexdigest()) for name, text in texts.items())),
            "app": whole((str(path.relative_to(ROOT)), known[path]) for path in sources(feature))}


def load(out):
    """The list of what is drawn: each file by its SHA-256, and for each script what it was drawn from."""
    return {"drawn_from": {}, "pictures": {}} | json.loads(read(out / "site/pictures/drawn.json") or "{}")


def why_left(feature, out, skip, known=None):
    """Why a script has to draw, or None when its files are there and nothing changed since."""
    wanted = outputs(feature, skip)
    manifest = load(out)
    if not wanted:
        return None
    before, now = manifest["drawn_from"].get(feature), drawn_from(feature, known)
    if not before:
        return "not drawn yet"
    for part, why in (("script", "the script changed"), ("app", "the app changed")):
        if before[part] != now[part]:
            return why
    old = {line.split("  ")[0] for line in read(out / "site/redraw.txt").splitlines()}
    for name in wanted:
        if (out / name).is_file() and digest(out / name) in old:
            return name + " waits in site/redraw.txt"
        if not (out / name).is_file() or digest(out / name) != manifest["pictures"].get(name):
            return name + " is not the one it drew"
    return None


# ---- One script

def frame(raw, name, n):
    """The pixels of a frame as BGRA, and its size. The script writes the width in the first two bytes."""
    data = (raw / f"{name}-{n}.bgra").read_bytes()
    wide = data[0] + 256 * data[1]
    high, rest = divmod(len(data) - 2, 4 * wide) if wide else (0, 1)
    if rest or not high:
        raise ValueError(f"{name}-{n} is {len(data)} bytes and no picture {wide} wide")
    return memoryview(data)[2:], (wide, high)


def centred(data, size, whole):
    """A smaller window stands in the middle of a film that shows a larger one too."""
    if size == whole:
        return data
    (w, h), (wide, high) = size, whole
    out = bytearray(4 * wide * high)
    for y in range(h):
        at = 4 * (((high - h) // 2 + y) * wide + (wide - w) // 2)
        out[at:at + 4 * w] = data[4 * w * y:4 * w * (y + 1)]
    return bytes(out)


def still(data, size, to):
    png = to.with_suffix(".png")
    run = subprocess.run
    run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "%dx%d" % size, "-i", "-", "-vf",
         rail_export.PREMULTIPLIED + ",unpremultiply=inplace=1", "-pix_fmt", "rgba", "-frames:v", "1", str(png)], input=data, check=True)
    run(["cwebp", "-quiet", "-q", "86", "-m", "6", "-exact", str(png), "-o", str(to)], check=True)
    png.unlink()


def finished(raw, name):
    """A script writes the list of the frames after the last frame."""
    ids = read(raw / (name + ".txt"))
    return ids.endswith("\n") and all((raw / f"{name}-{n}.bgra").is_file() for n in set(ids.split()))


def export(raw, made, feature, name, suffix, skip):
    """Makes the files of one picture or film in `made` and deletes its frames."""
    stills, films = FEATURES[feature]
    ids = read(raw / (name + ".txt")).split()
    film = name.removesuffix("-s" if suffix else "").removesuffix("-demo") if "-demo" in name else None

    def put(path):
        path = made / path
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    if film in films:
        sizes = {n: frame(raw, name, n)[1] for n in set(ids)}
        whole = tuple(max(size[k] for size in sizes.values()) for k in (0, 1))

        def pixels(n):
            return centred(*frame(raw, name, n), whole)
        rail_export.movie(film, ids, pixels, whole, put(target("site/clips/" + film, suffix, "mp4")))
        put(target("site/clips/" + film, suffix, "wav")).unlink(missing_ok=True)
        still(pixels(ids[STILLS.get(film, -1)]), whole, put(target("site/clips/" + film, suffix)))
        for step, (source, at) in FRAMES.items():
            if source == film and step in stills and step not in skip:
                still(pixels(ids[at]), whole, put(target(step, suffix)))
    else:
        step = next(x for x in stills if x.rpartition("/")[2] + suffix == name)
        still(*frame(raw, name, ids[-1]), put(target(step, suffix)))
    for n in set(ids):
        (raw / f"{name}-{n}.bgra").unlink()


def prepare(features, raw, repo):
    """A copy of the app with the scripts of these features in it."""
    for path in sorted({path for feature in features for path in sources(feature)}):
        to = repo / path.relative_to(ROOT)
        to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, to)
    # Blood clears its shared cache by itself, also between two runs.
    if (ROOT / ".blood/pkgs").is_dir():
        shutil.copytree(ROOT / ".blood/pkgs", repo / ".blood/pkgs", symlinks=True)
    texts = {}
    for feature in features:
        texts |= scripts(feature)
        for path in helpers(feature):
            shutil.copyfile(path, raw / path.name)
    if "__IMAGE_BYTES__" in "".join(texts.values()):
        sunset(raw / "sunset.png")
        texts["clipboard"] = texts["clipboard"].replace("__IMAGE_BYTES__", str((raw / "sunset.png").stat().st_size))
    if any("hills.png" in text for text in texts.values()):
        sunset(raw / "hills.png", hills=True)
    for stem, text in texts.items():
        (repo / f"src/show_{stem}.blood").write_text(text.replace("__DRAW_OUTPUT__", str(raw)))


def test_name(feature):
    return "draw release fixes" if feature == "release-fixes" else f"draw {feature} pictures"


def passed(feature, said):
    """Whether every test of the script passed, by what `blood test` says under its name."""
    ends = re.findall(rf"^\S*\.{re.escape(test_name(feature))}.*\n +(\w+)", said, re.M)
    return bool(ends) and set(ends) == {"pass"}


def keep(feature, made, out, skip, came_from):
    """Puts the files of a script in their places and writes down what they were drawn from."""
    manifest, new = load(out), outputs(feature, skip)
    for name in new:
        (out / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(made / name, out / name)
        manifest["pictures"][name] = digest(out / name)
    manifest["drawn_from"][feature] = came_from
    (out / "site/pictures").mkdir(parents=True, exist_ok=True)
    (out / "site/pictures/drawn.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    waits = out / "site/redraw.txt"
    if waits.is_file():
        waits.write_text("".join(line for line in read(waits).splitlines(True) if line.rstrip("\n").split("  ")[-1] not in new), encoding="utf-8")


def draw(features, out, front, skip):
    """Compiles the scripts once, runs them, and makes each picture and film as soon as its frames are there. Gives why each failed one did."""
    log = out / "build/pictures/draw.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    left, came_from, began = {}, {}, time.monotonic()
    for feature in features:
        stills, films = FEATURES[feature]
        left[feature] = [(name.rpartition("/")[2] + suffix, suffix) for name in stills if name not in skip and name not in FRAMES for suffix in ("", "-s")]
        left[feature] += [(f"{film}-demo{suffix}", suffix) for film in films for suffix in ("", "-s")]
        came_from[feature] = drawn_from(feature)
    with tempfile.TemporaryDirectory(prefix="lx1-pictures-") as temp, log.open("w") as said:
        raw, made, repo = (Path(temp) / name for name in ("raw", "made", "repo"))
        raw.mkdir()
        prepare(features, raw, repo)
        wanted = [part for feature in features for part in ("-k", test_name(feature))]
        job = subprocess.Popen([*front, "nice", "-n", "12", shutil.which("blood") or "blood", "test", ".", *wanted, "--show-output", "--timeout", "1800"],
                               cwd=repo, stdout=said, stderr=subprocess.STDOUT)
        try:
            while True:
                ended = job.poll() is not None
                for feature, names in left.items():
                    for name, suffix in [entry for entry in names if finished(raw, entry[0])]:
                        export(raw, made, feature, name, suffix, skip)
                        names.remove((name, suffix))
                for feature in [feature for feature, names in left.items() if not names and passed(feature, read(log))]:
                    keep(feature, made, out, skip, came_from[feature])
                    del left[feature]
                    print(f"{feature}: drawn after {time.monotonic() - began:.0f} s", flush=True)
                if ended:
                    break
                time.sleep(0.5)
        finally:
            if job.poll() is None:
                job.send_signal(signal.SIGINT)
                job.wait()
    return {feature: "the script did not draw " + ", ".join(name for name, _ in names[:4]) + " …" * (len(names) > 4) if names else "its test did not pass" for feature, names in left.items()}


def check(features, front):
    """Whether the scripts still fit the app. Without it, a renamed function shows only on the day somebody draws."""
    with tempfile.TemporaryDirectory(prefix="lx1-pictures-") as temp:
        raw, repo = Path(temp) / "raw", Path(temp) / "repo"
        raw.mkdir()
        prepare(features, raw, repo)
        return subprocess.run([*front, shutil.which("blood") or "blood", "check", "--all-errors", "."], cwd=repo).returncode


def sheet(out, features, skip):
    """One page with all pictures and the stills of the films, each with its name. A film plays when you open it."""
    rows = []
    for feature in features:
        cells = []
        for name in outputs(feature, skip):
            if name.endswith(".webp") and (out / name).is_file():
                film = name.replace(".webp", ".mp4")
                link = html.escape(os.path.relpath(out / (film if film in outputs(feature, skip) else name), out / "build/pictures"))
                picture = html.escape(os.path.relpath(out / name, out / "build/pictures"))
                cells.append(f'<figure><a href="{link}"><img src="{picture}" loading="lazy" alt=""></a><figcaption>{html.escape(name)}{" ▶" if link != picture else ""}</figcaption></figure>')
        if cells:
            rows.append(f"<h2>{feature}</h2><div>{''.join(cells)}</div>")
    page = out / "build/pictures/sheet.html"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text('<!doctype html><meta charset="utf-8"><title>LX1 pictures</title><style>body{margin:24px;background:#111113;color:#f5f5f7;font:13px system-ui}'
                    "div{display:flex;flex-wrap:wrap;gap:20px;align-items:end}figure{margin:0;width:300px}img{width:100%}figcaption{overflow-wrap:anywhere}</style>"
                    + "".join(rows), encoding="utf-8")
    return page


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("names", nargs="*", metavar="name", help="the scripts to draw, without an ending; all when there is none")
    ask.add_argument("--list", action="store_true", help="say what is left and draw nothing")
    ask.add_argument("--check", action="store_true", help="check the types of the scripts against the app, and draw nothing")
    ask.add_argument("--sheet", action="store_true", help="make the page with everything that is drawn, and draw nothing")
    ask.add_argument("--out", type=Path, default=ROOT, help="write the files and the list of what is done below this folder, not in the repository")
    ask.add_argument("--with", default=os.environ.get("DRAW_WITH", ""), metavar="COMMAND",
                     help="a command to put before each compile and run, for example one that waits for a lock. DRAW_WITH does the same")
    args = ask.parse_args()
    # A shell starts a background command with SIGINT ignored, and what waits for a lock would then never end.
    for stop in (signal.SIGINT, signal.SIGTERM):
        signal.signal(stop, signal.default_int_handler)
    unknown = [name for name in args.names if name not in FEATURES]
    if unknown:
        raise SystemExit("There is no script %s. Choose from: %s" % (", ".join(unknown), ", ".join(FEATURES)))
    features, out, skip = args.names or list(FEATURES), args.out.resolve(), old_only()
    if args.sheet:
        print(sheet(out, features, skip))
        return
    if args.check:
        raise SystemExit(check(features, shlex.split(vars(args)["with"])))
    left, known = {}, {}
    for feature in features:
        why = why_left(feature, out, skip, known)
        if why:
            left[feature] = why
    for feature, why in left.items():
        print(f"{feature}: {why}, {len(outputs(feature, skip))} files")
    print(f"{len(left)} of {len(features)} scripts left", flush=True)
    if args.list:
        return
    if not left:
        return
    front = shlex.split(vars(args)["with"])
    require_build_slot(bool(front))
    failed = draw(list(left), out, front, skip)
    if failed:
        log = out / "build/pictures/draw.log"
        print("\n" + "".join(log.read_text().splitlines(True)[-25:]))
        for feature, why in failed.items():
            print(f"{feature}: FAILED, {why}")
        raise SystemExit("%d of %d scripts failed: %s\nAll that Blood said: %s" % (len(failed), len(left), ", ".join(failed), log))


if __name__ == "__main__":
    main()
