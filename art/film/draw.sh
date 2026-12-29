#!/bin/bash
# draw.sh OUT SHOW [SECOND ...]   Draws a show of shows.blood with Bloodshot: OUT/SHOW.mp4, or OUT/SHOW.png for narrow, social and icon.
# With seconds it draws only those moments, as OUT/SHOW-<frame>.png, for a quick look. Clips need TAKES, the folder with the recordings of the app.
set -e
commit=4982c8d23843a44d4dc08d55c7491c714a113e03 # Bloodshot still changes a lot, and it brings its own version of Blood
[ $# -ge 2 ] || { sed -n 2,3p "$0"; exit 1; }
art=$(cd "$(dirname "$0")" && pwd); shot=$art/../../build/bloodshot; show=$2; mkdir -p "$1"; out=$(cd "$1" && pwd); shift 2
if [ -n "$TAKES" ]; then TAKES=$(cd "$TAKES" && pwd); export MUOI_TAKES=$TAKES; fi
case $show in
  film|hero|narrow|social|icon|translate|functions|import|quick-links|google|system-commands|settings|look-and-sound|resize|shortcuts) ;;
  *) [ -n "$TAKES" ] && [ -d "$TAKES/$show" ] || { echo "draw.sh: $show is a clip and needs recordings of the app. Set TAKES to a folder that holds $show/. art/film/README.md says how to record it." >&2; exit 1; };;
esac

[ -d "$shot/.git" ] || git clone -q https://github.com/anomalyco/bloodshot "$shot"
cd "$shot"
if [ "$(git rev-parse HEAD)" != $commit ] || [ ! -e .toolchain ]; then git fetch -q origin; git checkout -q $commit; ./scripts/bloodshot setup; fi
# Bloodshot builds the films that lie in its own folder, and refuses links. Its own films there must stay, it does not build without them.
git clean -fdq src/examples/flagship; git checkout -q -- src/examples/flagship; cp "$art"/*.blood src/examples/flagship/; ./scripts/bloodshot build muoi

export MUOI_SHOW=$show MUOI_ART=$art
if [ $# -gt 0 ]; then
  rm -rf target/look; ./target/muoi --stills target/look --at "$(printf '%ss,' "$@" | sed 's/,$//')"
  for f in target/look/*.png; do mv "$f" "$out/$show-$(basename "$f")"; done
else case $show in
  narrow|social|icon) ./target/muoi --still "$out/$show.png" --match-render;;
  # The checker stops at what these films do on purpose: windows that run past the frame, and letters that appear as they are typed.
  *) ./target/muoi -o "$out/$show.mp4" --crf 14 --no-verify;;
esac; fi
