# Notes

Type `/notes` and press <kbd>↵</kbd>, then press <kbd>⌘N</kbd> to write a note. Type a heading on the first line and write the note below it. Only that line is the title. If you leave it empty, the list shows the name of the file. LX1 saves as you write, to a Markdown file in `~/Notes` by default.

![The Tea time note is open in the panel with an unchecked Buy tea task.](media/steps/notes-write.webp "With Floating as the default, press ⌘↵ on a note to open it in the panel instead.")

## Write and find notes

Use Markdown for headings, lists, code and Mermaid flowcharts. Write `- [ ] Buy tea` to make a task, then click its checkbox to mark it done. Below each checklist title, LX1 shows how many tasks are left, or *Done* when all are checked. Search from `/notes` to match titles or body text. The main list finds notes by title only.

By default, <kbd>↵</kbd> opens a note in a floating window. Press <kbd>⌘↵</kbd> to open a floating note as a page, or a page as a floating note. When notes float, <kbd>⌥N</kbd> shows or hides the last floating note. In page mode, it opens Notes.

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
| All actions of a note | <kbd>⌘K</kbd> |

If you have typed search words, <kbd>⌘⌫</kbd> deletes them. Use the menu to delete a note then.

## Paste a picture or video

Copy a picture or video, or its file in Finder, then press <kbd>⌘V</kbd> in a note. LX1 copies up to 30 MB per picture or 500 MB per video into `media` inside your notes folder. Press <kbd>esc</kbd> to stop a copy. The original stays where it was.

The note contains a Markdown link. A picture appears in the note. A video shows its first frame, name and duration. Click the frame to play it in your Mac’s video player.

Press <kbd>⌘Z</kbd> to remove the link. You can redo the paste while editing. Once you close the editors, LX1 moves unused new copies to the Trash. Moving a note to the Trash also moves its own copies. LX1 checks the Markdown files in the notes and templates folders first. If a file still names the copy or a check fails, the copy stays.

## Start from a template

An empty note lists templates under its first line. Type at once and the list goes away. To use one, press <kbd>↓</kbd> until it is selected and press <kbd>↵</kbd>, or click it. The down and up shortcuts, <kbd>⌃J</kbd> and <kbd>⌃K</kbd> by default, work too. Press <kbd>⌘Z</kbd> to get the empty note back. A note that you leave empty makes no file.

LX1 comes with *Meeting*, *Today*, *Checklist* and *Project*. To add your own, open a note and press <kbd>⇧⌘T</kbd>, or press <kbd>⌘T</kbd> in Notes to see all templates and <kbd>⌘N</kbd> to write a new one.

| Action in the list of templates | Default key |
|---|---|
| New note from it | <kbd>↵</kbd> |
| Edit | <kbd>⌘E</kbd> |
| Duplicate | <kbd>⌘D</kbd> |
| New template | <kbd>⌘N</kbd> |
| Hide, or show again, one that comes with LX1 | <kbd>⇧⌘H</kbd> |
| Move your own to Trash | <kbd>⌘⌫</kbd> |

Your templates are Markdown files in `templates` inside your notes folder, so you can also write or copy them there yourself. If you change one that comes with LX1, your version goes there and takes its place. Move it to the Trash to get the original back. LX1 reads up to 100 templates of at most 64 KB each.

These words in a template are filled in when you use it:

| Write | You get |
|---|---|
| `{date}` | The date, such as 2026-09-14 |
| `{time}` | The time, such as 09:30 |
| `{datetime}` | Both |
| `{day}` | The day of the week |
| `{cursor}` | Nothing. The caret starts here |

## Copy, export or delete a note

Press <kbd>⌘K</kbd> on a note in the list, in an open note or in the floating window. The menu has the same actions in all three, and each has a shortcut that works without the menu.

