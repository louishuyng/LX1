#!/usr/bin/env python3
"""Offline release gate. Run python3 site/check_media.py in a full checkout with ffprobe."""
import argparse
import json
import os
import re
import struct
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import build
from check import Look, check

# Keep identities rather than totals: adding a demo cannot hide a lost one.
UI = set("""install list files monitor clipboard notes improve ask google quick-links snippets
import calculator system-commands emoji look-and-sound settings updates shortcuts storage functions/first
extensions extensions/first examples/blood-rush examples/homebrew examples/ports translate""".split())
ART = set("""monitor open search clipboard notes calculator emoji improve ask snippets whats-new
extensions google quick-links import functions system-commands settings look-and-sound
translate resize shortcuts background storage system-controls notes-undo""".split())


class Players(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.sources = []
        self.video = False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        if tag == "video":
            self.video = True
        if self.video and tag in ("video", "source"):
            src = dict(attrs).get("src")
            if src:
                self.sources.append(unquote(urlsplit(src).path))

    def handle_endtag(self, tag):
        if tag == "video":
            self.video = False


def probe(path, sound=False):
    # Read a local MP4 only, never playlists, URLs or external data references.
    result = subprocess.run([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-f", "mov",
        "-show_entries", "stream=codec_type,duration", "-of", "csv=p=0", str(path)
    ], capture_output=True, text=True, timeout=15)
    streams = set()
    for row in result.stdout.splitlines():
        kind, _, duration = row.partition(",")
        if re.fullmatch(r"[0-9]+(?:[.][0-9]+)?", duration) and float(duration) > 0:
            streams.add(kind)
    return result.returncode == 0 and "video" in streams and (not sound or "audio" in streams)


def animation(data):
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP" or int.from_bytes(data[4:8], "little") + 8 != len(data):
        return False
    i, frames = 12, 0
    while i + 8 <= len(data):
        n = int.from_bytes(data[i + 4:i + 8], "little")
        if data[i:i + 4] == b"ANMF" and n > 16:
            frames += 1
        i += 8 + n + n % 2
    return i == len(data) and frames >= 2


def art_names(page):
    pattern = re.compile(r"docs/media/clip-(.+?)(?:-still)?\.webp")
    return {m[1] for src in page.loads if (m := pattern.fullmatch(src))}


def baseline(revision):
    if not revision:
        return UI, ART, set()
    if not re.fullmatch(r"[a-fA-F0-9]{40}", revision):
        raise ValueError("--base needs a full commit SHA")

    def git(*args):
        return subprocess.check_output(["git", "-C", build.ROOT, *args], text=True,
                                       env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))

    groups = json.loads(git("show", revision + ":site/pages.json"))["groups"]
    clips = {p["at"][6:-1] for g in groups for p in g["pages"]
             if p["at"].startswith("/docs/") and p.get("clip")}
    files = git("ls-tree", "-r", "--name-only", revision, "extensions").splitlines()
    store = {p.split("/")[1] for p in files if re.fullmatch(r"extensions/[a-z0-9-]+/muoi.json", p)}
    return UI | clips, ART | art_names(Look(git("show", revision + ":README.md"))), store


def gallery():
    return build.read("art/readme/gallery.md").replace("../../docs/media/", "docs/media/")


def readme(root, text, required, film="docs/media/muoi-film.mp4"):
    page = Look(text)
    links = page.links + page.loads + re.findall(r"\]\(([^)\s]+)", text)
    for url in sorted(set(links)):
        part = urlsplit(url)
        if part.scheme in ("https", "http", "mailto"):
            continue
        path = root / (unquote(part.path) or "README.md")
        if part.scheme or part.netloc or path.resolve() != path or not path.exists():
            yield "broken README link: " + url
        elif part.fragment and path.suffix == ".md":
            heads = build.File(str(path.relative_to(root))).heads
            if unquote(part.fragment) not in {h[3] for h in heads}:
                yield "broken README anchor: " + url

    if film not in page.links or not probe(root / film, sound=True):
        yield "README needs linked film with sound: " + film
    for name in sorted(required | art_names(page)):
        base = "docs/media/clip-" + name
        motion, still = base + ".webp", base + "-still.webp"
        if motion not in page.loads or still not in page.loads:
            yield "README needs linked animation and still: " + name
            continue
        try:
            if not animation(build.read(motion, raw=True)):
                yield "README not animated: " + motion
            body = build.read(still, raw=True)
            build.size(body, still)
            if animation(body):
                yield "README still moves: " + still
        except (build.Stop, struct.error) as error:
            yield "README %s: %s" % (name, error)


