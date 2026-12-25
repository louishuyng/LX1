#!/bin/bash
# sheet.sh <out.png> <shot> <w> <h> <samples> <t ...>   Stills of one shot side by side, for a quick look. Shots of the film: weigh, hand, name, poster.
# For a clip, set CAPTURES to the folder with the recordings. COLS sets the columns.
set -e; here=$(cd "$(dirname "$0")" && pwd); out=$1; s=$2; w=$3; h=$4; n=$5; shift 5; d=$(mktemp -d)
STAGE="stage.html#$s" node "$here/render.mjs" still "$d/%.png" "$w" "$h" "$n" "$@"
f=(); for t in "$@"; do f+=("$d/$t.png"); done; magick montage "${f[@]}" -tile "${COLS:-3}x" -geometry +4+4 -background '#222' "$out"; rm -r "$d"