| Action | Default key |
|---|---|
| Copy note | <kbd>⌥⌘C</kbd> |
| Copy path | <kbd>⇧⌘C</kbd> |
| Export as Markdown | <kbd>⇧⌘E</kbd> |
| Export as PDF | <kbd>⇧⌘P</kbd> |
| Save as template | <kbd>⇧⌘T</kbd> |
| Move to Trash, in the list | <kbd>⌘⌫</kbd> |
| Move to Trash, in an open note | <kbd>⇧⌘⌫</kbd> |

Moving a note to the Trash asks once more before it happens. In an open note <kbd>⌘⌫</kbd> still deletes the words before the caret.

An export asks where to save and then shows the file in Finder. Markdown export keeps the note and its linked files together in a folder. A PDF includes pictures and the first frame of each video. It uses the paper size of your region, A4 or Letter, with headings, lists, tasks, links and code. A Mermaid flowchart is printed as its text.

## Undo after closing a note

If you close a note by mistake, open it again and press <kbd>⌘Z</kbd> to undo or <kbd>⇧⌘Z</kbd> to redo. The caret returns to where you left it. You can switch between the page and the floating window. In Vim Normal mode, use <kbd>u</kbd> and <kbd>⌃R</kbd>. LX1 saves an undo or redo just like typing.

LX1 keeps up to 400 steps per note for the last 12 edited notes, with a shared 4 MiB limit. Large edits can push older notes out. A history that exceeds the limit by itself does not stay. If the file changes elsewhere or you delete the note, its history goes too. To recover a deleted file, use **Put Back** in the Trash.

History stays in memory only. Changing the notes folder, turning off Notes, quitting or updating LX1 clears it.

## Vim mode

Press <kbd>⌘/</kbd> in an open note, or click *Vim off* under it, to turn Vim on. The words then name the mode, such as *Vim NORMAL*. Press or click again to turn it off. You can also use *Settings → Notes → Vim mode*. The switch applies to both floating notes and notes in the launcher. It starts off.

With Vim on, a note opens in Insert mode, so you can type at once. Press <kbd>Esc</kbd> for Normal and <kbd>i</kbd> to type again. If you turn Vim on inside a note, it starts in Normal. Use `h j k l` to move, `dd` to delete a line and `u` to undo. Use `yy` and `p` to copy and paste a line inside the note without changing the system clipboard.

Use your macOS input source shortcut while typing in a note, in either window. Search and Vim commands use plain Latin keys. Your chosen input source comes back when you return to typing.

Press `v` to select letters or <kbd>Shift</kbd> + <kbd>V</kbd> to select whole lines, then move to extend the selection. Press `d` to delete it, `y` to copy it, or `c` to replace it.

In Normal mode, press <kbd>Shift</kbd> + <kbd>C</kbd> to delete from the cursor through the end of the line and start typing in its place. The next line stays intact.

Press <kbd>/</kbd>, type a word and press <kbd>Return</kbd> to find it in the current note. Use `n` and `N` to move between matches.

![The camp checklist in Insert mode with the cursor after Bring water.](media/steps/notes-vim.webp "Press A to type at the end of the line.")

[Watch the Vim edit (MP4, 9 seconds)](../site/clips/notes-vim.mp4): delete a duplicate line with `dd`, press `A` to append `!` and press <kbd>Esc</kbd> to return to Normal.

## Settings and saving

Under *Notes* in settings, choose the folder, shortcuts and whether notes open as *Page* or *Floating*. Drag any edge or corner to resize a floating note. LX1 remembers the window size and position. A note longer than its window shows a scrollbar. Double-click the bottom-right grip to fit the note to its text again.

![A floating Tea time note with Buy tea unchecked.](media/steps/notes-float.webp "An example of a floating note.")

LX1 reads up to 2,000 Markdown files directly in the notes folder. If you edit the same file in another app while LX1 is editing it, *Kept both, yours is …* means LX1 saved its copy under a new name. If it says *Could not write to the folder*, or *Unsaved* in red in a small window, check whether the folder is still present and writable. LX1 keeps the unsaved text in memory and retries.

See [Privacy](privacy.md) for what LX1 reads from the notes folder.
