#!/bin/bash
# final.sh <work>   The film at 1080p60 as <work>/muoi-film.mp4, under 10 MB. Run make.sh first: the sound comes from its film.mp4.
# It renders 12 parts and keeps the finished ones, so it can be stopped and started again. After a change to the picture, delete <work>/part-*.mp4. It draws only on mains power.
set -e; here=$(cd "$(dirname "$0")" && pwd); cd "${1:?a work folder is needed}"; frames=89
for i in $(seq 0 11); do p=part-$(printf %02d $i).mp4; [ -f $p ] && continue
  until pmset -g batt | grep -q "'AC Power'"; do sleep 30; done
  a=$(awk "BEGIN{printf \"%.6f\",$i*$frames/60}"); b=$(awk "BEGIN{printf \"%.6f\",($i+1)*$frames/60}")
  REST=15 node "$here/render.mjs" clip half.mp4 1920 1080 24 $a $b 60; mv half.mp4 $p; done
for i in $(seq 0 11); do echo "file part-$(printf %02d $i).mp4"; done > parts.txt
x="-c:v libx264 -preset slower -b:v 3900k -maxrate 12M -bufsize 16M -pix_fmt yuv420p -r 60 -passlogfile pass"
ffmpeg -v error -y -f concat -i parts.txt $x -pass 1 -an -f null /dev/null
ffmpeg -v error -y -f concat -i parts.txt -i film.mp4 -map 0:v -map 1:a $x -pass 2 -c:a copy -movflags +faststart muoi-film.mp4; rm -f pass*
ls -l muoi-film.mp4; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 muoi-film.mp4
