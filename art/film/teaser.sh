#!/bin/bash
# teaser.sh <work>   A silent loop of the film, the blow, the bite and the name, cut from <work>/film.mp4 into <work>/muoi-teaser.webp.
# Whole frames come back every 10 to 16 frames, or a red haze stays behind on the black.
set -e; w=${1:?a work folder is needed}; t=$(mktemp -d)
ffmpeg -v error -y -i "$w/film.mp4" -filter_complex "[0:v]split=3[a][b][c];[a]trim=start_frame=390:end_frame=480,setpts=PTS-STARTPTS[x];[b]trim=start_frame=534:end_frame=690,setpts=PTS-STARTPTS[y];[c]trim=start_frame=696:end_frame=960,setpts=PTS-STARTPTS[z];[x][y][z]concat=n=3:v=1,fps=30,scale=800:-1:flags=lanczos[v]" -map "[v]" "$t/%04d.png"
img2webp -loop 0 -kmin 9 -kmax 16 -lossy -q ${Q:-60} -m 4 -d 33 "$t"/*.png -o "$w/muoi-teaser.webp"; rm -r "$t"; ls -l "$w/muoi-teaser.webp"
