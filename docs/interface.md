# Words, rows and colours

Follow these rules when you add a row, a page or a message. A reader should know what something means without having seen it before.

## Words

1. One idea has one word, everywhere: list, footer, <kbd>⌘K</kbd>, settings, messages and docs. Look in the table before you write a new one.
2. One word has one idea. There are two exceptions. *Open* in the footer is what <kbd>↵</kbd> does, and VoiceOver says it of an app that has a process. *Background* in the *Look* settings is what stands behind the words, and in the main list it is what goes on without its page, as in macOS.
3. An action is a verb: *delete*, *move to Trash*, *pin*. A state is an adjective: *pinned*, *off*.
4. A name comes from macOS or plain English, not from our code or a setup of our own.
5. A row that needs a second <kbd>↵</kbd> ends in `…`.
6. Ids in saved lists never change, even when the word on screen does.
7. On screen, a name, title, label or button starts with a capital, and only its first word does: *Move to Trash*. Write it in lower case in code and draw it with [`cased`](../src/text/cased.blood), which also knows *CPU* and *AI*. Never use it for words that belong to the user or another app: files, apps, notes, snippets, links, extensions, functions and tags.

| Idea | Word |
|---|---|
| Kept at the top by the user | pinned; *pin*, *unpin* |
| Has a process | open; a dot under the icon, and the word for VoiceOver |
| Go to an app, a page or a link | open |
| A key or keys that do something | shortcut |
| What the shortcuts of Muỗi start with | leader key |
| Put a copy on this Mac | save |
| Remove for good | delete |
| Back to how it came | default; for what Muỗi learned, *reset* |
| Text, link, colour or image | type |
| A part of Muỗi that settings can turn off | feature |
| *google* or *ask* at the end of the search bar, which takes what is typed | tab |
| How Muỗi looks: theme, background, layout, font, sizes | look |
| The character of a theme, at the search, on a floating note, in empty lists and in the picture of the app | mascot; at the search and on a note it is on the *corner*, *in bar* or *hidden* |
| What stands behind the words | background: *glass*, which lets the screen glow through, or *solid* |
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
| Goes on after you left its page or closed Muỗi | in the background; the list of all of it is *background* |
| Works until you turn it off, with no result | on |
| What tells you that something ended while Muỗi is closed | strip, then a notification of macOS |
| Where Muỗi gets extensions that it has checked | store |
| Put an extension from the store on this Mac | install |
| What an extension shows: a list, a page, a form or a text to type | screen |
| What you hear when Muỗi does something | sound |
| One release of Muỗi, such as 1.1 | version |
| To replace this version with a newer one | update |
| What a version brought | what's new |
| A file or folder found by its name | file; both stand under the title *files* |
| What takes files out of the list on the *files* page | filter; you *tick* it |
| Choosing something in *storage* that will go | *tick*, untick |
| Taking what is ticked off the disk | clean-up; it *moves to the Trash* or *deletes for good* |
| A folder that holds a `package.json`, a `go.mod` or the like | project |
| More than the limit in settings | high cpu, high memory |
| Emoji and symbols you pasted most recently | last used |
| The colour chosen for emoji that support it | skin tone |

## Rows

Every list, including menus and pickers, takes <kbd>↑</kbd> and <kbd>↓</kbd> as well as the user's Move down and Move up shortcuts (<kbd>⌃J</kbd> and <kbd>⌃K</kbd> by default). Bind both pairs with `list_keys`. Cover each new list in the [panel](../src/panel/list_keys_tests.blood), [nested list](../src/panel/nested_keys_tests.blood) or [window](../src/panel/window_keys_tests.blood) tests. A question from macOS keeps the launcher open. After either answer, the same list has the keyboard, with the same selection and text.

