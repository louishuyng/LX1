# Notes

Type `/notes` and press <kbd>↵</kbd>, then press <kbd>⌘N</kbd> to write a note. Type a heading on the first line and write the note below it. Muỗi saves as you write, to a Markdown file in `~/Notes` by default.

![The Tea time note is open in the panel with an unchecked Buy tea task.](media/steps/notes-write.webp "With Floating as the default, press ⌘↵ on a note to open it in the panel instead.")

## Write and find notes

Use Markdown for headings, lists, code and Mermaid flowcharts. Write `- [ ] Buy tea` to make a task, then click its checkbox to mark it done. Below each checklist title, Muỗi shows how many tasks are left, or *Done* when all are checked. Search from `/notes` to match titles or body text. The main list finds notes by title only.

On a new installation, <kbd>↵</kbd> opens a note in a floating window. Upgrading keeps your current setting. Press <kbd>⌘↵</kbd> to open a floating note as a page, or a page as a floating note. When notes float, <kbd>⌥N</kbd> shows or hides the last floating note. In page mode, it opens Notes.

Add a language after the opening three backticks, such as `ts` or `python`. Notes highlights keywords, values and comments as you type. Move the cursor outside the block to see the language badge and full name. Move back inside to edit the Markdown.

Notes recognizes JavaScript (JSX), TypeScript (TSX), Python, Go, Rust, Swift, Blood, Java, Kotlin, C, C++, C#, shell scripts, SQL and JSON. Untagged and unrecognized blocks stay plain.

In the floating window, click **+** or press <kbd>⌘N</kbd> to start a new note. Press <kbd>⌘P</kbd> to find a note, then use <kbd>⌃J</kbd> and <kbd>⌃K</kbd> to move down and up the results. Press <kbd>↵</kbd> to open the selected note.

![The notes list has Tea time selected.](media/steps/notes-list.webp "Press ↵ to open the selected note.")

| Action | Default key |
|---|---|
| New note | <kbd>⌘N</kbd> |
| Float, or page | <kbd>⌘↵</kbd> |
| Find a note from the floating window | <kbd>⌘P</kbd> |
| Vim on or off in an open note | <kbd>⌘/</kbd> |
| Copy the selected note’s path | <kbd>⇧⌘C</kbd> |
| Move a note to Trash | <kbd>⌘⌫</kbd> |

Use <kbd>⌘K</kbd> on a note in the list to see its actions. Confirm before moving a note to Trash. If you have typed search words, use the menu rather than relying on the delete shortcut.

## Undo after closing a note

If you close a note by mistake, open it again and press <kbd>⌘Z</kbd> to undo or <kbd>⇧⌘Z</kbd> to redo. The caret returns to where you left it. You can switch between the page and the floating window. In Vim Normal mode, use <kbd>u</kbd> and <kbd>⌃R</kbd>. Muỗi saves an undo or redo just like typing.

Muỗi keeps up to 400 steps per note for the last 12 edited notes, with a shared 4 MiB limit. Large edits can push older notes out. A history that exceeds the limit by itself does not stay. If the file changes elsewhere or you delete the note, its history goes too. To recover a deleted file, use **Put Back** in the Trash.

History stays in memory only. Changing the notes folder, turning off Notes, quitting or updating Muỗi clears it.

## Vim mode

Press <kbd>⌘/</kbd> in an open note, or click *Vim off* under it, to turn Vim on. The words then name the mode, such as *Vim NORMAL*. Press or click again to turn it off. You can also use *Settings → Notes → Vim mode*. The switch applies to both floating notes and notes in the launcher. It starts off.

With Vim on, a note opens in Insert mode, so you can type at once. Press <kbd>Esc</kbd> for Normal and <kbd>i</kbd> to type again. If you turn Vim on inside a note, it starts in Normal. Use `h j k l` to move, `dd` to delete a line and `u` to undo. Use `yy` and `p` to copy and paste a line inside the note without changing the system clipboard.

Press `v` to select letters or <kbd>Shift</kbd> + <kbd>V</kbd> to select whole lines, then move to extend the selection. Press `d` to delete it, `y` to copy it, or `c` to replace it.

In Normal mode, press <kbd>Shift</kbd> + <kbd>C</kbd> to delete from the cursor through the end of the line and start typing in its place. The next line stays intact.

Press <kbd>/</kbd>, type a word and press <kbd>Return</kbd> to find it in the current note. Use `n` and `N` to move between matches.

![The camp checklist in Insert mode with the cursor after Bring water.](media/steps/notes-vim.webp "Press A to type at the end of the line.")

[Watch the Vim edit (MP4, 9 seconds)](../site/clips/notes-vim.mp4): delete a duplicate line with `dd`, press `A` to append `!` and press <kbd>Esc</kbd> to return to Normal.

## Settings and saving

Under *Notes* in settings, choose the folder, shortcuts and whether notes open as *Page* or *Floating*. Drag any edge or corner to resize a floating note. Muỗi remembers the window size and position. A note longer than its window shows a scrollbar. Double-click the bottom-right grip to fit the note to its text again.

![A floating Tea time note with Buy tea unchecked.](media/steps/notes-float.webp "An example of a floating note.")

Muỗi reads up to 2,000 Markdown files directly in the notes folder. If you edit the same file in another app while Muỗi is editing it, *Kept both, yours is …* means Muỗi saved its copy under a new name. If it says *Could not write to the folder*, or *Unsaved* in red in a small window, check whether the folder is still present and writable. Muỗi keeps the unsaved text in memory and retries.

See [Privacy](privacy.md) for what Muỗi reads from the notes folder.
