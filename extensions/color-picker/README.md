# Color Picker

With no recent colours, press ↵ to pick one anywhere on screen. LX1 steps aside for the macOS colour picker. Click a colour to return to Recent, or press Esc to cancel. With recent colours, press ⌘↵ to pick again.

Press ↵ on a colour to copy HEX. Open ⌘K for the RGB, HSL and OKLCH shortcuts, or choose Enter HEX and type six digits such as `#336699`. Show formats checks normal-size text on white and black. AA means the unrounded contrast ratio reaches 4.5:1. The tag in Recent names the background with higher contrast.

## What it uses

LX1 returns one sRGB colour per pick, not a screenshot or pointer position. The extension receives no clipboard contents and makes no network requests. System Ruby saves the last six distinct HEX values in `history.json` under the extension data folder. Choose Clear history in ⌘K, select Clear and confirm to erase them.
