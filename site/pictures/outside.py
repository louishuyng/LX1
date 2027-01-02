"""The pictures of LX1 outside the app and the pages: python3 site/pictures/outside.py (requires rsvg-convert and cwebp).

From the SVG files in site/art, app/disk and art/app-icon it makes
  site/art/share.jpg       what a chat shows for a link, 1200 × 630
  site/art/favicon-32.png  the tab, for a browser that reads no SVG (site/art/favicon.svg is the one in use)
  site/art/icon.png        the home screen of a phone, 180 × 180, to the edge: the phone cuts the corners
  site/art/app.webp        the app icon on a page, 256 × 256, from art/app-icon/silver.png, which the Dock shows too
  app/disk/ground.tiff     the ground of the disk image, for a normal and for a sharp display
"""
import argparse
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "site/art"


def render(source, wide, to):
    subprocess.run(["rsvg-convert", "-w", str(wide), "-o", to, source], check=True)


def main():
    ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ask.add_argument("--icon", type=Path, default=ROOT / "art/app-icon/silver.svg", help="the app icon")
    icon = ask.parse_args().icon
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        render(ART / "share.svg", 1200, folder / "share.png")
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "90", folder / "share.png", "--out", ART / "share.jpg"],
                       check=True, stdout=subprocess.DEVNULL)

        # An old browser gets one drawing for a light and a dark tab, so the logo stands on a ground of its own.
        logo = re.search(r"<svg[^>]*>(.*)</svg>", (ART / "logo.svg").read_text(), re.S)[1]
        (folder / "tab.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#141416"/>'
                                        '<svg x="10" y="10" width="80" height="80" viewBox="9 9 82 82" color="#f4f4f5">%s</svg></svg>' % logo)
        render(folder / "tab.svg", 32, ART / "favicon-32.png")

        # The tile of the app icon is 82 wide and has a margin of 9. Without its round frame it fills the square.
        square = icon.read_text().replace(' clip-path="url(#frame)"', "").replace('viewBox="0 0 100 100"', 'viewBox="9 9 82 82"')
        (folder / "icon.svg").write_text(re.sub(r'<path [^>]*stroke="url\(#edge\)"[^>]*/>', "", square))
        render(folder / "icon.svg", 180, ART / "icon.png")

        subprocess.run(["sips", "-Z", "256", icon.with_suffix(".png"), "--out", folder / "app.png"], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["cwebp", "-quiet", "-q", "90", "-m", "6", folder / "app.png", "-o", ART / "app.webp"], check=True)

        for scale in (1, 2):
            render(ROOT / "app/disk/ground.svg", 640 * scale, folder / ("ground%d.png" % scale))
            subprocess.run(["sips", "-s", "format", "tiff", "-s", "formatOptions", "lzw", "-s", "dpiWidth", str(72 * scale), "-s", "dpiHeight", str(72 * scale),
                            folder / ("ground%d.png" % scale), "--out", folder / ("ground%d.tiff" % scale)], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["tiffutil", "-cat", folder / "ground1.tiff", folder / "ground2.tiff", "-out", ROOT / "app/disk/ground.tiff"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    main()
