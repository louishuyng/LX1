# System commands

Lock the screen, put the Mac to sleep or empty the Trash from the main list. Type `lock screen`, `sleep` or `empty trash`. To find the Trash without deleting anything, type `trash` and select the *Trash* row.

![The Trash row is selected in Muỗi’s results for “trash”.](media/steps/system-commands-trash.webp "Trash is selected in the launcher.")

## Lock or sleep

| Type | <kbd>↵</kbd> does this |
|---|---|
| `lock screen` | Locks the screen at once |
| `sleep` | Puts the Mac to sleep at once |

Sleep runs without confirmation. To lock, Muỗi presses macOS’s own shortcut, <kbd>⌃⌘Q</kbd>, and needs the Accessibility permission for that. If Muỗi asks for permission, press <kbd>↵</kbd> to open System Settings and allow it. Muỗi does not lock the screen by itself afterwards: press <kbd>↵</kbd> on *lock screen* again.

## Open or empty the Trash

Type `trash`. <kbd>↵</kbd> opens the Trash in Finder and deletes nothing. To empty it:

1. Press <kbd>⇧⌘⌫</kbd> on *Trash*, or choose *empty…* from <kbd>⌘K</kbd>. The first time, macOS asks whether Muỗi may control Finder.
2. Muỗi counts what is there and asks, for example, *Delete 12 items for good?* Read the number.

   ![Muỗi asks whether to delete 12 items for good and offers Esc to keep them.](media/steps/system-commands-confirm.webp "The confirmation shows an example count of 12. Esc keeps the items.")

3. Press <kbd>⇧⌘⌫</kbd> again to delete them, or <kbd>Esc</kbd> to keep them.

**There is no undo.** Deleted items leave the Trash and this Mac. <kbd>↵</kbd> does nothing on the question, and holding <kbd>⇧⌘⌫</kbd> does not answer it. If the number has changed by then, Muỗi deletes nothing and asks again with the new one.

## When it does not work

| Muỗi says | Do this |
|---|---|
| *not allowed. see System Settings* | Allow Muỗi to control Finder in System Settings, under **Privacy & Security** → **Automation** |
| *Finder took too long* | Look in the Trash before you try again. Finder may still be deleting |
| *could not run the command* | Try again. If it stays, open the Trash in Finder |
| *the Trash is empty* | Nothing |

Once Finder starts deleting, closing Muỗi does not cancel it.

## Limits

Muỗi has no command to restart, shut down, log out or change the volume. The three commands have no shortcut of their own, and <kbd>⇧⌘⌫</kbd> on *Trash* cannot be changed. They never appear among the suggestions, so *sleep* cannot move to the front of an empty list.

Finder tells Muỗi how many items are in the Trash, not their names. Muỗi saves nothing about these commands. To turn them off, open settings with <kbd>⌘,</kbd> and use the switch of *system commands* under *features*. See [Privacy](privacy.md) for the permissions Muỗi uses.
