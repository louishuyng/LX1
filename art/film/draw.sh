#!/bin/bash
set -eu
[ "$#" = 2 ] || { echo "usage: draw.sh OUT film|site|cards" >&2; exit 1; }
art=$(cd "$(dirname "$0")" && pwd)
case "$2" in
  film) exec python3 "$art/punk.py" "$1" ;;
  site) exec python3 "$art/punk.py" "$1" --site ;;
  cards) exec python3 "$art/../readme/cards.py" "$1" ;;
  *) echo "Unknown show: $2. Use film, site or cards." >&2; exit 1 ;;
esac
