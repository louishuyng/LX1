#!/bin/bash
# loop.sh <clip.mp4> <out.webp> <start seconds> [quality] [still seconds]   A README loop with round corners that begins on a full picture, not on black. The film's loops close, so any frame can be the first. Also writes the still for people who turned motion off.
set -e; t=$(mktemp -d); mkdir $t/r; ffmpeg -v error -y -i "$1" "$t/%04d.png"; read -r w h < <(magick identify -format '%w %h\n' $t/0001.png)
magick -size ${w}x$h xc:black -fill white -draw "roundrectangle 0,0 $((w-1)),$((h-1)) 12,12" $t/mask.pgm; n=$(ls $t/*.png | wc -l); s=$(awk "BEGIN{printf \"%d\",$3*30}")
for i in $(seq 0 $((n-1))); do magick "$t/$(printf %04d $(((i+s)%n+1))).png" $t/mask.pgm -alpha off -compose CopyOpacity -composite "$t/r/$(printf %04d $i).png"; done
img2webp -loop 0 -kmin 9 -kmax 16 -lossy -q "${4:-56}" -m 4 -d 33 $t/r/*.png -o "$2" >/dev/null; k=$(awk -v s="${5:-0}" 'BEGIN{printf "%04d", s*30}'); cwebp -quiet -q 86 -m 6 "$t/r/$k.png" -o "${2%.webp}-still.webp"; rm -r $t; ls -l "$2" | awk '{print $5,$9}'
