# QR Code

Enter text or a link up to 512 UTF-8 bytes. Press ↵ to show the QR code and scan it with a phone. Press ↵ on the result to copy the original text. The extension never opens the link.

For a standard HTTP or HTTPS link, check the host below the code before you scan. The extension labels ambiguous links as text. The QR code and Copy always use the exact input.

## What it uses

LX1 1.6 displays the image. The system Ruby interpreter sends the text through a pipe to /usr/bin/osascript and macOS Core Image. No website, camera or clipboard read is involved.

The PNG contains the message. It lives in the extension data folder while the code is on screen. Back and normal exit remove it. A forced exit can leave a PNG until the next launch. Do not enter secrets.
