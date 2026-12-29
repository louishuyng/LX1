#!/bin/bash
# media.sh WORK OUT   Package the film and the matching silent README preview.
set -eu
film=${1:?the film folder is needed}/film.mp4
out=${2:?an output folder is needed}
mkdir -p "$out"
t=$(mktemp -d)
trap 'rm -r "$t"' EXIT

ffmpeg -nostdin -v error -ss 5 -i "$film" -t 5 -vf 'fps=12,scale=800:-2:flags=lanczos' "$t/%04d.png"
img2webp -loop 0 -kmin 9 -kmax 16 -lossy -q 72 -m 4 -d 83 "$t"/*.png -o "$out/muoi-teaser.webp"
cwebp -quiet -q 90 -m 6 "$t/0048.png" -o "$out/muoi-teaser-still.webp"
cp "$film" "$out/muoi-film.mp4"
