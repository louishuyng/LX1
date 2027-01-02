# Install LX1

Install LX1 with Homebrew or download the disk image from [GitHub Releases](https://github.com/louishuyng/LX1/releases/latest). You need an Apple silicon Mac with macOS 15 or later.

![After setup, open Shortcuts to review the keys that work from any app. Here Clipboard uses ⌥V.](media/steps/settings-shortcuts.webp)

## Install and launch

- **Homebrew:** run the command below, then launch LX1 from Applications.
- **Disk image:** open the downloaded `.dmg`, drag LX1 to Applications, then launch it from there.

```sh
brew install --cask louishuyng/lx1/lx1
```

## The first start

The first time you open LX1 from Applications or with its shortcut, press <kbd>↵</kbd> for *Next* or <kbd>⌘S</kbd> to skip setup.

![The LX1 intro window with Next and skip.](media/steps/intro-window.webp "Press ↵ to choose your shortcut.")

1. **Your shortcut.** LX1 suggests <kbd>⌥Space</kbd>, or <kbd>⌥⇧Space</kbd> when you have Raycast or Alfred. Press any keys to change it.
2. **Try your shortcut.** The intro window dims. Press your shortcut to bring it back. The next page says that it works. Press <kbd>esc</kbd> to go back. If the shortcut does not reach LX1 within five seconds, record new keys or try once more.
3. **Leader key.** Pick the modifier for your shortcuts: <kbd>⌥</kbd>, <kbd>⌃⌥</kbd> or Hyper, which is all four modifiers.
4. **Look.** Eleven short pages set how LX1 looks. Use <kbd>←</kbd> and <kbd>→</kbd> to change the value and see it in the preview. Press <kbd>↵</kbd> for the next page or <kbd>esc</kbd> to go back.

   **Layout.** Choose *Full* to see the list as soon as LX1 opens, or *Compact* to start with the search bar alone.

   ![The Layout page of setup with a preview of the launcher.](media/steps/look-step-1.webp "Choose the full or compact layout.")

   **Size** and **Text size.** *Size* sets the window, the icons and the text together. *Text size* changes only the text.

   **Theme.** Step through the ten [built-in themes](themes.md#built-in-themes). Silver comes first.

   ![The Theme page of setup with the name of a theme and the launcher in its colours.](media/steps/look-step-4.webp "Press ← or → to see the next theme.")

   **Logo.** Set *Place* to *In bar* or *Hidden*. Press <kbd>↓</kbd> for *Size* and choose *Small*, *Medium* or *Large*.

   ![The Logo page of setup with a row for the place and a row for the size. The preview shows the logo in the search bar.](media/steps/look-step-5.webp "Choose the size of the logo in the search bar, or hide it.")

   **Google and Ask.** Choose whether the search bar shows their icons with the keys, only the icons, or neither.

   ![The Google and Ask page of setup. The search bar in the preview shows both icons with their keys.](media/steps/look-step-6.webp "Both shortcuts work with each choice.")

   **Appearance.** Follow macOS, or choose light or dark.

   **Background** and **Glass glow.** Choose *Glass* or *Solid*. The glow shows only on glass.

   **Icon colour** and **Icon size.** Choose when app icons appear in colour and how large icons are.
5. **Where LX1 may look for files.** Choose your home folder without Desktop, Documents and Downloads, all of it, only folders you choose, or nowhere. LX1 reads names and dates, not what is inside.
6. **Suggestions.** Choose whether to show suggestions before you type.
7. **Launch at login.** Keep it on to have LX1 ready as soon as you log in, or turn it off. LX1 starts hidden.
8. **When work ends.** Choose how LX1 tells you that work ended while it is closed: its own *Strip*, a *macOS notification*, or *Nothing*. Each shows an example. macOS asks for permission only if you choose its notifications.

   ![When work ends in the first start, with an example of the strip above the three choices.](media/steps/release-1-6-0-notify-step.webp "Press ↑ or ↓ to see an example of each.")
9. **AI connection.** Connect an account or continue without one.
10. **Raycast.** If you have it, you can bring over quick links, snippets and scripts. See [Import from Raycast](import.md).

Press <kbd>⌘S</kbd> to skip the rest at any point. Unanswered questions wait at the top of the list. To see the intro again, search for *Onboarding*, or choose *General* → *Show the intro again* in settings. LX1 keeps your answers unless you change them.

## Give LX1 a shortcut

If you skipped that step, or want different keys:

1. In LX1, press <kbd>⌘,</kbd> for settings.
2. On the *General* tab, click the keys beside *Open LX1* and press the ones you want to use.
3. Close the window with <kbd>⌘W</kbd>, press the new shortcut, then type the name of an app and press <kbd>↵</kbd>.

The *Leader key* is a separate setting: it is the modifier used by shortcuts such as <kbd>⌥M</kbd> for Monitor. It starts as <kbd>⌥</kbd>.

## If the shortcut does not work

Launch LX1 from Applications and check the *Open LX1* row. Pick a different shortcut if the one you chose already belongs to a launcher or another action. A feature shortcut cannot work while that feature is off.

LX1 does not need Accessibility just to open apps. See [Privacy](privacy.md) for when it needs the permission. Next, learn [The list and its keys](list.md).
