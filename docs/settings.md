# Settings

Press <kbd>⌘,</kbd> while Muỗi is visible. Settings open in a window of their own, which stays open while you use the launcher or a different app.

![The Settings window with six tabs. Shortcuts is open.](media/steps/settings-index.webp "Click a tab, or press ⌘F to search every page.")

The window has six tabs: *General*, *Look*, *Features*, *Shortcuts*, *Extensions* and *AI account*. *Features* and *Extensions* list each one in a table with its switch and shortcut. Click a name to see its options on the right. In a narrow window the options replace the table, and a click on the tab brings the table back.

## Find a setting

The search field is in the middle of the bar at the top. Click it, or press <kbd>⌘F</kbd> or <kbd>/</kbd>, and type what you want to change, such as `sound`. Press <kbd>↵</kbd> to go to the selected match. This does not change the setting.

## Use the keyboard

| Key | What it does |
|---|---|
| <kbd>↓</kbd>, <kbd>↑</kbd> | Move through the rows. From the first row, <kbd>↑</kbd> reaches the tabs |
| <kbd>←</kbd>, <kbd>→</kbd> | Change the tab or the value. In a table, <kbd>→</kbd> enters the options and <kbd>←</kbd> goes back |
| <kbd>↵</kbd> | Turn the row on or off, record its shortcut or press its button |
| <kbd>⌫</kbd> | Restore the default, when the footer offers it |
| <kbd>⌘F</kbd> or <kbd>/</kbd> | Search the settings |
| <kbd>Esc</kbd> | Clear the search, then close the window |
| <kbd>⌘W</kbd> | Close the window |

After the last value comes the first, and before the first comes the last.

## Change the look or sound

Open the *Look* tab. Under *Colour*, choose a mascot in *Theme*. In *Colour style*, choose *Graphite* (the default), *Espresso* or *Carbon*. This changes the colours without switching mascots.

![Three colour style tiles in Look, with graphite chosen.](media/steps/look-style.webp "Click a tile. The preview at the bottom shows it at once.")

*Selection colour* is *Simple* and neutral at first. Choose *Mascot* to give the selected row your mascot’s colour.

In *Background*, choose *Glass* or *Solid* for the launcher. *Glass* is the default for all five themes. The Settings window itself is always solid, and so is the row you are on in it.

Turn on [Glow](look-and-sound.md#preview-glow) to see the edges light up in the preview. Glow is off by default. A solid background hides the effect but keeps your choice.

To mute Muỗi, go to *General* → *Sound* and set *Actions* to *No sound*.

If *Background* still says *Glass* but the panel is solid, check the line below the row. macOS’s **Reduce Transparency** and **Increase Contrast** each make the panel solid without changing your saved choice. See [Look and sound](look-and-sound.md#choose-a-background) for how the theme and background work together.

Under *Window* → *Layout*, choose *Compact* to start with just the search bar. The preview stays below the controls as you scroll through *Look*.

Under *Size*, choose small, medium or large for the window, icons and text together, or [resize the launcher](look-and-sound.md#size-the-window). *Custom…* opens the launcher so that you can drag its edges. Press <kbd>↵</kbd> to save or <kbd>Esc</kbd> to cancel, and you are back in Settings.

*Mascot* sets where your mascot sits at the search: on the *Corner* of the launcher (the default), *In bar* or *Hidden*. *Mascot size* makes it small, medium or large. See [Choose where the mascot sits](look-and-sound.md#choose-where-the-mascot-sits).

![Compact is selected under layout. The preview at the bottom shows only the search bar.](media/steps/look-compact.webp "Move down to the icon controls to see how results will look once you type.")

Under *Icons*, [change app icon colour and size](look-and-sound.md#change-app-icons).

## Open Muỗi at login

Turn on *General* → *macOS* → *Launch at login*. Muỗi then starts hidden when you log in, ready for its shortcut. It is on after a new installation unless you turn it off during setup. An upgrade leaves it off.

Muỗi must be in your Applications folder. If macOS asks, allow Muỗi in *System Settings → General → Login Items*.

## Allow Accessibility

Muỗi needs this permission to paste for you and to read selected text. In *General* → *macOS*, press *Allow*. System Settings opens with a card under it. Drag Muỗi from the card into the list and turn it on. On macOS 27.3 or later, press **+** in the list and pick Muỗi, as the card says.

Once it is allowed, the same row opens System Settings for you to check. [Privacy](privacy.md) says what Muỗi does with the permission.

Some system commands and Storage need a permission of their own: *Location*, *Bluetooth*, *Automation* or *Full Disk Access*. Muỗi asks for each one when you use what needs it, and a card under System Settings shows what to turn on. See [Wi-Fi and Bluetooth](system-commands.md#wi-fi-and-bluetooth) and [The part that is not read](storage.md#the-part-that-is-not-read).

## Allow notifications

Muỗi can tell you in Notification Center that a function, a disk scan or a clean-up ended [in the background](functions.md#leave-it-in-the-background). macOS asks you once, the first time it matters. To change your answer later, open *General* → *macOS* → *Notifications*, which leads to the switch in System Settings.

## Change a shortcut

1. Open the *Shortcuts* tab. Its three columns say where a shortcut works: *From any app*, *Inside Muỗi* and *On the selected row*. The keyboard below shows which letters are taken. Click a key beside *Hold* to see the letters for that key.

   ![Three columns of shortcuts over a keyboard. Clipboard is selected.](media/steps/settings-shortcuts.webp "Clipboard is selected with ⌥V.")

2. Click the keys of a shortcut, such as *Clipboard*, or select its row and press <kbd>↵</kbd>. Muỗi now records. Press the keys you want or press <kbd>Esc</kbd> to cancel.
3. If Muỗi reports a conflict with a command or a macOS shortcut, choose different keys. If Muỗi cannot register or save the replacement, it keeps your previous shortcut.
4. For a shortcut under *From any app*, switch to another app and press the keys. Check that Muỗi runs the command and the app you’re using does not respond. If both apps respond or Muỗi doesn’t, try a different combination.

Muỗi can’t detect every conflict. macOS can let two apps register the same shortcut. Registration alone doesn’t tell Muỗi which app will receive the key press.

If you see *Shortcut limit reached (32)*, remove an unused global shortcut before trying again. To restore a feature shortcut, select its row in *Shortcuts* and press <kbd>⌫</kbd> twice. If it already has its default, the same two presses remove it instead.

For example, [Translate](translate.md) tries <kbd>⌥T</kbd> only if the feature is on, you have never set or removed its shortcut, and Muỗi finds no conflict with your saved shortcuts.

To change the shortcut that brings up Muỗi, use *General* → *Open Muỗi*. The *Leader key*, also in *General*, is the modifier held with a letter for shortcuts such as <kbd>⌥M</kbd>. It starts as Option.

## Turn a feature on or off

Open the *Features* tab and click the switch of the feature, or select its row and press <kbd>↵</kbd>. Click its name for its options. A feature’s shortcut cannot open it while it is off.

Under *Features*, open [System commands](system-commands.md) to hide individual commands or set a *From any app* shortcut for each one. Turning a command off releases its shortcut.

See [Every shortcut](shortcuts.md) for the defaults and [Privacy](privacy.md) for what Muỗi saves.
