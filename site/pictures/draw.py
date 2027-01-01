"""Draw the pinned scenarios with this checkout's UI: python3 site/pictures/draw.py [feature]."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

ROOT = Path(__file__).resolve().parents[2]
PICTURES = ROOT / "site/pictures"
VERSION = "v1.1.1"
RELEASE = "2bd10b1d3bcb5e416136af9be091db8af341ddeb"
FEATURES = {
    "clipboard": (tuple("clipboard-" + step for step in ("start", "list", "search", "access", "images", "menu")), "clipboard-demo", "clipboard"),
    "open": (("list-find", "list-actions"), "open-demo", "open"),
    "search": (("files-results", "files-filters"), "search-demo", "search"),
    "monitor": (("monitor-list", "monitor-confirm"), "monitor-demo", "monitor"),
    "notes": (("notes-list", "notes-write"), "notes-demo", "notes"),
    "import": (("import-kind", "import-review"), "import-demo", "import"),
    "quick-links": (("quick-links-form", "quick-links-saved"), "quick-links-demo", "quick-links"),
    "calculator": (("calculator-sum", "calculator-convert"), "calculator-demo", "calculator"),
    "emoji-still": (("emoji-search",), None, None),
    "emoji-demo": ((), "emoji-demo", "emoji"),
    "google": (("google-query",), None, None),
    "storage": (("storage-map", "storage-inside", "storage-review"), "storage-demo", "storage"),
    "uninstall": (("uninstall-confirm", "uninstall-delete"), None, None),
    "system-commands": (("system-commands-trash", "system-commands-confirm"), None, None),
    "system-controls": (tuple("system-controls-" + step for step in ("list", "page", "wifi", "menu", "password", "audio", "awake", "settings")), None, None),
    "permission-dock": (tuple("permission-" + token for token in ("location", "automation", "full-disk")), None, None),
    "settings": (("settings-index", "settings-shortcuts", "updates-check"), None, None),
    "functions-still": (("make-your-own-choose", "function-make", "function-find"), None, None),
    "extension-reference": (("extension-list", "extension-page", "extension-form", "extension-type"), None, None),
    "functions-pages": (("function-made", "function-answer", "function-output"), None, None),
    "extension-hello": (("extension-hello-trust", "extension-hello-page"), None, None),
    "extension-examples": (("blood-rush-result", "homebrew-list", "ports-confirm"), None, None),
    "extension-find": (("extension-find",), None, None),
    "extensions-demo": ((), "extensions-demo", "extensions"),
    "extension-first": ((), "extension-first-demo", "extension-first"),
    "first-function": ((), "first-function-demo", "first-function"),
    "ask-still": (("ask-answer",), None, None),
    "notes-float": (("notes-float",), None, None),
    "release": (tuple("release-1-4-1-" + part for part in ("files", "functions", "empty", "update")) + ("release-1-5-0-background", "release-1-5-0-background-list", "release-1-5-0-mask", "release-1-5-0-cut-short", "release-1-5-1-empty", "release-1-5-1-checking"), None, None),
    "logos": (("release-1-5-1-logos",), None, None),
    "snippets-still": (("snippets-form", "snippets-find"), None, None),
}


def run(args, **kwargs):
    return subprocess.run([str(arg) for arg in args], check=True, **kwargs)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sunset(path):
    # Invented image data, never a photograph from the user's Mac.
    w, h = 1600, 1000
    rows = []
    for y in range(h):
        start, end, part = ((240, 105, 98), (135, 55, 135), y) if y < 500 else ((135, 55, 135), (35, 60, 92), y - 500)
        pixel = bytes((start[i] * (500 - part) + end[i] * part) // 500 for i in range(3))
        rows.append(b"\x00" + pixel * w)

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))


def require_build_slot():
    if Path("/private/tmp/muoi-filming").exists():
        raise SystemExit("Filming is active; no build started.")
    if Path("/private/tmp/muoi-mac-busy").exists():
        raise SystemExit("The Mac is reserved; no build started.")
    if shutil.disk_usage("/private/tmp").free < 36_000_000_000:
        raise SystemExit("Less than 36 GB free; no build started.")
    processes = subprocess.run(["pgrep", "-fl", "blood (test|build)"], text=True, capture_output=True).stdout.splitlines()
    builds = [line for line in processes if "/blood test " in line or "/blood build " in line]
    if len(builds) >= 2:
        raise SystemExit("Two Blood builds are active; no build started.")


def render(raw, name, out, *, video=False):
    frames = (raw / (name + ".txt")).read_text().splitlines()
    if not frames:
        raise ValueError("No frames for " + name)
    size = "724x584" if name in ("notes-float", "notes-float-s") else "1024x944" if name.endswith("-s") else "1264x1024"
    if name in ("system-controls-settings", "system-controls-settings-s"):
        size = "1200x1458" if name.endswith("-s") else "1892x1492"
    if name.removesuffix("-s") in ("settings-index", "settings-shortcuts", "updates-check"):
        size = "1200x1320" if name.endswith("-s") else "1892x1440"
    if name.removesuffix("-s") == "release-1-5-1-logos":
        size = "1024x320" if name.endswith("-s") else "1264x380"
    get = lambda n: (raw / (name + "-" + n + ".bgra")).read_bytes()
    if name.startswith("permission-"):
        # A card is as high as its words need.
        wide = 920 if name.endswith("-s") else 1430
        size = f"{wide}x{len(get(frames[-1])) // 4 // wide}"
    png = raw / (name + ".png")
    source = ["-f", "rawvideo", "-pix_fmt", "bgra", "-s", size]
    still_filter = "unpremultiply=inplace=1"
    if name == "ask-answer":
        still_filter += ",crop=1200:200:32:142"
    elif name == "ask-answer-s":
        still_filter += ",crop=960:245:32:140"
    run(["ffmpeg", "-v", "error", "-y", *source, "-i", "-", "-vf", still_filter, "-pix_fmt", "rgba", "-frames:v", "1", png], input=get(frames[-1]))
    run(["cwebp", "-quiet", "-q", "86", "-m", "6", "-exact", png, "-o", out])
    if video:
        movie = raw / (name + ".mp4")
        colour = f"color=0x2a2831:s={size}:r=60[b];[b][0:v]overlay=alpha=premultiplied:format=rgb:shortest=1,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *source, "-r", "60", "-i", "-", "-filter_complex", colour, "-c:v", "libx264", "-preset", "veryslow", "-tune", "animation", "-crf", "27", "-movflags", "+faststart", str(movie)], stdin=subprocess.PIPE)
        try:
            last = None
            for n in frames:
                if n != last:
                    data = get(n)
                    last = n
                p.stdin.write(data)
            p.stdin.close()
            if p.wait():
                raise RuntimeError("ffmpeg failed")
        except BaseException:
            p.kill()
            p.wait()
            raise
        return movie


def main():
    features = sys.argv[1:] or ["clipboard"]
    if len(features) != 1 or features[0] not in FEATURES:
        raise SystemExit("Choose one feature: " + ", ".join(FEATURES))
    feature = features[0]
    stills, demo, clip = FEATURES[feature]
    require_build_slot()
    commit = run(["git", "rev-parse", VERSION + "^{commit}"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if commit != RELEASE:
        raise SystemExit("The v1.1.1 tag does not name the expected release.")
    manifest_path = PICTURES / "drawn.json"
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("source") != {"tag": VERSION, "commit": commit}:
        raise SystemExit("The recorded source is not the expected v1.1.1 release.")
    pictures = manifest.get("pictures")
    if not isinstance(pictures, dict) or not pictures:
        raise SystemExit("The manifest has no pinned pictures to preserve.")
    with tempfile.TemporaryDirectory(prefix="muoi-pictures-") as temp:
        raw = Path(temp)
        repo = raw / "repo"
        # The release pins the examples. Render with the same sources and artwork as the app.
        (repo / "src").mkdir(parents=True)
        (repo / "art/punk").mkdir(parents=True)
        run(["cp", "-R", ROOT / "src", ROOT / "package.blood", ROOT / "package.lock", repo])
        layers = [ROOT / f"art/punk/M{n}-{part}.svg" for n in range(66, 71) for part in ("body", "mask", "app")]
        run(["cp", *layers, repo / "art/punk"])
        if feature == "extensions-demo":
            shots = repo / "extensions/blood-rush/shots"
            shots.mkdir(parents=True)
            run(["git", "archive", commit, "extensions/blood-rush/shots/1.json", "-o", raw / "shots.tar"], cwd=ROOT)
            run(["tar", "-xf", raw / "shots.tar"], cwd=repo)
        stage = (PICTURES / "stage.blood").read_text().replace("__DRAW_OUTPUT__", str(raw))
        (repo / "src/show_stage.blood").write_text(stage)
        if feature == "system-controls":
            shutil.copyfile(PICTURES / "settings.blood", repo / "src/show_settings.blood")
        fixture = (PICTURES / (feature + ".blood")).read_text()
        if feature == "clipboard":
            sunset(raw / "sunset.png")
            fixture = fixture.replace("__IMAGE_BYTES__", str((raw / "sunset.png").stat().st_size))
        (repo / ("src/show_" + feature + ".blood")).write_text(fixture)
        require_build_slot()
        run(["nice", "-n", "12", shutil.which("blood") or "blood", "test", ".", "-k", "draw " + feature + " pictures", "--show-output"], cwd=repo)
        results = {}
        for step in stills:
            for suffix in ("", "-s"):
                name = step + suffix
                result = raw / (name + ".webp")
                render(raw, name, result)
                results[ROOT / "docs/media/steps" / (name + ".webp")] = result
        if demo:
            for suffix in ("", "-s"):
                name = demo + suffix
                poster = raw / (name + ".webp")
                movie = render(raw, name, poster, video=True)
                results[ROOT / "site/clips" / (clip + suffix + ".mp4")] = movie
                results[ROOT / "site/clips" / (clip + suffix + ".webp")] = poster
        changed = []
        for target, source in results.items():
            if not target.exists() or digest(target) != digest(source):
                changed.append(str(target.relative_to(ROOT)))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        pictures.update({str(p.relative_to(ROOT)): digest(p) for p in results})
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        print("Changed pictures:")
        print("\n".join(changed) if changed else "none")


if __name__ == "__main__":
    main()
