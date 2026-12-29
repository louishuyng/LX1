#!/bin/bash
# media.sh WORK OUT   Turns what ../film/draw.sh drew into WORK into the files of docs/media. It makes only the files whose show is there.
# The corners of the pictures are round and see-through, so they sit on a white page and on a dark one.
set -e; work=${1:?the folder of draw.sh is needed}; out=${2:?an output folder is needed}; mkdir -p "$out"; t=$(mktemp -d); trap 'rm -r "$t"' EXIT

mask() { magick -size "$1x$2" xc:black -fill white -draw "roundrectangle 0,0 $(($1-1)),$(($2-1)) $3,$3" "$t/mask.png"; }
round() { magick "$1" "$t/mask.png" -alpha off -compose CopyOpacity -composite "$2"; }
# loop NAME FROM STILL FILTER   A silent loop, 800 across, 30 frames a second. FROM is the second where it begins, so that it does not begin on black. STILL is the second of the loop for people who turned motion off.
# A whole frame comes back every 9 to 16 frames, or a red haze stays behind on the black.
loop() { rm -rf "$t/f"; mkdir "$t/f"; ffmpeg -nostdin -v error -y -i "$5" -filter_complex "$4,fps=30,scale=800:-2:flags=lanczos" "$t/f/%04d.png"
  mask $(magick identify -format '%w %h' "$t/f/0001.png") 12; local n i s k; n=$(ls "$t/f" | wc -l); s=$(awk "BEGIN{printf \"%d\",$2*30}"); k=$(awk "BEGIN{printf \"%d\",$3*30}")
  for i in $(seq 0 $((n-1))); do round "$t/f/$(printf %04d $(((i+s)%n+1))).png" "$t/f/r$(printf %04d "$i").png"; done
  img2webp -loop 0 -kmin 9 -kmax 16 -lossy -q "$6" -m 4 -d 33 "$t"/f/r*.png -o "$out/$1.webp" > /dev/null; cwebp -quiet -q 86 -m 6 "$t/f/r$(printf %04d "$k").png" -o "$out/$1-still.webp"; }
picture() { magick "$1" -filter Lanczos -resize "$2x" "$t/p.png"; mask $(magick identify -format '%w %h' "$t/p.png") "$3"; round "$t/p.png" "$t/r.png"; cwebp -quiet -q "$4" -m 6 "$t/r.png" -o "$5"; }

while read -r name from still; do f=$work/$name.mp4; [ ! -f "$f" ] || loop "clip-$name" "$from" "$still" null "$f" 56; done << 'EOF_CLIPS'
monitor 1.3 1
open 1.0 3
clipboard 1.2 2
improve 1.0 5
search 0.5 2
notes 0.5 5
ask 0.5 1
translate 0.25 1.5
functions 0.25 2.45
import 0.25 1.85
quick-links 0.25 1.55
google 0.25 2.25
system-commands 0.25 1.35
settings 0.25 1.65
look-and-sound 0.25 1.65
resize 0.25 1.95
shortcuts 0.25 1.25
extensions 0.5 1
whats-new 0.5 0
EOF_CLIPS

if [ -f "$work/film.mp4" ]; then
  # Two passes keep the film under the 10 MB that GitHub plays.
  x="-c:v libx264 -preset slower -b:v 3900k -maxrate 12M -bufsize 16M -pix_fmt yuv420p -passlogfile $t/pass"
  ffmpeg -nostdin -v error -y -i "$work/film.mp4" $x -pass 1 -an -f null /dev/null; ffmpeg -nostdin -v error -y -i "$work/film.mp4" $x -pass 2 -c:a copy -movflags +faststart "$out/muoi-film.mp4"
  # The blow, the bite and the name.
  loop muoi-teaser 0 3 "[0:v]split=3[a][b][c];[a]trim=start_frame=390:end_frame=480,setpts=PTS-STARTPTS[x];[b]trim=start_frame=534:end_frame=690,setpts=PTS-STARTPTS[y];[c]trim=start_frame=696:end_frame=960,setpts=PTS-STARTPTS[z];[x][y][z]concat=n=3:v=1" "$work/film.mp4" 60
fi
if [ -f "$work/hero.mp4" ]; then
  mkdir "$t/h"; ffmpeg -nostdin -v error -y -i "$work/hero.mp4" -frames:v 1 "$t/hero.png"; picture "$t/hero.png" 1920 19 88 "$out/hero-still.webp"
  ffmpeg -nostdin -v error -y -i "$work/hero.mp4" -vf scale=1280:480:flags=lanczos "$t/h/%04d.png"; mask 1280 480 12; for f in "$t"/h/*.png; do round "$f" "$f"; done
  # Whole frames come back every 5 to 8 frames, or the rising red gets specks.
  img2webp -loop 0 -kmin 5 -kmax 8 -lossy -q 55 -m 4 -d 20 "$t"/h/*.png -o "$out/hero.webp" > /dev/null
fi
[ ! -f "$work/narrow.png" ] || picture "$work/narrow.png" 1200 26 86 "$out/hero-narrow.webp"
[ ! -f "$work/social.png" ] || magick "$work/social.png" -filter Lanczos -resize 1280x640 -strip "$out/social.png"
ls -l "$out"
