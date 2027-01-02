# Settings

Press <kbd>⌘,</kbd> while LX1 is visible. Settings open in a window of their own. Close Settings to return to where you were in the launcher. If you opened Settings without the launcher, closing it does not open the launcher.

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

Close Settings and you are back where you opened them: in the launcher, with the words you typed and the row you had. Settings that you opened with a global shortcut or from the menu bar close to nothing.

After the last value comes the first, and before the first comes the last.

## Change the look or sound

Open the *Look* tab. Choose a [theme and appearance](look-and-sound.md#choose-a-theme-and-appearance). LX1 starts with Silver and follows the Mac’s light or dark appearance. The selection stays neutral.

![Settings with Theme and Appearance in the Colour card.](media/steps/look-style.webp "Use the arrows to step through the themes.")

In *Background*, choose *Glass* or *Solid* for the launcher. *Glass* is the default for every theme. The Settings window itself is always solid, and so is the row you are on in it.

Turn on [Glow](look-and-sound.md#preview-glow) to see the edges light up in the preview. Glow is off by default. A solid background hides the effect but keeps your choice.

To mute LX1, go to *General* → *Sound* and set *Actions* to *No sound*.

If *Background* still says *Glass* but the panel is solid, check the line under the name. macOS’s **Reduce Transparency** and **Increase Contrast** each make the panel solid without changing your saved choice. See [Look and sound](look-and-sound.md#choose-a-background) for how the theme and background work together.

Under *Window* → *Layout*, choose *Compact* to start with just the search bar. The preview stays below the controls as you scroll through *Look*.

Under *Size*, choose small, medium or large for the window, icons and text together, or [resize the launcher](look-and-sound.md#size-the-window). *Custom…* opens the launcher so that you can drag its edges. Press <kbd>↵</kbd> to save or <kbd>Esc</kbd> to cancel, and you are back in Settings.

[Show or hide the logo](look-and-sound.md#show-or-hide-the-logo) in the search bar and floating notes. *Logo size* sets its height to 34, 43 or 52 pt. Hiding the logo keeps your size.

![Compact is selected under layout. The preview at the bottom shows only the search bar.](media/steps/look-compact.webp "Move down to the icon controls to see how results will look once you type.")

Under *Icons*, [change app icon colour and size](look-and-sound.md#change-app-icons).

## Open LX1 at login

Turn on *General* → *macOS* → *Launch at login*. LX1 then starts hidden when you log in, ready for its shortcut. It is on unless you turn it off during setup.

LX1 must be in your Applications folder. If macOS asks, allow LX1 in *System Settings → General → Login Items*.

## Allow Accessibility

LX1 needs this permission to paste for you and to read selected text. In *General* → *macOS*, press *Allow*. System Settings opens with a card under it. Drag LX1 from the card into the list and turn it on. On macOS 27.3 or later, press **+** in the list and pick LX1, as the card says.

Once it is allowed, the same row opens System Settings for you to check. [Privacy](privacy.md) says what LX1 does with the permission.

Some system commands and Storage need a permission of their own: *Location*, *Bluetooth*, *Automation* or *Full Disk Access*. LX1 asks for each one when you use what needs it, and a card under System Settings shows what to turn on. See [Wi-Fi and Bluetooth](system-commands.md#wi-fi-and-bluetooth) and [The part that is not read](storage.md#the-part-that-is-not-read).

## Choose how LX1 tells you

When a function, a disk scan or a clean-up ends [in the background](functions.md#leave-it-in-the-background) while LX1 is closed, it tells you in one way. Choose it in *General* → *Notifications* → *When work ends*.

| Choice | What happens |
|---|---|
| *Strip* | LX1’s own bar shows for six seconds at the place of the search bar. Click it to open the result. This is the default. macOS is never asked for permission. |
| *macOS* | A notification that stays in Notification Center until you look at the result. |
| *Nothing* | LX1 stays quiet. |

With each of them, a failure and a result to read also wait in the [Background list](functions.md#leave-it-in-the-background) until you look at them.

![When work ends in General, with Strip, macOS and Nothing.](media/steps/release-1-6-0-notify.webp "LX1 tells you in one way, never in two.")

macOS asks for your permission when you choose *macOS*, and not before. Until you allow it, the strip tells you instead. If you said no, a *Permission* row comes below the choice and opens the switch in System Settings.

![macOS is chosen without its permission. The row below opens System Settings.](media/steps/release-1-6-0-notify-refused.webp "Until macOS lets LX1 notify you, the strip does.")

When you choose a different way, LX1 takes its notifications out of Notification Center. What you have not looked at stays in the Background list.

## Change a shortcut

1. Open the *Shortcuts* tab. Its three columns say where a shortcut works: *From any app*, *Inside LX1* and *On the selected row*. The keyboard below shows which letters are taken. Click a key beside *Hold* to see the letters for that key.

   ![Three columns of shortcuts over a keyboard. Clipboard is selected.](media/steps/settings-shortcuts.webp "Clipboard is selected with ⌥V.")

2. Click the keys of a shortcut, such as *Clipboard*, or select its row and press <kbd>↵</kbd>. LX1 now records. Press the keys you want or press <kbd>Esc</kbd> to cancel.
3. If LX1 reports a conflict with a command or a macOS shortcut, choose different keys. If LX1 cannot register or save the replacement, it keeps your previous shortcut.
4. For a shortcut under *From any app*, switch to another app and press the keys. Check that LX1 runs the command and the app you’re using does not respond. If both apps respond or LX1 doesn’t, try a different combination.

LX1 can’t detect every conflict. macOS can let two apps register the same shortcut. Registration alone doesn’t tell LX1 which app will receive the key press.

If you see *Shortcut limit reached (32)*, remove an unused global shortcut before trying again. To restore a feature shortcut, select its row in *Shortcuts* and press <kbd>⌫</kbd> twice. If it already has its default, the same two presses remove it instead.

For example, [Translate](translate.md) tries <kbd>⌥T</kbd> only if the feature is on, you have never set or removed its shortcut, and LX1 finds no conflict with your saved shortcuts.

To change the shortcut that brings up LX1, use *General* → *Open LX1*. The *Leader key*, also in *General*, is the modifier held with a letter for shortcuts such as <kbd>⌥M</kbd>. It starts as Option.

## Turn a feature on or off

Open the *Features* tab and click the switch of the feature, or select its row and press <kbd>↵</kbd>. Click its name for its options. A feature’s shortcut cannot open it while it is off.

Under *Features*, open [System commands](system-commands.md) to hide individual commands or set a *From any app* shortcut for each one. Turning a command off releases its shortcut.

See [Every shortcut](shortcuts.md) for the defaults and [Privacy](privacy.md) for what LX1 saves.
