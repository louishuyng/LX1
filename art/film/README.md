# Weigh-in

Run these commands from the repository root with Python 3, FFmpeg (libx264),
rsvg-convert, ImageMagick and cwebp on your path. Use a scratch folder for OUT.

```sh
art/film/draw.sh OUT film    # Write OUT/film.mp4 at 1920 × 1080.
art/film/draw.sh OUT site    # Also replace the home film, name, Ask clips and posters in site/.
art/film/draw.sh OUT cards   # Draw the README cards and banner in OUT.
```

[The renderer](punk.py) draws the [print masters](../punk/) at the sizes each
shot needs. The five landings, overload and title follow the original 17.8-second
mix in [weigh-in.m4a](weigh-in.m4a). The renderer copies the AAC stream without
re-encoding it. The five original voice takes are in [voice](voice/).

Ask uses Swamp. Its [answer panel](answer.png) comes from the last second of
the original desktop recording, with the small Swamp mark in the header.
Both sizes run at 60 fps without sound. The mobile poster shows the answer.

[README cards](../readme/cards.py) use their own animation timings. For app
recordings, see [the capture script](../../site/pictures/draw.py).
