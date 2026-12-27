# Notes

Type `/notes` and press <kbd>↵</kbd>, then press <kbd>⌘N</kbd> to write a note. Type a heading on the first line and write the note below it. Muỗi saves as you write, to a Markdown file in `~/Notes` by default.

![The Tea time note is open in the panel with an unchecked Buy tea task.](media/steps/notes-write.webp "Open the selected note in the panel.")

## Write and find notes

Use Markdown for headings, lists, code and Mermaid flowcharts. Write `- [ ] Buy tea` to make a task, then click its checkbox to mark it done. Search from `/notes` to match titles or body text. The main list finds notes by title only.

In the notes list, <kbd>↵</kbd> opens the note on a page by default. Press <kbd>⌘↵</kbd> to float it in its own window. From another app, press <kbd>⌥N</kbd> to open Notes. If *open notes as* is set to *floating*, the shortcut shows or hides the last floating note instead.

![The notes list has Tea time selected.](media/steps/notes-list.webp "Press ↵ to open the selected note.")

| Action | Default key |
|---|---|
| New note | <kbd>⌘N</kbd> |
| Float, or page | <kbd>⌘↵</kbd> |
| Find a note from the floating window | <kbd>⌘P</kbd> |
| Copy the selected note’s path | <kbd>⇧⌘C</kbd> |
| Move a note to Trash | <kbd>⌘⌫</kbd> |

Use <kbd>⌘K</kbd> on a note in the list to see its actions. Confirm before moving a note to Trash. If you have typed search words, use the menu rather than relying on the delete shortcut.

## Settings and saving

Under *notes* in settings, choose the folder and whether notes open as *page* or *floating*. If you choose *floating*, <kbd>⌘↵</kbd> opens a list result on a page instead. The floating window fits its text by default until you resize it. You can change the shortcuts in settings.

![A floating Tea time note with Buy tea unchecked.](media/steps/notes-float.webp "An example of a floating note.")

Muỗi reads up to 2,000 Markdown files directly in the notes folder. If you edit the same file in another app while Muỗi is editing it, *kept both, yours is …* means Muỗi saved its copy under a new name. If it says *could not write to the folder*, check whether the folder is still present and writable. Muỗi keeps the unsaved text in memory and retries.

See [Privacy](privacy.md) for what Muỗi reads from the notes folder.
