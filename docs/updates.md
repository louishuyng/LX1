# Updates

Open settings with <kbd>⌘,</kbd>, choose *general* and turn off *update on its own* to stop automatic checks. It is on by default.

## Check or install manually

1. In *general*, select *this version*.
2. Press <kbd>↵</kbd> when the footer says *check now*.
3. If a version is ready, press <kbd>↵</kbd> on *update now*. If the update has a new *what’s new* page, Muỗi puts a link to it at the top of the list.

The signed release normally checks GitHub once a day. It downloads the new app, verifies Muỗi’s release signature and checks the app’s Apple signature and Gatekeeper approval before replacing the old version. Automatic installation waits until the panel is closed and Muỗi has been idle for three minutes.

## If an update fails

- *the download is not what was signed*, *the release is not signed by Muỗi* or *macOS did not accept the new version*: keep your current version. Check again later or get the installer from [GitHub Releases](https://github.com/louishuyng/muoi/releases/latest).
- *did not start, so … is back*: Muỗi restored the working version and won’t retry that release automatically.

See [Privacy](privacy.md) for what the update check sends.
