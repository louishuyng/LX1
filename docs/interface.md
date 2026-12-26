# Words, rows and colours

Follow these rules when you add a row, a page or a message. A reader should know what something means without having seen it before.

## Words

1. One idea has one word, everywhere: list, footer, <kbd>⌘K</kbd>, settings, messages and docs. Look in the table before you write a new one.
2. One word has one idea. The one exception is *open*: in the footer it is what <kbd>↵</kbd> does, and at the end of an app's row it says that the app is open.
3. An action is a verb: *delete*, *move to Trash*, *add to favorites*. A state is an adjective: *open*, *off*.
4. A name comes from macOS or plain English, not from our code or a setup of our own.
5. A row that needs a second <kbd>↵</kbd> ends in `…`.
6. Ids in saved lists never change, even when the word on screen does.

| Idea | Word |
|---|---|
| Kept at the top by the user | favorites; *add to favorites*, *remove from favorites* |
| Has a process | open |
| Go to an app, a page or a link | open |
| A key or keys that do something | shortcut |
| What the shortcuts of Muỗi start with | leader key |
| Put a copy on this Mac | save |
| Remove for good | delete |
| Back to how it came | default; for what Muỗi learned, *reset* |
| Text, link, colour or image | type |
| A part of Muỗi that settings can turn off | feature |
| *google* or *ask* at the end of the search bar, which takes what is typed | tab |
| How Muỗi looks: theme, layout, font, sizes | look |
| The sign-in that answers for *improve text* and *ask* | AI account |
| A Markdown file that you write in Muỗi | note |
| A note in the panel | page |
| A note in the window that stays over other apps | *float*, floating |
| A name for a link, with a part to fill in | quick link |
| A short word that finds a quick link first | alias |
| A word that groups quick links | tag |
| A text with a name that you paste again and again | snippet |
| A short text that starts with a sign, such as `;ty`, and calls a snippet | keyword |
| A small program that the user adds, shown by Muỗi | extension |
| A script of the user's own, found by its name | function |
| Start a function | run; it is *running*, then *done* or *failed* |
| Where Muỗi gets extensions that it has checked | store |
| Put an extension from the store on this Mac | install |
| What an extension shows: a list, a page, a form or a text to type | screen |
| What you hear when Muỗi does something | sound |
| One release of Muỗi, such as 1.1 | version |
| To replace this version with a newer one | update |
| What a version brought | what's new |
| A file or folder found by its name | file; both stand under the title *files* |
| What takes files out of the list on the *files* page | filter; you *tick* it |
| A folder that holds a `package.json`, a `go.mod` or the like | project |
| More than the limit in settings | high cpu, high memory |

## Rows

| Place | Holds |
|---|---|
| Number, icon | Where the row is and what it is. A page of Muỗi has its own icon, never an app's |
| Name | The name, cut with `…` when it is long |
| After the name | One muted line, only when the name does not say enough. For an app that is its folder, and only when another row has the same name. For a quick link it is its alias. For a file it is always its folder, because many files share a name |
| Right edge | One thing: *open* for an open app, the shortcut that does the same, the value the list is sorted by, or what a quick link still asks for, as `+ owner repo`. For a function, what it asks for, as `+ file, shelf`, and *running*, *done* or *failed* until the user looks. Otherwise empty |
| Title over rows | Why these rows are together |

Put no other state at the right edge. If every row would say the same, say it once in the title or the footer, or leave it out.

Use a word, not a mark, for a state.

Write a shortcut with `chord_text`. When it starts with the leader key, it shows the leader's sign and one letter: `⌥V` for a leader of one key, and a mosquito coil before the V for a leader of several. In code the sign is `LEADER_SIGN`; draw text that may hold it with `signed`, which puts the picture in its place. Only the *leader key* row in settings spells the keys out.

## Colours

| Colour | Means |
|---|---|
| Accent, red in the blood theme | Now: the row <kbd>↵</kbd> acts on, the letters you typed, the page you are in, how many rows the list has, and what Muỗi just said |
| Ink | The name or value to read. Also *on*, and a value the user changed or that is over a limit |
| Muted | The rest: numbers, titles, shortcuts, *off*, defaults |

Accent never shows a state that stays, such as connected. Three things are the exception: the word *open* on an app's row, a switch that is on, and the red part of an icon. Drawings are free to use it: the mosquito, the drop, the veins and the running blood.
