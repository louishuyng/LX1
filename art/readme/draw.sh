#!/bin/bash
# draw.sh <shot> <w> <h> <samples> <out.png> [t ...]   Draws one picture of shots.js with the engine of ../film. Shots: hero, narrow, social. A % in the name of the file becomes the time.
[ $# -gt 5 ] || set -- "$@" 0; STAGE="../readme/stage.html#$1" exec node "$(dirname "$0")/../film/render.mjs" still "$5" "$2" "$3" "$4" "${@:6}"
