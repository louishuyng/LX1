"""Every permission that Info.plist explains has the entitlement that the hardened runtime wants for it, and no more.

Without it a signed Muỗi is refused in silence, while an unsigned build still asks. With the path of an app, this
also reads what it was signed with. https://developer.apple.com/documentation/xcode/configuring-the-hardened-runtime
"""
from pathlib import Path
import plistlib
import subprocess
import sys

DEVICE, PERSONAL = "com.apple.security.device.", "com.apple.security.personal-information."
# None: Apple has no entitlement for it outside the App Sandbox, so the words alone are enough.
NEEDS = {
    "NSAppleEventsUsageDescription": "com.apple.security.automation.apple-events",
    "NSBluetoothAlwaysUsageDescription": None,
    "NSCalendarsFullAccessUsageDescription": PERSONAL + "calendars",
    "NSCameraUsageDescription": DEVICE + "camera",
    "NSContactsUsageDescription": PERSONAL + "addressbook",
    "NSLocationUsageDescription": PERSONAL + "location",
    "NSLocationWhenInUseUsageDescription": PERSONAL + "location",
    "NSMicrophoneUsageDescription": DEVICE + "audio-input",
    "NSPhotoLibraryUsageDescription": PERSONAL + "photos-library",
}


def problems(info, signed):
    said = {key for key in info if key.startswith("NS") and key.endswith("UsageDescription")}
    wanted = {NEEDS[key] for key in said & NEEDS.keys()} - {None}
    held = {key for key, value in signed.items() if value}
    return ([f"{key}: say in {Path(__file__).name} which entitlement it needs" for key in sorted(said - NEEDS.keys())]
            + [f"{key}: a permission in Info.plist needs it" for key in sorted(wanted - held)]
            + [f"{key}: nothing in Info.plist explains it" for key in sorted(held - wanted)])


# It notices one that is missing, one too many and one that nobody looked up.
place = {"NSLocationUsageDescription": "x"}
assert len(problems(place, {})) == 1 and not problems(place, {PERSONAL + "location": True})
assert len(problems(place, {PERSONAL + "location": False})) == 1
assert len(problems({}, {DEVICE + "camera": True})) == 1 and len(problems({"NSNewThingUsageDescription": "x"}, {})) == 1
assert not problems({"NSBluetoothAlwaysUsageDescription": "x"}, {})

if len(sys.argv) > 1:
    app = Path(sys.argv[1])
    info = plistlib.loads((app / "Contents/Info.plist").read_bytes())
    held = subprocess.run(["codesign", "--display", "--entitlements", "-", "--xml", app], check=True, capture_output=True).stdout
    found = problems(info, plistlib.loads(held) if held else {})
else:
    root = Path(__file__).resolve().parents[1] / "app"
    found = problems(plistlib.loads((root / "Info.plist").read_bytes()), plistlib.loads((root / "Entitlements.plist").read_bytes()))
if found:
    sys.exit("\n".join(found))
print("PASS: every permission has its entitlement" + (" in the signed app" if len(sys.argv) > 1 else ""))
