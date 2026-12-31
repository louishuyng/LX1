"""The five launchers of the README. python3 stack.py RAW OUT, with the frames of site/pictures/readme.blood in RAW. Needs ffmpeg, cwebp and chromium."""
import subprocess as sp, sys, tempfile
from pathlib import Path

raw, out = map(Path, sys.argv[1:3])
GLOW = {0: '#ff3838', 1: '#5a7aa8', 2: '#ffc16a', 3: '#49e65c', 4: '#bca6ff'}
with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder)
    for i in range(5):
        frame = (raw / f'stack-{i}.txt').read_text().split()[-1]
        sp.run(['ffmpeg', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', '1504x1184', '-i', raw / f'stack-{i}-{frame}.bgra', '-frames:v', '1', '-vf', 'unpremultiply=inplace=1', '-pix_fmt', 'rgba', folder / f'{i}.png'], check=True)
    # The page is at one pixel for each pixel of the picture, so no launcher is scaled.
    for name, step, w, h in (('stack', 148, 2160, 1440), ('stack-s', 74, 1864, 1440)):
        rows = ''.join(f'<img src="{i}.png" style="left:{32 + step * n}px;top:{216 - 46 * n}px;filter:drop-shadow(0 0 22px {GLOW[i]}99) drop-shadow(0 24px 40px #000b)">' for n, i in enumerate((1, 2, 3, 4, 0)))
        (folder / 'page.html').write_text(f'<meta charset="utf-8"><style>body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:linear-gradient(#332038,#1c1428 55%,#10121f)}}img{{position:absolute}}</style>{rows}')
        sp.run(['chromium', '--headless', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', f'--window-size={w},{h}', f'--screenshot={folder / name}.png', (folder / 'page.html').as_uri()], check=True, capture_output=True)
        sp.run(['cwebp', '-quiet', '-lossless', '-m', '6', folder / f'{name}.png', '-o', out / f'{name}.webp'], check=True)