def docs(pages, required):
    for slug in sorted(required - pages.keys()):
        yield "missing UI page: /docs/" + slug + "/"
    for slug, clip in sorted(pages.items()):
        if clip is None:
            if slug in required:
                yield "missing docs video: /docs/" + slug + "/"
            continue
        if not (isinstance(clip, list) and len(clip) == 2 and all(isinstance(x, str) and x.strip() for x in clip)
                and re.fullmatch(r"[a-z0-9-]+", clip[0])):
            yield "invalid clip or caption: " + slug
            continue
        for suffix in ("", "-s"):
            for ext in (".mp4", ".webp"):
                path = "site/clips/" + clip[0] + suffix + ext
                try:
                    body = build.read(path, raw=True)
                    if ext == ".webp":
                        build.size(body, path)
                    elif not body:
                        yield "empty video: " + path
                except (build.Stop, struct.error) as error:
                    yield "%s: %s" % (path, error)


def published(out, route, clip=None):
    text = (out / route.strip("/") / "index.html").read_text(encoding="utf-8")
    sources = set(Players(text).sources)
    if not sources:
        yield "missing published video: " + route
        return
    if clip:
        for suffix in ("", "-s"):
            wanted = "/assets/clips/" + clip + suffix + ".mp4"
            if wanted not in sources:
                yield route + " missing source: " + wanted
    for src in sorted(sources):
        file = out / src.lstrip("/")
        if not src.startswith("/") or file.resolve() != file or not file.is_file() or not probe(file):
            yield route + " invalid local video: " + src


def audit(out, revision):
    root = Path(build.ROOT)
    ui, art, store = baseline(revision)
    yield from readme(root, gallery(), art)
    text = build.read("README.md")
    yield from readme(root, text, set(), "site/clips/open.mp4")
    loads = Look(text).loads
    for suffix in ("", "-s"):
        base = "docs/media/readme-app" + suffix
        for ending, moving in ((".webp", True), ("-still.webp", False)):
            path = base + ending
            if path not in loads or animation(build.read(path, raw=True)) != moving:
                yield "missing or incorrect launcher preview: " + path
    site = build.Site("https://example.org", str(out))
    registry = build.Docs(site)
    for at in sorted(registry.waiting):
        yield "withheld page: " + at
    pages = {p.at[6:-1]: p.clip for p in registry.pages if p.at.startswith("/docs/")}
    yield from docs(pages, ui)
    site.build()
    wrong, _ = check(str(out), site.address)
    yield from wrong
    for page in site.docs.pages:
        if page.clip:
            yield from published(out, page.at, page.clip[0])
    for name in sorted(store - site.store.at.keys() - set(site.store.withdrawn)):
        yield "missing Store listing: " + name
    for name in sorted(site.store.at):
        clip = pages.get("examples/" + name)
        route = "/store/" + name + "/"
        issues = list(published(out, route, clip[0] if clip else None))
        if not issues and not clip:
            yield "no matching example video for Store: " + route
        yield from issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="also require clips and art from this local commit SHA")
    args = parser.parse_args()
    errors = 0
    try:
        with tempfile.TemporaryDirectory() as folder:
            for issue in audit(Path(folder).resolve(), args.base):
                print("FAIL", issue)
                errors += 1
    except (build.Stop, OSError, ValueError, struct.error, subprocess.SubprocessError) as error:
        print("INCOMPLETE", error, file=sys.stderr)
        return 2
    print("Media release gate: %d issue(s)" % errors)
    return int(errors != 0)


if __name__ == "__main__":
    sys.exit(main())
