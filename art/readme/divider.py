"""Draw the three README dividers with textless marks from art/punk."""
from pathlib import Path
import sys

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
punk = Path(__file__).resolve().parents[1] / "punk"
for i, name in enumerate(["M66", "M67", "M68"], 1):
    mark = (punk / f"{name}-app.svg").read_text()
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 96" width="1280" height="96">
<path d="M0 48H565M715 48H1280" stroke="#85858a" stroke-width="4" stroke-dasharray="18 6 4 6"/>
<g transform="translate(592 0) scale(0.09375)">{mark}</g>
</svg>
'''
    (out / f"divider-{i}.svg").write_text(svg)
