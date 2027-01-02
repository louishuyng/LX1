# Privacy

LX1 has no server and collects nothing. Two features send what you select or type, *Improve* and *Ask*, and only after you connect an AI account: your ChatGPT account, or Claude with an API key of your own.

LX1 also asks GitHub every 15 minutes while running whether there is a newer version, and downloads it. After a failure it asks again in an hour, and it asks when you press *Check*. GitHub sees your IP address, as it does for any download. It never asks before you have read the line that says so, and *Update on its own* in settings, under *General*, turns it off.

![General settings show the installed version and the button for checking for updates.](media/steps/version-now.webp)

The extension store is one file on GitHub. LX1 asks for it when you open the store, and once a day while an extension from the store is on this Mac, again in an hour after a failure, and when you press *Check*. An install or an update downloads one zip from GitHub. GitHub sees your IP address, not what you type in the store. An extension you installed is updated on its own until you turn that off on its page in settings. It never is when the new version starts another program or says that it uses more: then LX1 waits for you.

| It sends | To | When |
|---|---|---|
| The text you selected, and how you want it changed | OpenAI, under your own ChatGPT plan | When you press <kbd>⌥I</kbd> while connected, or ask for another version |
| The question you typed, and up to 40,000 bytes of the questions and answers before it | The one you picked: OpenAI, under your own ChatGPT plan, or Anthropic, billed to your own API key | When you press <kbd>↵</kbd> in *Ask*, or <kbd>⌘J</kbd> on what you typed |
| Your Claude API key, and the question which models it can use | Anthropic | The key goes along with each question to Claude. The question about models goes when you connect the key, and when the model LX1 asks for is gone |
| What signing in to ChatGPT needs | OpenAI | When you connect, stay connected or sign out |
| The question which models your plan offers | OpenAI | Once each time LX1 starts, while *Improve* or *Ask* is on and ChatGPT is connected |

LX1 asks OpenAI not to store the request. What OpenAI does with it follows your ChatGPT settings, and what Anthropic does with it follows the terms of your API account. The AI sees only what the table says: no files, no screen, no other app. A Google search opens in your browser, which sends your words to Google. A quick link opens in the app you chose for it and hands over what you filled in. LX1 itself never loads a link, so it has no website icons.

