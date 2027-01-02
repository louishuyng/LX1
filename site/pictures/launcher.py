#!/usr/bin/env python3
"""Puts the real pictures of the launcher on the home page.

    python3 site/pictures/launcher.py FOLDER

FOLDER holds launcher-dark.png, launcher-light.png and launcher-glass.png, or only those that are new: photographs of the
launcher on a Retina screen, 1824 × 1504, with the same words typed. Each one is cut to the window and written to
site/home/media/. Nothing else has to change. It needs cwebp."""
import os
import struct
import subprocess
import sys

MEDIA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "home", "media")
LOOKS = ("dark", "light", "glass")
TAKEN = (1824, 1504)
WINDOW = (140, 140, 1544, 1240)  # left, top, width, height


def size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit("stopped  %s is not a PNG" % path)
    return struct.unpack(">II", head[16:])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    found = {look: path for look in LOOKS if os.path.isfile(path := os.path.join(sys.argv[1], "launcher-%s.png" % look))}
    if not found:
        sys.exit("stopped  %s has no launcher-dark.png, launcher-light.png or launcher-glass.png" % sys.argv[1])
    # Every picture is looked at before the first one is written, so that the page never gets half of a set.
    for path in found.values():
        if size(path) != TAKEN:
            sys.exit("stopped  %s is %d × %d, and has to be %d × %d" % ((path,) + size(path) + TAKEN))
    for look, path in found.items():
        to = os.path.join(MEDIA, "launcher-%s.webp" % look)
        subprocess.run(["cwebp", "-quiet", "-q", "95", "-sharp_yuv", "-m", "6", "-crop", *map(str, WINDOW), path, "-o", to], check=True)
        print("written  %s  %d KB" % (os.path.relpath(to), os.path.getsize(to) // 1024))


if __name__ == "__main__":
    main()
