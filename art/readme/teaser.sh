#!/bin/bash
# teaser.sh <work> <out>   The film loop with round corners and its still. The same cut as ../film/teaser.sh, from the film.mp4 of ../film/make.sh.
set -e; here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$2"; t=$(mktemp -d)
ffmpeg -v error -y -i "$1/film.mp4" -filter_complex "[0:v]split=3[a][b][c];[a]trim=start_frame=390:end_frame=480,setpts=PTS-STARTPTS[x];[b]trim=start_frame=534:end_frame=690,setpts=PTS-STARTPTS[y];[c]trim=start_frame=696:end_frame=960,setpts=PTS-STARTPTS[z];[x][y][z]concat=n=3:v=1,fps=30,scale=800:-1:flags=lanczos[v]" -map "[v]" -c:v libx264 -crf 10 -pix_fmt yuv420p "$t/teaser.mp4"
"$here/loop.sh" "$t/teaser.mp4" "$2/muoi-teaser.webp" 0 60 3; rm -r "$t"
