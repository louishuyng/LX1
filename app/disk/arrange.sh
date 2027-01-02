#!/bin/sh
# arrange.sh OUT   Makes app/disk/DS_Store again: how Finder shows the disk image, as Finder writes it itself.
# Needs a desktop, because Finder opens the window for a moment. Run it after a change of ground.tiff or of a position.
# The app has a place under both its names, and Finder ignores the one that is not in the image.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=$1
work=$(mktemp -d /tmp/lx1-disk.XXXXXX)
trap 'hdiutil detach -quiet /Volumes/LX1 2>/dev/null || true; rm -rf "$work"' EXIT
[ ! -e /Volumes/LX1 ] || { echo "eject the disk LX1 first" >&2; trap - EXIT; exit 1; }

mkdir -p "$work/image/.background" "$work/image/LX1.app" "$work/image/LX1.app"
cp "$here/ground.tiff" "$work/image/.background/"
ln -s /Applications "$work/image/Applications"
hdiutil create -quiet -fs HFS+ -volname LX1 -srcfolder "$work/image" -format UDRW "$work/raw.dmg"
hdiutil attach -quiet -noautoopen "$work/raw.dmg"
osascript <<'END'
tell application "Finder" to tell disk "LX1"
	open
	set current view of container window to icon view
	set toolbar visible of container window to false
	set statusbar visible of container window to false
	-- 640 by 400, and 28 for the title bar
	set bounds of container window to {200, 200, 840, 628}
	set look to icon view options of container window
	set arrangement of look to not arranged
	set icon size of look to 128
	set text size of look to 13
	set background picture of look to file ".background:ground.tiff"
	set position of item "LX1.app" to {160, 118}
	set position of item "LX1.app" to {160, 118}
	set position of item "Applications" to {480, 118}
	update without registering applications
	delay 2
	close
end tell
END
sync
sleep 2
# Finder also notes the ids of this Mac's disks. Nobody else needs them, and the image has a new id every time.
LC_ALL=C sed -E 's/[0-9A-F]{8}(-[0-9A-F]{4}){3}-[0-9A-F]{12}/00000000-0000-0000-0000-000000000000/g' /Volumes/LX1/.DS_Store > "$out"