| It reads | Why |
|---|---|
| The files of quick links and snippets, and the folder of scripts, that you choose under *Import from Raycast* | To show what can come over, before anything is taken. LX1 reads no other file or folder of Raycast, and changes none |
| The apps in your Applications folders, and which ones run | To list, open and quit them |
| The names of the fonts on your Mac | To list them on the appearance page |
| The names of files and folders where you let it look, and when the ones that fit your search were changed | For *Files*. The names stay in memory and are never saved. LX1 does not read what is in a file. It skips `Library` unless you choose a folder inside it, the libraries of Photos, Music and TV, hidden files, code packages and build folders |
| The names, sizes and dates of the files in your home folder, with Desktop, Documents, Downloads and `Library`, and of what is outside it on the same disk: `/Applications`, `/Library`, `/opt`, `/usr/local`, `/private` and `/Users` | To show what fills the disk. Only when you open *Storage*. Never what is in a file. The list stays in memory, is never saved and is sent nowhere. It goes 15 minutes after you leave, or after 12 hours when you ticked something in it |
| Which files under a cache, a build or an item you ticked are open, and in which app | For *Storage*, so that it leaves alone what is in use. Not kept |
| CPU, memory and disk use of running processes | For the monitor while it is open. Never saved |
| The text you selected, and the field it is in | For *Improve*, only when you press its key. Password fields are refused |
| Your [translation](translate.md), source text and language pair | Apple Translation processes the text on this Mac. LX1 asks macOS to download missing language packs only when you choose **Download**. LX1 never sends your text to an AI account. Apple may collect usage and performance data, including the app ID and language pair, [not the text](https://developer.apple.com/documentation/translation/translationsession). |
| The clipboard change count and when it changed | For *Translate*, including while LX1 is idle, only while *Translate* and *Use selected or copied text* are both on. LX1 reads only the count, not the clipboard contents. It keeps the count and a time in memory, never on disk, and drops both when you turn either option off |
| The selected text and the field it is in, or text you recently copied | For *Translate*, only when you open it and only while *Use selected or copied text* is on. The shortcut (⌥T if available, unless changed or removed) reads the selection first. If there is nothing selected or you open `/translate`, LX1 reads a copy only if it noticed the change within 60 seconds and has not already used it to fill Translate. It skips password fields and copies that an app marks as secret or temporary. It cannot recognise a password that you copied from anywhere else. The text stays on this Mac. Translate never writes to the source app, and it copies the result only when you ask |
| Which shortcuts macOS has taken | To warn you when a shortcut is not free, and to pass the keys that change your input source to macOS while you write in a note or a snippet. LX1 reads the list when it registers a shortcut, and while you write only again after the list changed. It saves and sends none of it |
| Whether LX1 opens at login | To show the switch in settings. macOS keeps the answer, not LX1 |
| Translate preferences | LX1 saves your source and target choices and the selection switch in local settings. It remembers the last source language for reverse translation only until you quit. |
| What you open from the panel, and what you typed for it, when that is 12 letters or fewer | For *Suggestions*. Shortcuts, the Dock and Google searches are not counted |
| When macOS last saw each app open | To have *Suggestions* before it has learned any. Read once an hour and never saved |
| The Markdown files in your notes folder, `~/Notes` until you choose another one | For *Notes*: when LX1 starts, each time the panel closes, and while a note or the list of notes is on screen. The text stays in memory for the search. The main list finds a note by its title only |
| A picture or a video that you copied, or its file in Finder | For *Notes*, only when you paste it into a note. LX1 puts a copy in `media` inside your notes folder and leaves the original alone |
| The Markdown files in `templates` inside your notes folder | For the templates of *Notes*: when LX1 starts, and while you work in Notes. They stay in memory and are never sent |
| The files in `~/.config/lx1/extensions` | For *Extensions*: the name of each one when the panel opens, and all its files right before it runs, to see whether they changed |
| Process IDs, start times and memory footprints for a running extension and its helpers | LX1 checks the 1 GiB limit on this Mac once a second, including while an action finishes after you leave. The worker uses start times to distinguish reused process IDs. It doesn’t read memory contents, save the samples or send them anywhere |
| The words you type in a list of an extension that searches by itself | The extension gets them, 0.12 s after you stop typing, and only while that list is open. The words in every list that LX1 searches stay in LX1 |
| One colour on your screen, the one you click | For an extension that you asked for a colour with a key press. macOS shows the picker, and the extension gets that one colour, never a picture of the screen or a permission. LX1 does not keep it |
| The files in `~/.config/lx1/functions`, up to 1 MB each, and the files that links there lead to | For *Functions*: when LX1 starts, each time the panel opens, when you make, import or remove one, and when a script turns out to have changed, to list them, and again right before one runs, to see whether it changed |
| The theme files in `~/.config/lx1/themes`, the first 50, up to 16 KB each | For your own themes: when LX1 starts with one of them on, and each time Settings opens. They are never sent |
| The clipboard, or the text you selected | For a quick link or a snippet that asks for `{clipboard}` or `{selection}`, and for a quick link that you run by its own shortcut. Only at that moment |
| The keys you press, in every app | Only after you turn on "fill in while you type" for snippets. It is off until then. LX1 compares the last letters, 32 at most, with your keywords. They stay in memory until the next space, click or change of app, and are never saved or sent. LX1 hears nothing in password fields, and stops listening in 1Password, Passwords, Keychain Access, Bitwarden and the apps you add |
| The letters right before the caret, as many as the keyword has | Only when a keyword fits, to erase exactly what stands there |
| Where the caret stands, as a number | Only when a keyword fits, until its text stands there |
| What you copy, and the app you copied it from. For an image file, the image and its name | For the clipboard history, only after you choose *Start saving* |

| It stores | Where |
|---|---|
| Pinned apps, shortcuts, options, the look you chose, window size and position, and that the intro is over | macOS defaults, `sh.lx1.app`. Some settings use [separate lists](adr/0004-keep-new-settings-separate.md) in the same place. |
| The last 16 emoji you pasted, and the skin tone you chose | macOS defaults, `sh.lx1.app` |
| The clipboard history: the last 300 items, or the number you chose, and the clips you pinned | `~/Library/Application Support/sh.lx1.app/clipboard`, readable by your account only |
| Your notes, as Markdown files | `~/Notes`, or the folder you chose. LX1 makes it when you write the first note |
| Where the floating note stood, its size, and the name of its file | macOS defaults, `sh.lx1.app` |
| Which extensions you allowed to run, with a fingerprint of their files, and for each one its version, its shortcut and whether it is on | macOS defaults, `sh.lx1.app` |
| What you set for an extension, such as a place or a switch | The `extensionSettings` list in macOS defaults, `sh.lx1.app`. That extension gets them each time it runs. Removing it deletes them |
| A secret setting you give an extension, such as a token | LX1 keeps it in macOS Keychain on this Mac (`sh.lx1.app.extension`), without iCloud sync. Defaults hold only its name. LX1 does not log it, save it in a file or send it over the network. Only the approved extension receives it. **The extension can send it anywhere.** Check its README before typing. Removing it through LX1 asks Keychain to delete the secret |
| A Keychain deletion that macOS refused | `extensionKeychainRemovals` in macOS defaults holds only the extension id and field name. LX1 reports the failure and retries at startup. The old token stays unavailable, even after reinstalling. Saving a replacement cancels that retry only after Keychain accepts it |
| Hidden [system commands](system-commands.md) and the shortcuts you assigned, by command ID | The `systemCommands` list in macOS defaults, `sh.lx1.app` |
| Which functions may run, with a fingerprint of each script, which ones you hid from search, and their shortcuts | macOS defaults, `sh.lx1.app` |
| The last list of the extension store, with its icons and the size of its window | `store` in the same folder as the clipboard history |
| The extensions, and what each one saves for itself | `~/.config/lx1/extensions` and `~/.config/lx1/extension-data` |
| Your functions | `~/.config/lx1/functions`. *New function* writes a script there and never replaces one |
| Your own themes | `~/.config/lx1/themes`. The theme editor writes a file there when you save, and moves one to the Trash only when you ask |
| Your quick links, how often and when each was opened | `links/index.json` in the same folder. Not what you filled in |
| Your snippets, how often and when each was used. Not what you filled in | `snippets/index.json` in the same folder |
| Whether snippets fill in while you type, and the apps where LX1 does not listen | macOS defaults, `sh.lx1.app` |
| What it learned for suggestions: at most 200 apps, features, settings, actions, extensions, functions, quick links, snippets, notes and files you opened from the panel. A note or a function goes by the name of its file. A single use fades within a month | `suggestions` in the same folder |
| The last text you replaced, before and after, and the app it was in, until LX1 sees that the new one arrived | `improve/last.json` in the same folder |
| Your ChatGPT sign-in | macOS Keychain, `sh.lx1.app.chatgpt` |
| Your Claude API key | macOS Keychain, `sh.lx1.app.claude` |
| Which AI *Ask* uses, and whether a Claude key is saved | macOS defaults, `sh.lx1.app` |
| The email and ID of the ChatGPT accounts you connected, also after you disconnect, and a random ID for this Mac, which OpenAI gets when you sign in | macOS defaults, `sh.lx1.app` |

A note is saved 0.7 s after the last key. If another app changed the file in the meantime, your text goes to a file of its own beside it, and both stay. A note you delete goes to the Trash.

Undo history can include words you erased. LX1 keeps it in memory for [up to 12 closed notes](notes.md#undo-after-closing-a-note), with a shared 4 MiB limit. It never saves the history to a file or sends it anywhere. Quitting LX1 clears it.

An extension is a program of its own. It can read your files and go online, and this page does not cover what it does. A person reads each one before it is in the store. What it says it uses is its maker's word, which LX1 shows and cannot enforce. LX1 gives it none of its own permissions, and never your clipboard, the text you selected or a token that you did not give it.

A function is a script of your own, and it runs as you. It can read your files and go online, and this page does not cover what it does. LX1 asks before the first run of a script that it did not write itself, and again when any script changed. A function gets what you filled in and none of LX1's own permissions, and never your clipboard, the text you selected or a token. What you filled in and what the script printed stay in memory, at most until you quit LX1, and LX1 never saves them. The one line that a [notification](#notifications) can show is the exception, because macOS keeps it. A password is dropped when the run starts, but while the script runs, every account on this Mac can read it.

When the launcher loses the keyboard, LX1 checks whether a macOS permission window is on screen. It checks the app in front and the window owners of system prompts, not the text of the questions or your answers. It saves nothing. The check stops when the question goes away, you leave the launcher or the wait times out.

## Notifications

LX1 gives a notification to macOS only if you choose *macOS* in [*General* → *Notifications*](settings.md#choose-how-lx1-tells-you) or during setup. With *Strip*, which is the default, and with *Nothing*, no result leaves LX1. For a function it holds the name, the last line it printed, up to 120 characters, and how long it took. For a scan or a clean-up in *Storage* it holds totals and the time, never the name of a file. *Keep awake* never sends one. It stays on this Mac, in Notification Center. macOS can also show it on the lock screen, depending on your settings there.

For a function that asks for a password, the notification holds only the name, the result and the time, never what it printed. LX1 cannot tell when a different function prints something secret. Give such a script a last line that you do not mind seeing on screen.

LX1 takes a notification away once you have seen the result. It takes away all that are left when you choose a different way and when it starts. It needs the permission of macOS, and asks for it only when you choose *macOS*. Without it, LX1 sends none and the strip tells you.

What you ask and what the AI answers are never saved. Closing the panel forgets them. Leaving *Translate* also discards its text and selection. It does not use the recovery file for *Improve*. Copy and paste in the editor use the system clipboard only when requested.

The clipboard history is not encrypted. LX1 skips what an app marks as secret or temporary, as password managers do. It cannot recognise a password that you copied from anywhere else. To delete one item, press <kbd>⌘⌫</kbd>. To delete all of them, press <kbd>⌘K</kbd> and choose *Delete everything*.

LX1 pauses clipboard history while an extension secret field has focus. That does not remove a token you copied before entering the field. LX1 hides standard error from an extension that received a saved secret.

**Remove an extension through LX1.** Deleting its folder in Finder can leave its token in Keychain. To remove it yourself, open Keychain Access, search for `sh.lx1.app.extension`, check that the account is the intended `extension-id/field-id`, and delete only that entry. Revoke the token with its provider if the extension should no longer have access.

When you choose *Uninstall application…*, LX1 checks whether the app is running or installed twice. It checks the app’s signature and reads file names, sizes, ownership and change times in the app and matching locations under your Library: Application Support, Caches, Preferences, Logs and Containers. A matching identifier does not prove which app created a file. Related items start unchecked. LX1 does not send this list anywhere.

Before a confirmed move, LX1 writes a single `1`, or a `2` when you chose to delete for good, to `~/Library/Application Support/sh.lx1.app/uninstall/uninstallPending`. The flag contains no app name, path or file contents. LX1 removes it when the result is known. If the result is uncertain, the flag stays until you dismiss the recovery reminder. LX1 never retries a move on startup.

Only after you confirm, LX1 moves each selected item into a private folder named `LX1 Recovery` followed by a unique identifier beside the original item. It checks the item again before sending it to the Trash. When you choose *Delete…* and confirm it a second time, LX1 deletes that checked item instead, and never follows a link out of it. If it cannot safely put an item back, the folder stays there for [manual recovery](list.md#uninstall-an-application).

Some apps, such as those from the App Store, take an administrator’s password to move. LX1 then gives Finder the path of the app, and macOS asks you for the password. LX1 never sees it. Such an app cannot go through a recovery folder first, so LX1 checks it right before the move and compares what arrived in the Trash.

[System commands](system-commands.md) read the state of visible controls. These can include the default audio device name, volume, mute, Wi-Fi power and desktop settings. Changing the input or muting it does not record audio. LX1 asks for Automation permission to control System Events only when you use a command that needs it, such as *Dark mode*, *Hide Dock*, *Hide menu bar* or *Restart*.

Only opening *Wi-Fi networks* requests Location access to read nearby network names, identifiers, security and signal strength. LX1 does not request coordinates. Wi-Fi power works without this permission. LX1 joins an open network after you confirm. For a secured one it asks for the password, and only after you chose that network. It keeps the password in memory until you press <kbd>↵</kbd>, gives it to macOS once and forgets it. It does not write it to disk, put it in the Keychain or read one that is saved there. Going back or closing LX1 forgets what you typed. *Bluetooth devices* requests Bluetooth access for paired device names, identifiers, connection status and the kind of each device, such as keyboard or headphones. The kind only chooses the picture beside the name, and LX1 reads it only while this list is open. *Eject disks* checks mounted volumes and hardware identifiers to verify the selected drive. These lists stay on the Mac. LX1 discards them when you leave and does not write them to disk.

While the permission card follows System Settings, LX1 keeps the return page, search text and selection in memory. When the guide opens, LX1 saves only a page identifier and a five-minute deadline in `permissions/return` in case macOS asks you to quit and reopen. The file contains no query, file path, network or device name. LX1 removes it when the guide ends or on the next launch, ignores expired or unknown pages and never repeats an action.

*Keep awake* holds a macOS power assertion and keeps its deadline in memory until it stops. It does not save a session to resume after launch.

*Storage* reads nothing until you open it. Then it reads your home folder and what is outside it on the same disk. For Desktop, Documents and Downloads macOS asks you first, and a folder you decline stays closed. Without Full Disk Access it does not open what macOS would ask about beyond those three: the libraries of Photos, Music and TV, the data that apps keep for themselves, Mail, Messages, calendars, contacts, iCloud Drive and iPhone backups. It never fetches a file that is only in iCloud. What is outside your home folder, and most of `Library`, is shown and can never be cleared here. It clears only what you ticked and then confirmed, one item at a time, through the same private `LX1 Recovery` folder and with the same check as above. It never follows a link and never leaves the disk that a folder is on. No list of files is written to disk, also not during a clean-up. If you quit LX1 during one and the item it was at is left in part or in a recovery folder, LX1 writes a single `1` to `~/Library/Application Support/sh.lx1.app/storage/clearPending`. It holds no name or path, and goes when you have opened the reminder.

To empty the Trash, LX1 asks Finder to count what is in it and to empty it. If that takes longer than two minutes, LX1 goes on asking for the count until Finder is done. macOS asks you first. LX1 does not see the names.

LX1 needs the Accessibility permission to read the text you selected, to press <kbd>⌘V</kbd> for you, and to press <kbd>⌃⌘Q</kbd> when you lock the screen. With "fill in while you type" on, LX1 also uses it to hear the keys and to write the snippet. An app that does not mark a field as a password gives LX1 no way to know. Add that app to the ones where LX1 does not listen. It pastes the snippet through your clipboard, and puts back what was there. Some apps do not say what is selected. There LX1 presses <kbd>⌘C</kbd>, reads the text, and puts your clipboard back. *Improve* and *Translate* both do this. Without the permission, <kbd>↵</kbd> copies and you paste. LX1 asks for it the first time you paste a clip, a snippet or an emoji, improve a text, or lock the screen. *Not now* is remembered for clips, and *Improve* asks again. Translate also shows a permission prompt on opening if *Use selected or copied text* is on and access is missing. You can continue without a selection. Before it asks macOS, it clears its own old entry in that list, because an entry from another build looks on and does not work. While its card waits for your yes, LX1 asks macOS where the window of System Settings is, so that the card can hang under it. It keeps the position of that window only, in memory, until the card closes.

When the languages of *Translate* are installed, LX1 has macOS translate the word “OK” once, so that your first translation is quick. Nothing leaves this Mac.

*Files* asks once where it may look: in your home folder without Desktop, Documents and Downloads, in all of it, only in folders you choose, or nowhere. LX1 reads no file names until you answer. It remembers your answer.

For Desktop, Documents and Downloads, macOS asks you too. LX1 reads the names and when files changed, keeps them in memory, and sends them nowhere. A folder you chose is named in macOS defaults, `sh.lx1.app`. You can change the answer in settings. *Files* never needs Full Disk Access. The one place that can use it is *Storage*: it offers it when you open the part of the disk that macOS keeps closed, and shows how large Mail, Messages, iPhone backups and the data of apps are. LX1 does not read what is in them and clears nothing there. Everything works without it, and you can turn it off in System Settings at any time. Turning *Files* off drops every name from memory.

Turning *Use Caps Lock as ⌥* on in settings changes one key for the whole Mac until LX1 quits. If another app already changes keys, LX1 leaves them alone.

To make LX1 forget what it learned, press <kbd>⌘K</kbd> and choose *Reset all rankings*. Turning *Suggestions* off stops the learning and keeps the file.

To disconnect an AI, press <kbd>⌘,</kbd> and open *AI account*. Press <kbd>↵</kbd> on *Account* for ChatGPT, or on *API key* for Claude. This deletes the sign-in or the key from the Keychain. Do this before you delete LX1, because the commands below do not touch the Keychain.

To delete everything else it stored except your notes, quit LX1 and run:

```sh
defaults delete sh.lx1.app
rm -r ~/Library/Application\ Support/sh.lx1.app
rm -f ~/Library/Application\ Support/sh.lx1.app-chatgpt.lock
```

Your extensions, functions and themes are in `~/.config/lx1`. Delete that folder too when you need none of them.

## The website

The website lx1.sh has no analytics. Cloudflare delivers it and GitHub hosts it, so both see the address of your connection, as with any website. The home page also asks GitHub for the latest version number.
