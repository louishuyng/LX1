#!/bin/bash
# make.sh <out>   Draws the moving hero, its still, the narrow one for phones, the social picture and the dividers. About five minutes. The corners are round and see-through, so the pictures sit on a white page and on a dark one.
set -e; here=$(cd "$(dirname "$0")" && pwd); out=${1:?an output folder is needed}; mkdir -p "$out"; t=$(mktemp -d)
round() { local w=$(magick identify -format %w "$1") h=$(magick identify -format %h "$1") r; r=$((w * $3 / 1000)); magick "$1" \( -size ${w}x${h} xc:black -fill white -draw "roundrectangle 0,0 $((w-1)),$((h-1)) $r,$r" \) -alpha off -compose CopyOpacity -composite "$2"; }
"$here/draw.sh" hero 2560 960 40 "$t/hero.png" 0; magick "$t/hero.png" -filter Lanczos -resize 1920x "$t/hero2.png"; round "$t/hero2.png" "$t/hero3.png" 10; cwebp -quiet -q 88 -m 6 "$t/hero3.png" -o "$out/hero-still.webp"
"$here/draw.sh" narrow 1600 1280 40 "$t/narrow.png" 0; magick "$t/narrow.png" -filter Lanczos -resize 1200x "$t/narrow2.png"; round "$t/narrow2.png" "$t/narrow3.png" 22; cwebp -quiet -q 86 -m 6 "$t/narrow3.png" -o "$out/hero-narrow.webp"
"$here/draw.sh" social 2560 1280 40 "$t/social.png" 0; magick "$t/social.png" -filter Lanczos -resize 1280x640 -strip "$out/social.png"
python3 "$here/divider.py" "$out"
"$here/draw.sh" hero 1600 600 16 "$t/f%.png" $(seq -f %.2f 0 0.02 4.985) > /dev/null
magick -size 1280x480 xc:black -fill white -draw "roundrectangle 0,0 1279,479 12,12" "$t/mask.png"
ls "$t"/f?.??.png | xargs -P 6 -I{} magick {} -filter Lanczos -resize 1280x480 "$t/mask.png" -alpha off -compose CopyOpacity -composite {}
# Whole frames come back every 5 to 8 frames, or the rising red gets specks.
img2webp -loop 0 -kmin 5 -kmax 8 -lossy -q 55 -m 4 -d 20 "$t"/f?.??.png -o "$out/hero.webp"
rm -r "$t"; ls -l "$out"
