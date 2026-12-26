#!/bin/bash

# Required parameters:
# @raycast.schemaVersion 1
# @raycast.title Tea Timer
# @raycast.mode fullOutput

# Optional parameters:
# @raycast.icon 🍵
# @raycast.packageName Kitchen
# @raycast.argument1 { "type": "text", "placeholder": "time (3m or 45s)" }
# @raycast.argument2 { "type": "dropdown", "placeholder": "tea", "data": [{ "title": "Green", "value": "green tea" }, { "title": "Black", "value": "black tea" }, { "title": "Lotus", "value": "lotus tea" }] }
# @raycast.description Counts down while your tea steeps.

time=$1
tea=$2

number=${time%[ms]}
case $number in
    '' | *[!0-9]* | ?????*) echo "Not a time: $time. Type 3m or 45s." >&2; exit 1 ;;
esac
# 10# so that 08 is eight and not a bad octal number.
left=$((10#$number))
case $time in *s) ;; *) left=$((left * 60)) ;; esac

echo "Steeping $tea."
while [ "$left" -gt 0 ]; do
    printf '%d:%02d left\n' $((left / 60)) $((left % 60))
    # Once a minute, then every five seconds of the last minute.
    step=$((left > 60 ? (left - 1) % 60 + 1 : (left - 1) % 5 + 1))
    sleep "$step"
    left=$((left - step))
done
echo "Your $tea is ready."
