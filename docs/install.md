# Install Muỗi

Install Muỗi with Homebrew or download the disk image from [GitHub Releases](https://github.com/louishuyng/muoi/releases/latest). You need an Apple silicon Mac with macOS 15 or later.

## Install and launch

- **Homebrew:** run the command below, then launch Muỗi from Applications.
- **Disk image:** open the downloaded `.dmg`, drag Muỗi to Applications, then launch it from there.

```sh
brew install --cask louishuyng/muoi/muoi
```

## The first start

On a new Mac, Muỗi fills the screen and guides you through a few steps. Press <kbd>↵</kbd> for *Next* and <kbd>esc</kbd> to go back.

1. **Your shortcut.** Muỗi suggests <kbd>⌥Space</kbd>, or <kbd>⌥⇧Space</kbd> when you have Raycast or Alfred. Press any keys to change it.
2. **Try it in the dark.** The screen goes black. Press your shortcut and it comes back, which proves that the keys reach Muỗi. If they do not, the screen comes back by itself after five seconds. Record new keys or try once more.
3. **Where Muỗi may look for files.** Choose your home folder without Desktop, Documents and Downloads, all of it, only folders you choose, or nowhere. Muỗi reads names and dates, not what is inside.
4. **Raycast.** If you have it, you can bring over quick links, snippets and scripts. See [Import from Raycast](import.md).

Press <kbd>⌘S</kbd> to skip the rest at any point. What you skipped waits at the top of the list, as *choose your shortcut…* and *choose where Muỗi looks for files…*. To see the steps again, open settings and choose *general* → *first start again*. It keeps your answers.

A Mac that already had Muỗi goes straight to the panel.

## Give Muỗi a shortcut

If you skipped that step, or want different keys:

1. In Muỗi, press <kbd>⌘,</kbd> for settings.
2. Choose *general*, then *open Muỗi*. Record the keys you want to use.
3. Close the panel, press the new shortcut, then type the name of an app and press <kbd>↵</kbd>.

The *leader key* is a separate setting: it is the modifier used by shortcuts such as <kbd>⌥M</kbd> for Monitor. It starts as <kbd>⌥</kbd>.

## If the shortcut does not work

Launch Muỗi from Applications and check the *open Muỗi* row. Pick a different shortcut if the one you chose already belongs to a launcher or another action. A feature shortcut cannot work while that feature is off.

Muỗi does not need Accessibility just to open apps. See [Privacy](privacy.md) for when it needs the permission. Next, learn [The list and its keys](list.md).
