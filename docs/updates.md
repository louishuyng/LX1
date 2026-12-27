# Updates

Open settings with <kbd>⌘,</kbd>, choose *general* and turn off *update on its own* to stop automatic checks. It is on by default.

![General settings showing this version selected and 1.1.2 beside the check button.](media/steps/version-now.webp "Select this version to see the installed version and check for an update.")

## Check or install manually

1. In *general*, select *this version*.
2. Press <kbd>↵</kbd> when the footer says *check now*.
3. If a version is ready, press <kbd>↵</kbd> on *update now*. If you haven't seen the [intro](install.md#the-first-start), it appears before the panel. The panel tells you which version you updated to and puts unread *what’s new* at the top of the list.

While running, the signed release checks GitHub every 15 minutes. If a check is due when you start Muỗi, it runs right away. After a failed check, Muỗi waits an hour before retrying. It downloads the new app, verifies Muỗi’s release signature and checks the app’s Apple signature and Gatekeeper approval before replacing the old version. Automatic installation waits until the panel is closed and Muỗi has been idle for three minutes.

## If an update fails

- *the download is not what was signed*, *the release is not signed by Muỗi* or *macOS did not accept the new version*: keep your current version. Check again later or get the installer from [GitHub Releases](https://github.com/louishuyng/muoi/releases/latest).
- *did not start, so … is back*: Muỗi restored the working version and won’t retry that release automatically. When 1.1.2 or later is restored, the message also appears the first time its panel opens.

See [Privacy](privacy.md) for what the update check sends.
