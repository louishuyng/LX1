# The list and its keys

Type a few letters to find an app, file, note or command. Move with the arrow keys and press <kbd>↵</kbd> to use the selected row.

![The main list finds Music from the letters mus.](media/steps/list-find.webp "The selected row opens with ↵.")

## Find and use a row

Scroll with a trackpad or mouse wheel. The list follows your movement immediately, even when you reverse direction. Use the arrow keys to glide from row to row.

- Search by name, or type a quick link’s alias or a [snippet’s](snippets.md) keyword to find it first. Try without accents if you do not have the right keyboard. A typo can still match some items.
- Type a sum or a unit conversion, such as `12*7`, to see its result in the list. See [Calculator](calculator.md).
- Type `/` to look for features rather than files or apps. For example, type `/monitor` and press <kbd>↵</kbd>.
- An app, file, note or quick link opens. A snippet is pasted where you were working. A feature or settings result takes you to its page. An extension opens its own screen. A function may ask for input before it runs.
- Type `/sys` to open [System commands](system-commands.md), including Wi-Fi networks, audio devices and Keep awake. *Lock screen* and *Sleep* act at once. *Trash* opens in Finder.
- Press <kbd>⌘G</kbd> to search in your browser or <kbd>⌘J</kbd> to ask a question. Both use the text in the search bar. By default, each icon shows your current shortcut as you type. Click an icon or use the matching row. You can [show just the icons or hide them](look-and-sound.md#google-and-ask-in-the-search-bar) without losing the rows or shortcuts.

## Choose an action

Press <kbd>⌘K</kbd> on a row, type to filter its actions, then press <kbd>↵</kbd>. Use any shortcut shown beside an action without opening the menu.

![The action menu for Music shows actions and shortcuts.](media/steps/list-actions.webp "⌘K shows the actions for this row.")

| Action | Default key |
|---|---|
| Move down or up | Arrow keys, <kbd>⌃J</kbd> or <kbd>⌃K</kbd> |
| Complete a name | <kbd>Tab</kbd> |
| Pin or unpin an app | <kbd>⌘P</kbd> |
| Show an app or file in Finder | <kbd>⌘↵</kbd> |
| Copy a path | <kbd>⇧⌘C</kbd> |
| Reset ranking for the selected learned result | <kbd>⌘R</kbd> |
| Reset all rankings | <kbd>⇧⌘R</kbd> |

## Uninstall an application

1. Select the app in LX1 and press <kbd>⌘K</kbd> → *Uninstall application…*. You can also type `uninstall applications` to browse apps or `uninstall Fieldnote` to filter by name, then press <kbd>↵</kbd>.
2. Leave the boxes empty to keep your data. Use the arrows or <kbd>Ctrl+J</kbd> and <kbd>Ctrl+K</kbd> to move. Press <kbd>Space</kbd> on *Select All* to toggle all eligible items, or on a single row to change just that item. The total includes the app and your choices.

   ![Fieldnote with no related files selected.](media/steps/fieldnote.webp "Only the app is selected. Review each path before adding any related files.")
3. Choose *Review*. Check the paths before confirming *Move to Trash*. A selected folder includes everything inside it. Go back to change your choices.
4. To remove it without the Trash, press <kbd>⌥⌘⌫</kbd> for *Delete…* on the last page of paths. LX1 asks once more. Press <kbd>⌥⌘⌫</kbd> again to delete, or <kbd>⌘↵</kbd> to use the Trash after all. There is no undo.

   ![LX1 asks before it deletes Fieldnote for good.](media/steps/uninstall-delete.webp "The second question says what cannot come back. Return does nothing here.")

If the app is open, press <kbd>↵</kbd> for *Quit and go on*. LX1 asks the app to quit, waits for it and then shows the review. It never forces the app to quit, so you can save your work first.

LX1 can move any app that is not running, except itself and the apps that macOS protects, such as Safari. For an app from the App Store, macOS may ask for your password. Such an app can only go to the Trash, so *Delete…* does not show. It is also missing when a file is locked.

LX1 keeps all related files when it cannot be sure whose they are. This happens when a second app has the same identifier, as a renamed copy does, when an app in your Applications folders cannot be read, and for apps from Apple.

If LX1 closes during a move, it shows a reminder the next time you open it. It never resumes the move automatically. Closing the reminder clears only the reminder, not the recovered files.

If a move stops, check the Trash and the original folder before trying again. Look for a folder starting with `LX1 Recovery` beside the original location. If the original name is free, move the item back to its original folder. If a new item has that name, keep both and compare them before deciding which to use. LX1 does not empty the Trash.

If a delete stops, LX1 says what is gone for good, what is partly deleted and what is still here. The rest goes back to its place, and you can review it again. If LX1 closed during the delete, look for the `LX1 Recovery` folder: it holds only what was left.

## Change what comes first

Pin an app to keep it near the top. A dot under its icon means that the app is open. Suggestions use what you open: a result you choose can rank higher next time you type the same letters. Reset its ranking if it keeps beating the result you want. To hide a quick link or function from the main search without deleting it, choose *Hide from search* in its action menu.

Change shortcuts in settings. If files are missing, see [Find a file](files.md). See [Privacy](privacy.md) for what LX1 remembers.
