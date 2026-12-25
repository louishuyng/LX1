#!/bin/bash
# take.sh <captures>   Checks the recordings of the app and writes keys.js, which tells the clips how many frames there are and when each key was pressed. The README says how to record.
set -e; cd "${1:?the folder with the recordings is needed}"
python3 -I - <<'P'
import json, os
out = {}
for d in sorted(x for x in os.listdir('.') if os.path.isdir(x)):
    f = sorted(int(x[:4]) for x in os.listdir(d) if x.endswith('.png'))
    if f != list(range(len(f))): raise SystemExit(f'{d}: frames are missing')
    keys = [l.split(None, 1) for l in open(f'{d}/keys.txt', encoding='utf8') if l.strip()]
    out[d] = {'n': len(f), 'keys': [[int(a), b.strip()] for a, b in keys]}; print(d, out[d])
open('keys.js', 'w', encoding='utf8').write('const TAKES = ' + json.dumps(out, ensure_ascii=False) + ';\n')
P
