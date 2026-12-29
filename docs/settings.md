# Settings

Press <kbd>⌘,</kbd> while Muỗi is visible. Type what you want to change or select a page such as *shortcuts*.

![Shortcuts is highlighted in the list of Settings pages.](media/steps/settings-index.webp "Select Shortcuts in Settings.")

Click **‹** or **›** beside a value, or press <kbd>←</kbd> or <kbd>→</kbd>. After the last option comes the first, and before the first comes the last. Press <kbd>Esc</kbd> to go back.

## Change the look or sound

Select *look* and press <kbd>↵</kbd>. Under *colour*, choose a mascot in *theme*. Move to *colour style* and press <kbd>←</kbd> or <kbd>→</kbd> to preview *graphite* (the default), *espresso* or *carbon*. This changes the colours without switching mascots.

![The colour style control in Look.](media/steps/look-style.webp "Use the arrows beside the style name to change it.")

Select *background* to switch between *glass* and *solid*. *Glass* is the default for all five themes.

Turn on [Glow](look-and-sound.md#preview-glow) to see the edges light up in the live preview. Glow is off by default. A solid background hides the effect but keeps your choice.

To mute Muỗi, go to *general* → *sound* and set *actions* to *no sound*.

If *background* still says *glass* but the panel is solid, check the line below the row. macOS’s **Reduce Transparency** and **Increase Contrast** each make the panel solid without changing your saved choice. See [Look and sound](look-and-sound.md#choose-a-background) for how the theme and background work together.

Under *window* → *layout*, choose *compact* to start with just the search bar. The preview stays below the controls as you scroll through *look*.

Under *window size*, choose a preset or [resize the window](look-and-sound.md#size-the-window). In *custom…*, drag an edge and press <kbd>↵</kbd> to save or <kbd>Esc</kbd> to cancel. Outside the editor, releasing the edge saves the size immediately.

![Compact is selected under layout. The preview at the bottom shows only the search bar.](media/steps/look-compact.webp "Move down to the icon controls to see how results will look once you type.")

Under *motion*, [show or hide the mosquito](look-and-sound.md#show-or-hide-the-mosquito). Under *icons*, [change app icon colour and size](look-and-sound.md#change-app-icons).

## Change a shortcut

1. Select *shortcuts* and press <kbd>↵</kbd>. Shortcuts are grouped by where they work: *from any app*, *inside Muỗi* and *on the selected row*.

   ![The Shortcuts pane highlights Clipboard and shows the Change action.](media/steps/settings-shortcuts.webp "Clipboard is selected with ⌥V.")

2. Select a shortcut, such as *clipboard*, and press <kbd>↵</kbd> to record. Press the keys you want or press <kbd>Esc</kbd> to cancel.
3. If Muỗi reports a conflict with a command or a macOS shortcut, choose different keys. If Muỗi cannot register or save the replacement, it keeps your previous shortcut.
4. For a shortcut under *from any app*, switch to another app and press the keys. Check that Muỗi runs the command and the app you’re using does not respond. If both apps respond or Muỗi doesn’t, try a different combination.

Muỗi can’t detect every conflict. macOS can let two apps register the same shortcut. Registration alone doesn’t tell Muỗi which app will receive the key press.

If you see *shortcut limit reached (32)*, remove an unused global shortcut before trying again. To restore a feature shortcut, select its row in *shortcuts* and press <kbd>⌫</kbd> twice. If it already has its default, the same two presses remove it instead.

For example, [Translate](translate.md) tries <kbd>⌥T</kbd> only if the feature is on, you have never set or removed its shortcut, and Muỗi finds no conflict with your saved shortcuts.

To change the shortcut that brings up Muỗi, use *general* → *open Muỗi*. The *leader key*, also in *general*, is the modifier held with a letter for shortcuts such as <kbd>⌥M</kbd>. It starts as Option.

## Turn a feature on or off

Select the feature in settings and press <kbd>↵</kbd> to toggle it. If the footer shows *→ options*, press the right arrow for that feature’s settings. A feature’s shortcut cannot open it while it is off.

See [Every shortcut](shortcuts.md) for the defaults and [Privacy](privacy.md) for what Muỗi saves.
