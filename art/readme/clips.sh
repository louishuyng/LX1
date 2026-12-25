#!/bin/bash
# clips.sh <work> <out>   Turns the clips that ../film/clip.sh put into <work>/clips into README loops with round corners. A loop is made again only when its clip is newer.
# clips.txt has one line a clip: its name, the second of the clip where the loop begins, and the second of the loop that becomes the still.
set -e; here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"
while read -r n from still; do c="$1/clips/clip-$n.mp4"; o="$2/clip-$n.webp"
  if [ -f "$c" ] && [ "$c" -nt "$o" ]; then "$here/loop.sh" "$c" "$o" "$from" "${Q:-56}" "$still" < /dev/null; fi; done < "$here/clips.txt"
