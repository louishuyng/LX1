"""The app icon of Muỗi. Usage: make.py OUT  (writes AppIcon.icns and icon.png into the folder OUT; needs Chrome, rsvg-convert and iconutil)

From 128 pixels up it is the engraved mosquito of the README hero, drawn by icon.js. At 16, 32 and 64 pixels the same pose is drawn
again with fewer and thicker parts, because the engraving turns grey there. The tile is the one of macOS: 824 of 1024, with round corners.
"""
import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
WHITE, RED, DARK, BLACK, GREY = "#f2ede4", "#e3263f", "#8e1024", "#0b0b0b", "#8d8a84"


def svg(body, size, view):
    text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {view} {view}" width="{size}" height="{size}">{body}</svg>'
    out = subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size)], input=text.encode(), capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(out)).convert("RGBA")


def large():
    """1024 pixels: the engraving in the tile, a hairline of light round it and the shadow macOS expects."""
    with tempfile.TemporaryDirectory() as d:
        shot = Path(d) / "icon.png"
        subprocess.run(["node", str(HERE.parent / "film/render.mjs"), "still", str(shot), "1648", "1648", "48", "0"], check=True, stdout=subprocess.DEVNULL,
                       env=os.environ | {"STAGE": "../app-icon/stage.html#icon"})
        art = Image.open(shot).convert("RGB").resize((824, 824), Image.LANCZOS)
    tile = '<rect x="100" y="100" width="824" height="824" rx="185.4" {}/>'
    mask = svg(tile.format('fill="#fff"'), 1024, 1024).getchannel("A")
    out = Image.new("RGBA", (1024, 1024))
    shadow = Image.new("RGBA", (1024, 1024), (0, 0, 0, 255))
    shadow.putalpha(mask.transform(mask.size, Image.AFFINE, (1, 0, 0, 0, 1, -10)).filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .3)))
    out.alpha_composite(shadow)
    face = Image.new("RGBA", (1024, 1024))
    face.paste(art, (100, 100))
    face.putalpha(mask)
    out.alpha_composite(face)
    out.alpha_composite(svg('<rect x="102" y="102" width="820" height="820" rx="183.4" fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="4"/>', 1024, 1024))
    return out


def tile(inset, r, view, line):
    side = view - 2 * inset
    return (f'<rect x="{inset}" y="{inset}" width="{side}" height="{side}" rx="{r}" fill="{BLACK}"/>'
            f'<rect x="{inset + line / 2}" y="{inset + line / 2}" width="{side - line}" height="{side - line}" rx="{r - line / 2}" fill="none" stroke="#fff" stroke-opacity=".2" stroke-width="{line}"/>')


