# System commands

Search for one of the 22 commands by name, or type `/sys` and press <kbd>↵</kbd> to open *System commands*. The page lists every command that is on. Type there to filter them. No system command appears in Suggestions.

![The System commands page lists the commands, with Wi-Fi power, Audio output and more beside their current values.](media/steps/system-controls-page.webp "Type to filter, or move down the list.")

The right edge shows the current value when macOS provides it. A switch such as *Dark mode* changes on its row, without a page of its own.

The page has no shortcut until you give it one under *From any app* in *Settings* → *Shortcuts*. You can also type `system` in the main list to see the same commands among your results.

![System commands in the main list.](media/steps/system-controls-list.webp "The main list finds them too.")

## Choose commands and shortcuts

Open *Settings* → *Features*. On the *System commands* row, click the count and chevron in the *Shortcut* column. With the row selected, press <kbd>→</kbd> to expand it or <kbd>←</kbd> to collapse it. Choosing a command in Settings search expands the group for you.

![System commands expanded in Features, with a switch and shortcut on each command’s row.](media/steps/system-controls-settings.webp "Select a command to see what it does and what access it needs.")

Click a command’s name or use <kbd>↑</kbd> and <kbd>↓</kbd> to select it. The pane on the right explains what the command does and what access it needs.

Click the shortcut on the same row or press <kbd>↵</kbd> to record a shortcut that works in any app. No command has one by default. If the shortcut conflicts with another or LX1 cannot register it, your previous shortcut stays in place.

Turn off a command’s switch to hide it from the launcher. LX1 releases the shortcut but keeps it dimmed in the table. Turn off *System commands* to disable all commands and their shortcuts.

## Wi-Fi and Bluetooth

*Wi-Fi power* works without Location access. Press <kbd>↵</kbd> to turn Wi-Fi on. To turn it off, confirm first. This can disconnect calls and remote sessions. The row says *Unavailable* when macOS does not tell LX1 whether Wi-Fi is on.

*Wi-Fi networks* asks for Location access the first time you open it. Allow access to see nearby networks. Choose a network marked *Open* and confirm to join it. To join a secured one, press <kbd>↵</kbd> on it, type its password and press <kbd>↵</kbd> again. LX1 gives the password to macOS once and does not save it. If it is wrong, you can type it again. <kbd>Esc</kbd> goes back to the list.

![LX1 asks for the password of the network Paper Garden.](media/steps/system-controls-password.webp "The password shows as dots.")

A network for work or school also wants a name or a certificate. There <kbd>↵</kbd> opens the Wi-Fi settings of macOS, where you can join it.

The sign of a network shows how strong it is, and a lock means that it needs a password.

![Nearby networks with the current network marked.](media/steps/system-controls-wifi.webp "The network you are on is marked.")

*Bluetooth devices* asks for Bluetooth access when you open it. Choose a paired Bluetooth Classic device to connect. This does not pair new devices or select an audio profile. The picture shows the kind of device, and a blue dot means that it is connected.

After you answer either question, the list updates without a second press. Use <kbd>↓</kbd> and <kbd>↑</kbd> or your Move down and Move up shortcuts to choose a row. If you deny access, press <kbd>↵</kbd> on *Open System Settings*. It opens at *Privacy & Security* → *Location Services* or *Bluetooth*, with a card under the window that says what to turn on. The card follows the window when you move it.

![The card for Wi-Fi networks says to turn on LX1 in Location Services.](media/steps/permission-location.webp "The card sits under System Settings.")

LX1 checks for up to five minutes and returns to the list when access is on. *Stop* on the card ends the guide.

Press <kbd>⌘R</kbd> to scan again or refresh the device list. In <kbd>⌘K</kbd>, type to find *Scan again* or *Refresh*. The menu shows the shortcut for each action. Press <kbd>Esc</kbd> to return to the same row.

![The actions for an open network: Join and Scan again with ⌘R.](media/steps/system-controls-menu.webp "Each action has a shortcut that works without the menu.")

## Sound

- *Audio input* and *Audio output* change the default device. An app with its own device selection can keep using that device.
- *Mute input* and *Mute output* change the default device’s mute switch, if it has one. Input mute is not a privacy switch for every microphone.
- *Volume* offers 0–100% in steps of 10. Confirm before raising it to 80% or more.

If the default device lacks one of these controls, the row says *Fixed volume* or *No mute control*.

