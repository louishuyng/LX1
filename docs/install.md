# Install Muỗi

Install Muỗi with Homebrew or download the disk image from [GitHub Releases](https://github.com/louishuyng/muoi/releases/latest). You need an Apple silicon Mac with macOS 15 or later.

![After setup, open Shortcuts to review the keys that work from any app. Here Clipboard uses ⌥V.](media/steps/settings-shortcuts.webp)

## Install and launch

- **Homebrew:** run the command below, then launch Muỗi from Applications.
- **Disk image:** open the downloaded `.dmg`, drag Muỗi to Applications, then launch it from there.

```sh
brew install --cask louishuyng/muoi/muoi
```

## The first start

The first time you open Muỗi from Applications or with its shortcut, press <kbd>↵</kbd> for *Next* or <kbd>⌘S</kbd> to skip setup.

![The Muỗi intro window with Next and skip.](media/steps/intro-window.webp "Press ↵ to choose your shortcut.")

1. **Your shortcut.** Muỗi suggests <kbd>⌥Space</kbd>, or <kbd>⌥⇧Space</kbd> when you have Raycast or Alfred. Press any keys to change it.
2. **Try your shortcut.** The intro window dims. Press your shortcut to bring it back and confirm that the keys reach Muỗi. Press <kbd>esc</kbd> to go back. If the shortcut does not reach Muỗi within five seconds, record new keys or try once more.
3. **Leader key.** Pick the modifier for your shortcuts.
4. **Look.** Use <kbd>←</kbd> and <kbd>→</kbd> to preview each setting. Press <kbd>↵</kbd> to move to the next one or <kbd>esc</kbd> to go back.

   Choose Compact or Full, then a size. It sets the window, icons and text together. Text size changes only the text.

   ![The layout preview in Look.](media/steps/look-step-1.webp "Choose how the launcher opens.")

   Pick a mascot. Press <kbd>↵</kbd> to choose its place and size.

   ![Five mascot faces in the theme picker.](media/steps/look-step-4.webp "Select a face to change the theme.")

   Keep it on the *Corner* of the launcher, put it *In bar*, or choose *Hidden* to have the search bar to yourself. Press <kbd>↓</kbd> for its size. The preview shows it as large as it will be.

   ![The mascot step in Look, with a row for the place and a row for the size. The mascot looks over the corner of the launcher in the preview.](media/steps/look-step-5.webp "Press ↵ to continue to the colour style.")

   Preview *Graphite* (the default), *Espresso* or *Carbon* with <kbd>←</kbd> and <kbd>→</kbd>. The mascot stays the same.

   ![The colour style step in Look.](media/steps/look-step-6.webp "Press ↵ to continue to the selection colour.")

   Keep the selected row *Simple*, or choose *Mascot* to give it your mascot’s colour.

   Choose *Glass* or *Solid*. Glow applies only to glass.

   Set the icon colour and icon size.
5. **Where Muỗi may look for files.** Choose your home folder without Desktop, Documents and Downloads, all of it, only folders you choose, or nowhere. Muỗi reads names and dates, not what is inside.
6. **Suggestions.** Choose whether to show suggestions before you type.
7. **Launch at login.** Keep it on to have Muỗi ready as soon as you log in, or turn it off. Muỗi starts hidden.
8. **AI connection.** Connect an account or continue without one.
9. **Raycast.** If you have it, you can bring over quick links, snippets and scripts. See [Import from Raycast](import.md).

Press <kbd>⌘S</kbd> to skip the rest at any point. Unanswered questions wait at the top of the list. To see the intro again, search for *Onboarding*, or choose *General* → *Show the intro again* in settings. Muỗi keeps your answers unless you change them.

## Give Muỗi a shortcut

If you skipped that step, or want different keys:

1. In Muỗi, press <kbd>⌘,</kbd> for settings.
2. On the *General* tab, click the keys beside *Open Muỗi* and press the ones you want to use.
3. Close the window with <kbd>⌘W</kbd>, press the new shortcut, then type the name of an app and press <kbd>↵</kbd>.

The *Leader key* is a separate setting: it is the modifier used by shortcuts such as <kbd>⌥M</kbd> for Monitor. It starts as <kbd>⌥</kbd>.

## If the shortcut does not work

Launch Muỗi from Applications and check the *Open Muỗi* row. Pick a different shortcut if the one you chose already belongs to a launcher or another action. A feature shortcut cannot work while that feature is off.

Muỗi does not need Accessibility just to open apps. See [Privacy](privacy.md) for when it needs the permission. Next, learn [The list and its keys](list.md).
