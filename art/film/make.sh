#!/bin/bash
# make.sh <work> [from to]   Renders the film at 720p, adds sound and voice, and writes <work>/film.mp4. With from and to, only those seconds of the picture are drawn again.
set -e; here=$(cd "$(dirname "$0")" && pwd); w=${1:?a work folder is needed}; mkdir -p "$w"; o="$w/silent.mp4"
draw() { REST=15 node "$here/render.mjs" clip "$1" 1280 720 24 "$2" "$3" 60; }
if [ -n "$2" ]; then draw "$w/part.mp4" "$2" "$3"; a=$(awk "BEGIN{printf \"%d\",$2*60+.5}"); b=$(awk "BEGIN{printf \"%d\",$3*60+.5}")
ffmpeg -v error -y -i "$o" -i "$w/part.mp4" -filter_complex "[0:v]split[x][y];[x]trim=end_frame=$a,setpts=PTS-STARTPTS[h];[y]trim=start_frame=$b,setpts=PTS-STARTPTS[t];[1:v]setpts=PTS-STARTPTS[m];[h][m][t]concat=n=3:v=1:a=0[v]" -map "[v]" -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p -r 60 "$w/new.mp4"; mv "$w/new.mp4" "$o"; rm "$w/part.mp4"; else draw "$o" 0 17.8; fi
node "$here/sound.mjs" "$w/sound.wav"; node "$here/mix.mjs" "$w"