![Choosing a default audio device.](media/steps/system-controls-audio.webp "The current device is marked.")

## Keep awake

Choose 15 minutes, 30 minutes, 1 hour, 2 hours or *Until stopped*. LX1 prevents idle system sleep, not display sleep. Closing the launcher leaves the session running, and a row above the footer of the main list says that it is on. Press <kbd>⌘B</kbd> there, or choose *Keep awake* again, to stop it.

![Keep awake duration choices.](media/steps/system-controls-awake.webp "Choose when the session ends.")

Automatic updates wait while the session runs. Updating manually with <kbd>⌘U</kbd>, quitting LX1 or turning off the command ends the session. If LX1 crashes, macOS releases the request. LX1 never restores it on launch.

## Desktop and power

- *Dark mode* switches between light and dark. *Hide Dock* and *Hide menu bar* turn automatic hiding on or off. *Screen saver* starts the current saver. macOS may ask for Automation permission to control System Events. If you denied access, the command leads to *Privacy & Security* → *Automation*, with the same card under the window. Open LX1 in that list and turn on *System Events*. LX1 returns to the row and does not repeat the action.

  ![The card for Automation says to open LX1 in the list and turn on System Events.](media/steps/permission-automation.webp "Dark mode, Screen saver and the Dock need System Events.")

- *Sleep displays* puts the displays to sleep without putting the Mac to sleep.
- *AirDrop* opens the AirDrop window in Finder.
- *Restart*, *Shut down* and *Log out* appear only for the full command name or `system`. They ask first, even from a shortcut. Save your work, then select the action instead of *Cancel* and press <kbd>↵</kbd>.

## Eject disks

Choose a removable drive, check its name, then confirm. LX1 never forces an eject. If the disk is busy, close files on it and try again. If macOS times out or eject fails after unmounting, check the disk in Finder before unplugging it.

Only verified external, removable USB or SD disks with one plain FAT, exFAT or HFS volume appear. Use Finder for APFS, disk images and disks with several partitions. LX1 never offers the startup disk.

## Find the Trash

Type `trash` to find the Trash without deleting anything.

![The Trash row is selected in LX1’s results for “trash”.](media/steps/system-commands-trash.webp "Trash is selected in the launcher.")

## Lock or sleep

| Type | <kbd>↵</kbd> does this |
|---|---|
| `lock screen` | Locks the screen at once |
| `sleep` | Puts the Mac to sleep at once |

Sleep runs without confirmation. To lock, LX1 presses macOS’s own shortcut, <kbd>⌃⌘Q</kbd>, and needs the Accessibility permission for that. If LX1 asks for permission, press <kbd>↵</kbd> to open System Settings and allow it. LX1 does not lock the screen by itself afterwards: press <kbd>↵</kbd> on *Lock screen* again.

## Open or empty the Trash

Type `trash`. <kbd>↵</kbd> opens the Trash in Finder and deletes nothing. To empty it:

1. Press <kbd>⇧⌘⌫</kbd> on *Trash*, or choose *Empty…* from <kbd>⌘K</kbd>. The first time, macOS asks whether LX1 may control Finder.
2. LX1 counts what is there and asks, for example, *Delete 12 items for good?* Read the number.

   ![LX1 asks whether to delete 12 items for good and offers Esc to keep them.](media/steps/system-commands-confirm.webp "The confirmation shows an example count of 12. Esc keeps the items.")

3. Press <kbd>⇧⌘⌫</kbd> again to delete them, or <kbd>Esc</kbd> to keep them.

**There is no undo.** Deleted items leave the Trash and this Mac. <kbd>↵</kbd> does nothing on the question, and holding <kbd>⇧⌘⌫</kbd> does not answer it. If the number has changed by then, LX1 deletes nothing and asks again with the new one.

## When it does not work

| LX1 says | Do this |
|---|---|
| *Not allowed. see System Settings* | Allow LX1 to control Finder in System Settings, under **Privacy & Security** → **Automation** |
| *Finder took too long* | Look in the Trash before you try again. Finder may still be deleting, and a clean-up in Storage waits until it is done |
| *Could not run the command* | Try again. If it stays, open the Trash in Finder |
| *The Trash is empty* | Nothing |

Once Finder starts deleting, closing LX1 does not cancel it.

The <kbd>⇧⌘⌫</kbd> action on *Trash* cannot be reassigned. A shortcut you set for *Trash* only opens it. See [Privacy](privacy.md) for what LX1 reads and saves.
