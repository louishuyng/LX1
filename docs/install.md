# Install Muỗi

Install Muỗi with Homebrew or download the disk image from [GitHub Releases](https://github.com/louishuyng/muoi/releases/latest). You need an Apple silicon Mac with macOS 15 or later.

## Install and launch

- **Homebrew:** run the command below, then launch Muỗi from Applications.
- **Disk image:** open the downloaded `.dmg`, drag Muỗi to Applications, then launch it from there.

```sh
brew install --cask louishuyng/muoi/muoi
```

## Give Muỗi a shortcut

1. In Muỗi, press <kbd>⌘,</kbd> for settings.
2. Choose *general*, then *open Muỗi*. Record the keys you want to use.
3. Close the panel, press the new shortcut, then type the name of an app and press <kbd>↵</kbd>.

Muỗi leaves *open Muỗi* unassigned so it does not claim a shortcut you already use. The *leader key* is a separate setting: it is the modifier used by shortcuts such as <kbd>⌥M</kbd> for Monitor. It starts as <kbd>⌥</kbd>.

## If the shortcut does not work

Launch Muỗi from Applications and check the *open Muỗi* row. Pick a different shortcut if the one you chose already belongs to a launcher or another action. A feature shortcut cannot work while that feature is off.

Muỗi does not need Accessibility just to open apps. See [Privacy](privacy.md) for when it needs the permission. Next, learn [The list and its keys](list.md).