def small(size):
    """The same pose on the pixel grid of 16, 32 or 64. Every part keeps a black gap round it."""
    line = lambda d, w, ink=WHITE: f'<path d="{d}" fill="none" stroke="{BLACK}" stroke-width="{w + 1.2}"/><path d="{d}" fill="none" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    if size == 16:
        return svg(tile(1, 3.2, 16, .5)
                   + f'<path d="M7.4 6L4.4 3.4" stroke="{GREY}" stroke-width="1.3" stroke-linecap="round"/><circle cx="5" cy="9" r="2.5" fill="{RED}"/>'
                   + f'<path d="M11.4 9L12.6 13.4" stroke="{WHITE}" stroke-width=".9" stroke-linecap="round"/>'
                   + f'<circle cx="10" cy="7" r="3.5" fill="{BLACK}"/><circle cx="10" cy="7" r="3" fill="{WHITE}"/>'
                   + f'<path d="M9 6h1v2h-1zM11 6h1v2h-1z" fill="{BLACK}"/>', 16, 16)
    if size == 32:
        return svg(tile(2, 6.4, 32, .6)
                   + f'<g fill="{GREY}"><path d="M15 13C10.6 11.6 7.4 8.6 6.4 5.4C10.4 6 14.2 9 15 13Z"/><path d="M16.4 11.6C13.6 9.2 12.6 6.8 13 4.4C15.6 5.8 17 8.4 16.4 11.6Z"/></g>'
                   + f'<circle cx="9" cy="17" r="5" fill="{RED}"/>' + line("M13.5 14.5V25.5", 1) + line("M20.6 10.5C20.8 8.4 21.8 7.2 23.5 6.6", 1)
                   + f'<circle cx="20" cy="15" r="6.6" fill="{BLACK}"/><circle cx="20" cy="15" r="5.6" fill="{WHITE}"/><rect x="18" y="13" width="3" height="4" rx="1.4" fill="{BLACK}"/><rect x="23" y="13" width="2" height="4" rx="1" fill="{BLACK}"/><rect x="18" y="13" width="1" height="1" fill="#fff"/>'
                   + f'<ellipse cx="25" cy="26.6" rx="3" ry="1" fill="{RED}"/><path d="M22 18.6L24.6 26.4" stroke="{BLACK}" stroke-width="2.6"/><path d="M22 18.4L24.6 26.4" stroke="{WHITE}" stroke-width="1.2" stroke-linecap="round"/>', 32, 32)
    wing = f'fill="#34322f" stroke="{WHITE}" stroke-width=".6"'
    return svg(tile(3, 5.8, 32, .35) + f'<clipPath id="b"><circle cx="9.6" cy="17" r="4.8"/></clipPath>'
               + f'<path {wing} d="M14.8 12.4C10.8 11.2 7.6 8.4 6.7 5.6C10.2 6 14 8.8 14.8 12.4Z"/><path {wing} d="M15.8 11.6C13.2 9.4 12.1 7 12.6 4.7C15 6 16.4 8.6 15.8 11.6Z"/>'
               + f'<circle cx="9.6" cy="17" r="4.8" fill="{RED}"/><g clip-path="url(#b)" stroke="{DARK}" stroke-width="1.3" fill="none"><path d="M6.8 11.8Q9.4 17 7.6 22.4M10.4 11.6Q13 17 11.2 22.6"/></g><ellipse cx="8.9" cy="14.3" rx="1.3" ry=".8" transform="rotate(-25 8.9 14.3)" fill="#ff9aa6"/>'
               + f'<ellipse cx="15.2" cy="13.6" rx="2.6" ry="2.1" fill="{WHITE}"/>' + line("M14.6 13.4L10.4 11.4L9.2 25.2", .75) + line("M15.4 14.4L13.8 13L15 25.6", .75) + line("M19.4 19L19.6 24L21 24.7", .75)
               + line("M19.2 10.6C19.3 8.8 19.9 7.8 20.9 7.2", .7) + line("M21.4 10.8C22.3 9.4 23.6 8.8 25.1 8.9", .7)
               + f'<circle cx="20.3" cy="14.8" r="5.4" fill="{BLACK}"/><circle cx="20.3" cy="14.8" r="4.75" fill="{WHITE}"/>'
               + f'<ellipse cx="19.5" cy="15" rx="1.65" ry="2.05" fill="{BLACK}"/><ellipse cx="23.2" cy="14.8" rx="1.15" ry="1.9" fill="{BLACK}"/><circle cx="19.1" cy="14.2" r=".68" fill="#fff"/><circle cx="22.95" cy="14" r=".52" fill="#fff"/>'
               + f'<ellipse cx="23.9" cy="26.2" rx="3" ry=".95" fill="{RED}"/><path d="M21.7 17.2L23.8 26" stroke="{BLACK}" stroke-width="1.8"/><path d="M21.1 17.1L22.4 16.9L24 26L23.6 26.1Z" fill="{WHITE}" stroke="{WHITE}" stroke-width=".2" stroke-linejoin="round"/>', size, 32)


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    big = large()
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d) / "AppIcon.iconset"
        folder.mkdir()
        for points in (16, 32, 128, 256, 512):
            for scale in (1, 2):
                px = points * scale
                picture = small(px) if px <= 64 else big.resize((px, px), Image.LANCZOS)
                if px in (128, 256):
                    picture = picture.filter(ImageFilter.UnsharpMask(.8, 60, 0))
                picture.save(folder / f"icon_{points}x{points}{'@2x' if scale == 2 else ''}.png")
        subprocess.run(["iconutil", "-c", "icns", str(folder), "-o", str(out / "AppIcon.icns")], check=True)
    big.resize((512, 512), Image.LANCZOS).save(out / "icon.png", optimize=True)
