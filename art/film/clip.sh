#!/bin/bash
# clip.sh <work> <captures> <name>   One README clip: monitor, open, clipboard, improve, notes, ask, search or whats-new. A silent loop of 800 x 500 at 30 fps.
# Writes clip-<name>.mp4 and clip-<name>.webp into <work>/clips. Q is the quality of the loop, 62 when left out, KEEP=1 uses the MP4 that is there, STILL=<seconds> also writes one picture.
set -e; here=$(cd "$(dirname "$0")" && pwd); d=$1/clips; n=$3
case $n in monitor) s=9.7;; open|ask) s=6.9;; clipboard) s=7.6;; improve) s=8;; notes) s=7;; search|whats-new) s=7.2;; *) sed -n 2,3p "$0"; exit 1;; esac
mkdir -p "$d"; t=$(mktemp -d); export CAPTURES=$2 STAGE="stage.html#$n"
[ -n "$KEEP" ] || REST=5 node "$here/render.mjs" clip "$d/clip-$n.mp4" 800 500 24 0 $s 30
ffmpeg -v error -y -i "$d/clip-$n.mp4" "$t/%04d.png"
img2webp -loop 0 -kmin 9 -kmax 16 -lossy -q ${Q:-62} -m 4 -d 33 "$t"/*.png -o "$d/clip-$n.webp"; rm -r "$t"
[ -z "$STILL" ] || node "$here/render.mjs" still "$d/clip-$n.png" 1600 1000 32 $STILL
ls -l "$d"/clip-$n.*