Use the [shared footer](../src/panel/bars.blood) on every launcher page. Keep choices in the list and put actions such as *Refresh* in <kbd>⌘K</kbd>, each with a direct shortcut. A page has no buttons in its content. An empty list, a question, an error and a deletion have their keys in the footer too, as [below](#pages-that-wait-or-ask).

| Place | Holds |
|---|---|
| Icon | What the row is. A page of Muỗi has its own icon, never an app's |
| Name | The name, cut with `…` when it is long |
| After the name | One muted line, only when the name does not say enough. For an app that is its folder, and only when another row has the same name. For a quick link it is its alias. For a file it is always its folder, because many files share a name |
| Right edge | One thing: the shortcut that does the same, the value the list is sorted by, or what a quick link still asks for, as `+ owner repo`. For a system command, the current value or where to change it, never both a value and a shortcut. For a function, what it asks for, as `+ file, shelf`, and *running*, *done* or *failed* until the user looks. Otherwise empty |
| Under the icon | A 3 pt dot for an open app. It is muted, and in ink on the selected row |
| Title over rows | Why these rows are together. In the main list it lines up with the icons, with 8 pt more over every title but the first |

One row can stand above the footer of the main list, with a line over it: what goes on [in the background](../src/panel/background.blood), or else a new version. It has its icon, a bold sentence, one muted line and its key. One row tells about everything in the background, and its list opens over it. It goes away as soon as the user types.

The weight and slant of a word say what it is. Take them from [`Look`](../src/look/look.blood):

| Style | For |
|---|---|
| **Bold** | A title over rows, the page you are in, the name on the selected row, and what <kbd>↵</kbd> does |
| *Italic* | What describes something: the line after a name, a folder, help under a setting |
| Regular | The rest: names, values, shortcuts and everything the user wrote |

A font without an italic shows these words upright.

An empty list says what is missing in one bold line and what to do in italics under it, with the mascot beside them. Write both in [`stage_words`](../src/panel/stage.blood).

Put no other state at the right edge. If every row would say the same, say it once in the title or the footer, or leave it out.

Use a word, not a mark, for a state. The dot of an open app is the one exception: it means the same as in the Dock.

In settings, clicking a row label or empty space only focuses the row. Click the switch, key, option or button to change a setting or run an action. Show all values of a choice side by side, and use ‹ and › only where they do not fit. Keep the chosen option brighter than its neighbours even when the row has focus.

The settings window has three kinds of pages. Pages about Muỗi itself are forms, with the name at the left and its control beside it. Features and extensions are tables: one row each, the same columns under one header, and the options of the selected row in the pane at the right. Shortcuts are three columns over a keyboard.

In *Features*, put the command count and chevron at the right of the *System commands* row, in the *Shortcut* column. Clicking them expands or collapses the group. Clicking the name only selects the row. With the row selected, <kbd>→</kbd> expands it and <kbd>←</kbd> collapses it.

Keep each command’s name, switch and shortcut on one line in the table. Put the selected command’s description and the access it needs in the pane on the right. Press <kbd>↵</kbd> on a command to record its shortcut. Dim a hidden command’s saved shortcut. When *System commands* is off, disable the individual controls.

Settings search looks through page and section names, labels, descriptions, option names and the launcher's search words. For example, `sound`, `volume` and `âm thanh` lead to the same row in General. Press ↵ to show the match without changing it.

Write a shortcut with `chord_text`. When it starts with the leader key, it shows the leader's sign and one letter: `⌥V` for a leader of one key, and a mosquito coil before the V for a leader of several. In code the sign is `LEADER_SIGN`; draw text that may hold it with `signed`, which puts the picture in its place. Only the *leader key* row in settings spells the keys out.

## Pages that wait or ask

A page without a list still says something: it asks for a yes, waits for macOS, tells what failed or has nothing to show. Write its title and lines in [`page_says`](../src/panel/stage.blood), and draw it with `draw_says`. The mascot of the theme comes up from the footer line, as large as the words leave room for. Never show a page that is blank or has only a line of grey text.

| Part | Holds |
|---|---|
| Title | What is asked, what is missing or what happened: *Nothing to eject*, *Delete 5 items for good?* |
| Lines | What to do next, or what the yes changes. Two or three short sentences |
| Footer | Every key that answers, and nothing else |

For the footer of these pages:

1. Put what <kbd>↵</kbd> does last, at the right, and <kbd>Esc</kbd> before it. Name what happens: *Keep them*, *Open System Settings*. Uninstall puts what removes the app first, so that a second click never lands on it.
2. Show a hint only while its key does something. While work must end first, leave the hint out and say so in the label: *Checking…*. If someone presses the key anyway, a note says what Muỗi waits for.
3. A click on a hint does what its key does.
4. The second click of a fast pair must not answer a question about a deletion. Give the question a moment before it takes a yes, or put the yes where nothing was clicked.
5. No hint that answers the page may drop out, not even at 480 × 440 pt. Shorten the words until they fit. Only *Actions*, *Settings* and *Scan again* may go, because <kbd>⌘K</kbd> has them too.

A message about one app in *Uninstall* shows the icon of that app instead of the mascot.

Buttons are for the [settings](settings.md), the setup and the card under System Settings, where a page has many controls at once. `make rules` stops them anywhere else.

Add each new state to `STATE_PAGES` in [`footer_tests.blood`](../src/panel/footer_tests.blood). The tests click every hint in every window and check that the words and the mascot fit.

## Colours

| Colour | Means |
|---|---|
| Accent, red in the blood theme | Now: the row <kbd>↵</kbd> acts on, the letters you typed, the page you are in, how many rows the list has, and what Muỗi just said |
| Ink | The name or value to read, and titles. Also *on*, and a value the user changed or that is over a limit |
| Muted | The rest: shortcuts, *off*, defaults |

Found letters that touch share one mark, drawn with `name_stamps`. A letter the user did not type stays unmarked, so `seting` marks *set* and *ing* in *Settings*.

Use the accent for switches that are on and the caret. Muỗi’s icons keep their own colours in every theme. Don’t rely on colour alone to show a lasting state such as *connected*.

## Row prefixes

Use the feature’s icon before its name. Muỗi’s icons are stickers cut from a thick board: upright, with a white edge, ink lines and a second colour on the side. Never tilt one, and never use its colour to show a state. The one exception is a function that runs or just ended: its icon turns yellow with three lights, green with a tick or red with a cross, always with *Running*, *Done* or *Failed* in words on the same row or in the footer. Draw these words with `state_style`, which takes the colour of the state from the theme and falls back to ink or the danger colour where that would be hard to read. In the launcher it follows *icon size*, 2 pt smaller than an app’s icon and centred in the same column. Everywhere else it is 20 pt. Settings and actions reuse the icon of their page or feature. Keep app icons, key signs and the Google logo distinct. The rounded ground under a row shows which one has keyboard focus. In *Look*, each theme has its own mascot face. A ring shows the saved choice even when focus moves away.

Use [`style_paint(theme, style)`](../src/look/taste.blood) for the selected palette. `paint_of(theme)` returns Graphite, the default. The mascot and the colour style are independent. Each pair below gives the solid background and the accent for switches and the caret.

| Theme | Graphite | Espresso | Carbon |
|---|---|---|---|
| blood | `#101113` / `#FF3838` | `#171310` / `#FF4234` | `#090909` / `#FF263C` |
| bone | `#F7F7F5` / `#324359` | `#FFFBEF` / `#7F361F` | `#FCFCFC` / `#282828` |
| amber | `#101113` / `#FFC16A` | `#171310` / `#F1BF77` | `#090909` / `#FFE456` |
| swamp | `#101113` / `#49E65C` | `#171310` / `#7AD946` | `#090909` / `#50FF47` |
| vein | `#101113` / `#BCA6FF` | `#171310` / `#E5B1DC` | `#090909` / `#D4A0FF` |

## Glass

On glass the colours of the page behind Muỗi glow through, blurred until nothing can be read, so a colour that reads well on the solid look may not read there. The numbers are in [`glass.blood`](../src/look/glass.blood), and a test there checks the words over every grey a page can have.

1. **One see-through layer over any point.** The background is that layer. Everything else is opaque: mix a colour with `lk.tint`, `lk.mix` or `lk.line`, which know what lies under them. There are two exceptions: the optional theme glow at the edge, and the plate under a translation, which `wash` lays over the background. Muỗi draws no white outline on glass.
2. **No words in the accent.** Use the styles of `Look`, which turn accent words into ink. Only a link is reddish, and `linked` is as red as words may be.
3. **What was red needs a shape.**

| Solid | Glass |
|---|---|
| Found letters in a line of a note, in red | The red stamp that they have in the list |
| A wrong letter in a text to type, in red | A red stamp as wide as the letter |
| What Muỗi just said, in red | The theme’s mark before the words, from `alarm_drop` |
| The choices of a form that are not taken, faint | A line under the one that is |

4. **No faint words.** What is faint on the solid look is muted on glass. In *improve text*, the words waiting for a rewrite use muted ink directly on the pane.
5. **A selected row is a glass of its own**, and has only ink. Draw it with `selection` or `row_ground` from [`flood.blood`](../src/look/flood.blood) and nothing else, so that every list, menu and form follows *selection colour*. Give its words `lk.on_row(true)`. While something else has the keyboard, the row is a faint grey. On the solid look it is a flat colour.
6. **Menus, dialogs, code and charts stay solid.** Draw a menu or a dialog with `look`, and give code and charts `lk.flat()`.
7. **Muỗi is solid when macOS asks for it**, with Reduce Transparency or Increase Contrast. The saved choice stays, and settings say why under the row.
