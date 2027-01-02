# Words, rows and colours

Follow these rules when you add a row, a page or a message. A reader should know what something means without having seen it before. [Layout, space and type](layout.md) says where things stand and how large they are.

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
| What LX1 shortcuts start with | leader key |
| Put a copy on this Mac | save |
| Remove for good | delete |
| Back to how it came | default; for what LX1 learned, *reset* |
| Text, link, colour or image | type |
| A part of LX1 that settings can turn off | feature |
| *google* or *ask* at the end of the search bar, which takes what is typed | tab |
| How LX1 looks: theme, appearance, background, layout, font, sizes | look |
| Which colours LX1 uses | theme |
| Which side of a theme to use | appearance: *Follow system*, *Light* or *Dark* |
| The one-eyed cat in the search bar | logo: *In bar* or *Hidden* |
| How large the logo is | logo size: *Small*, *Medium* or *Large* |
| What stands behind the words | background: *glass*, which lets the screen glow through, or *solid* |
| The sign-in that answers for *improve text* and *ask* | AI account |
| A Markdown file that you write in LX1 | note |
| A note in the panel | page |
| A note in the window that stays over other apps | *float*, floating |
| A name for a link, with a part to fill in | quick link |
| A short word that finds a quick link first | alias |
| A word that groups quick links | tag |
| A text with a name that you paste again and again | snippet |
| A short text that starts with a sign, such as `;ty`, and calls a snippet | keyword |
| A small program that the user adds, shown by LX1 | extension |
| A script of the user's own, found by its name | function |
| Start a function | run; it is *running*, then *done* or *failed* |
| Goes on after you left its page or closed LX1 | in the background; the list of all of it is *background* |
| Works until you turn it off, with no result | on |
| What tells you that something ended while LX1 is closed | strip or a notification of macOS, whichever the user chose under *when work ends* |
| Where LX1 gets extensions that it has checked | store |
| Put an extension from the store on this Mac | install |
| What an extension shows: a list, a page, a form or a text to type | screen |
| What you hear when LX1 does something | sound |
| One release of LX1, such as 1.1 | version |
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

Use the [shared footer](../src/panel/bars.blood) on every launcher page. Keep choices in the list and put actions such as *Refresh* in <kbd>⌘K</kbd>, each with a direct shortcut. An empty list, a question, an error and a deletion have their keys in the footer too, as [below](#pages-that-wait-or-ask).

Keep buttons out of launcher content except in these places:

- **Code blocks:** Keep *Copy* inside the block header. Use `draw_code_copy`. It does the same as *Copy code block* in the footer and <kbd>⌘K</kbd>.
- **[Translate](../src/translate/translation_page.blood):** Keep ⇄ between the languages and *Swap* and *Copy* in the footer. Keep *Download*, *Retry* and the controls for choosing a working language in the right pane. Do not move them to the footer.
- **Storage:** Keep *Filters* at the top right.

| Place | Holds |
|---|---|
| Icon | What the row is. An LX1 page has its own icon, never an app's |
| Name | The name, cut with `…` when it is long |
| After the name | One muted line, only when the name does not say enough. For an app that is its folder, and only when another row has the same name. For a quick link it is its alias. For a file it is always its folder, because many files share a name |
| Right edge | One thing: the shortcut that does the same, the value the list is sorted by, or what a quick link still asks for, as `+ owner repo`. For a system command, the current value or where to change it, never both a value and a shortcut. For a function, what it asks for, as `+ file, shelf`, and *running*, *done* or *failed* until the user looks. Otherwise empty |
| Under the icon | A 3 pt dot for an open app. It is muted, and in ink on the selected row |
| Title over rows | Why these rows are together. In the main list it lines up with the icons, with 8 pt more over every title but the first |

One row can stand above the footer of the main list: what goes on [in the background](../src/panel/background.blood), or else a new version. It has its icon, a bold sentence, one muted line and its key. One row tells about everything in the background, and its list opens over it. It goes away as soon as the user types.

The weight and slant of a word say what it is. Take them from [`Look`](../src/look/look.blood):

| Style | For |
|---|---|
| **Bold** | A title over rows, the page you are in, the name on the selected row, and what <kbd>↵</kbd> does |
| *Italic* | What describes something: the line after a name, a folder, help under a setting |
| Regular | The rest: names, values, shortcuts and everything the user wrote |

A font without an italic shows these words upright.

An empty list says what is missing in one bold line and what to do in italics under it, with a [situation picture](#pages-that-wait-or-ask) beside them. Write both in [`stage_words`](../src/panel/stage.blood).

Put no other state at the right edge. If every row would say the same, say it once in the title or the footer, or leave it out.

Use a word, not a mark, for a state. The dot of an open app is the one exception: it means the same as in the Dock.

In settings, clicking a row label or empty space only focuses the row. Click the switch, key, option or button to change a setting or run an action. Show all values of a choice side by side, and use ‹ and › only where they do not fit. Keep the chosen option brighter than its neighbours even when the row has focus.

Every page of the settings window has its groups on [cards](#groups-on-cards), with the name and what it does at the left of a row and the control at the right. *Features* and *Extensions* are tables: one card with a row each and the same columns under one header, and the options of the selected row beside it on cards of their own. *Shortcuts* has three columns over a keyboard.

In *Features*, put the command count and chevron at the right of the *System commands* row, in the *Shortcut* column. Clicking them expands or collapses the group. Clicking the name only selects the row. With the row selected, <kbd>→</kbd> expands it and <kbd>←</kbd> collapses it.

Keep each command’s name, switch and shortcut on one line in the table. Put the selected command’s description and the access it needs in the pane on the right. Press <kbd>↵</kbd> on a command to record its shortcut. Dim a hidden command’s saved shortcut. When *System commands* is off, disable the individual controls.

Settings search looks through page and section names, labels, descriptions, option names and the launcher's search words. For example, `sound`, `volume` and `âm thanh` lead to the same row in General. Press ↵ to show the match without changing it.

Write a shortcut with `chord_text`. For a single leader key, show its sign and the letter: `⌥V`. For several keys, show the leader sign before the letter. In code the sign is `LEADER_SIGN`; draw text that may hold it with `signed`, which puts the picture in its place. Only the *leader key* row in settings spells the keys out.

Preserve the original timings and hit targets of the [shared controls](../src/look/controls.blood) and [keycaps](../src/look/keycaps.blood). Keep shortcuts split into individual keys. Give the outer corners of each key a 4 pt radius and tint the `Main` edge with 82% of the accent colour.

## No lines between areas

Part one area from another with space, a title or a surface, never with a thin line. A line for every border cuts a window into boxes, and the words have to compete with it.

- **List and detail:** the space of `split_gap`. Nothing stands in it.
- **Groups of rows:** in the launcher, a title over the first row and more space before it. In a window of its own, a [card](#groups-on-cards).
- **Rows under the search and the footer:** a row that the edge cuts fades out. Draw every list that scrolls with `soft_edges`. On glass nothing can fade into the background, so a cut row grows faint as a whole (`cut_row`), and the search and the footer have more of the tint under them (`draw_calm`), so the three parts still tell apart over a busy page.
- **Increase Contrast:** it asks macOS apps for clear borders. Only then does a line show where the search and the footer end.

A line that means something stays: a rule the user wrote, a word that is struck out, how far work has come. `make rules` stops every other thin line. The files that may draw one are in `LINES` in [`layers.blood`](../tools/layers.blood), each with its reason.

## Groups on cards

The settings, and every window that is not the launcher, put each group of rows on a card: a quiet surface with round corners, and its title over it. The parts are in [`cards.blood`](../src/look/cards.blood).

| Part | What it is for |
|---|---|
| `lay_cards` | The layout of a list of groups. `draw_cards` draws a card under each, and `group_title` the title over its first row |
| `list_card` | One card that stays while the list in it scrolls, such as the table of features |
| `card_style` | A card around anything else |
| `card_selection` | The selected row: a surface of its own inside the card, always flat |
| `Look.on_card` | The look for what lies on a card, so that its greys are mixed with the card |

1. Never put a card on a card. What belongs to a row in a table stands beside the table, on the window.
2. Space parts two rows on a card, and a card that goes on out of sight has a straight end there.
3. Words on a card and the title over it start at `CARD_INSET`.

## Pages that wait or ask

A page without a list still says something: it asks for a yes, waits for macOS, tells what failed or has nothing to show. Write its title and lines in [`page_says`](../src/panel/stage.blood), and draw it with `draw_says`. Put the picture of its situation beside the words: 64 pt, 48 pt where the words need the room, and none where neither fits. Never show a page that is blank or has only a line of grey text.

| Part | Holds |
|---|---|
| Title | What is asked, what is missing or what happened: *Nothing to eject*, *Delete 5 items for good?* |
| Lines | What to do next, or what the yes changes. Two or three short sentences |
| Footer | Every key that answers, and nothing else |

For the footer of these pages:

1. Put what <kbd>↵</kbd> does last, at the right, and <kbd>Esc</kbd> before it. Name what happens: *Keep them*, *Open System Settings*. Uninstall puts what removes the app first, so that a second click never lands on it.
2. Show a hint only while its key does something. While work must end first, leave the hint out and say so in the label: *Checking…*. If someone presses the key anyway, a note says what LX1 waits for.
3. A click on a hint does what its key does.
4. The second click of a fast pair must not answer a question about a deletion. Give the question a moment before it takes a yes, or put the yes where nothing was clicked.
5. No hint that answers the page may drop out, not even at 480 × 440 pt. Shorten the words until they fit. Only *Actions*, *Settings* and *Scan again* may go, because <kbd>⌘K</kbd> has them too.

A message about one app in *Uninstall* shows the icon of that app instead of a situation picture. A mark in its corner says how it goes: the two strokes, a tick, a cross, or an exclamation mark when it waits for you. An app that is gone leaves an outline, and one that is partly gone leaves half of its icon. A function that printed nothing shows its own large icon with the same signs.

A page that waits adds the sign of work with `waiting_words`, and its place goes into `seat_in`. Add the place to `SIGN_PLACES` in `src/panel/waits_tests.blood`, which checks that one sign moves and no word does.

`make rules` restricts `button` and `busy_button` to [settings](settings.md), setup and the permission card. The [launcher exceptions](#rows) use their own controls.

Add each new state to `STATE_PAGES` in [`footer_tests.blood`](../src/panel/footer_tests.blood). The tests click every hint in every window and check that the words and the picture fit.

There are twelve situation pictures, one for each thing a page can say. [`situation_of`](../src/panel/situation.blood) picks it from the same state as the words. Add a new state there too. Monitor has six more, for the level of the selected app.

A list whose rows are of different kinds has a sign for each, from [`listed_signs.blood`](../src/look/listed_signs.blood). [`control_sign`](../src/panel/control_page.blood) and [`template_sign`](../src/notes/templates.blood) choose it. The sign repeats what the words say, so VoiceOver leaves it out. On glass, `panel_paint` makes its colours strong enough for a selected row.

Draw a small sign beside words, such as an arrow, a tick or a play button, with `draw_mark` from [`marks.blood`](../src/look/marks.blood), not as a letter. An arrow that names a key in a hint stays a letter.

| Picture | For |
|---|---|
| Not found | A search or a filter that matches nothing |
| Nothing | A place that is still empty |
| Access | A permission of macOS, a yes before something runs, or a password |
| Folder | Full Disk Access in Storage |
| Delete | Deleting for good |
| Connect | Signing in to an AI account |
| Welcome | The first page after signing in |
| Working | Something that takes a moment |
| Stopped | An error, or a program that ended early |
| Done | Work that has ended |
| Restart | The question before this Mac restarts |

The picture takes its ink and its accents from the theme. It keeps its colours when *Icon colour follows theme* is on, because they carry its meaning. It is decorative for VoiceOver: the words say the same. The LX1 logo stands beside a new version only, because that row is about LX1 itself.

## Pages that show something

Some pages show what they are about, large and above or behind their words:

| Page | Drawing |
|---|---|
| What’s New | A small scene of the selected thing, under the list or beside it |
| A page of an extension | Its icon at 48 pt with its name, over its words on a sheet |
| Translate | A letter of each language behind its side, as an outline while the language is not on this Mac |
| Uninstall, the list of files | A bar with a part for each file, in the colours of the signs beside them |
| General in Settings | The app icon at 96 pt over the rows about the version |
| Extensions in Settings, none chosen | The icons of the extensions |
| The store | The screens of an extension in a strip that scrolls sideways, with a scroll bar |

These rules hold for all of them:

1. The drawing comes to rest once, in 220 ms, through `settles` and `resting` in [`pictures.blood`](../src/look/pictures.blood). Then it never moves. With *Reduce Motion* it is at rest at once.
2. It gives way to words, rows and keys. In a low window it gets smaller or goes.
3. It takes its colours from the theme, except the icons of apps and extensions. It has nothing to click that a key does not do as well.
4. It is drawn at the pixel size of the display, and goes when the user leaves the page.

## Windows that go back

Closing a window shows what it was opened from. Settings and the store follow one rule, in [`way_back.blood`](../src/panel/way_back.blood):

1. From the launcher, closing the window shows the launcher with the same words and the same selected row. From Settings, closing the store shows the same page and row of Settings.
2. Opened with a global shortcut or from the menu bar, a window closes to nothing. So does one that you close while a different app is in front.
3. <kbd>Esc</kbd> first takes back one step in the window, such as an open extension or a search. Then it does what <kbd>⌘W</kbd> and the red button do.
4. A window that is open already comes to the front instead of opening twice, so no way back goes in a circle. A window closed behind the one in front only leaves the chain.
5. A launcher opened with its own shortcut starts fresh.

A new window of this kind adds a `Desk` and calls `open_desk` and `close_desk`. Its frame, search and footer come from [`desk.blood`](../src/panel/desk.blood).

## The store

The store has a list on the left and the page of one extension beside it. In a narrow window the page takes the place of the list, and <kbd>Esc</kbd> goes back.

1. Filters are in the panel of Files, under the same key and with the same words, from [`tick_list.blood`](../src/panel/tick_list.blood). The panel is closed at first and covers only the end of the page. While a filter is on, the line over the list says so: *4 of 31  Developer, Network*.
2. The page is a sheet, `sheet_style`, and what belongs together on it is a second sheet. No line divides them.
3. A part without content is not there, title included.
4. A picture is the screen that the program would send, drawn by LX1 in the theme of the user. `draw_offer_shot` in [`store_host.blood`](../src/panel/store_host.blood) is the only way in. It starts no program.
5. The store shows no number of downloads and no stars, because LX1 collects neither.

## Colours

| Colour | Means |
|---|---|
| Accent | Switches that are on, the caret and *Glow* |
| Neutral selection | The row <kbd>↵</kbd> acts on. The theme supplies the colour |
| Ink | The name or value to read, and titles. Also *on*, and a value the user changed or that is over a limit |
| Muted | The rest: shortcuts, *off*, defaults |

Found letters that touch share one mark, drawn with `name_stamps`. A letter the user did not type stays unmarked, so `seting` marks *set* and *ing* in *Settings*.

[The ten built-in themes](../src/look/palette.blood) each have a light and a dark palette. *Silver* is the default. LX1 also accepts [user themes](themes.md). *Appearance* defaults to *Follow system*. Choose *Light* or *Dark* to keep one appearance.

Use the C Solid one-eyed cat for the LX1 logo. It is always black on light backgrounds and white on dark ones. The app icon stays Silver in every theme. In Settings and setup, keep *Logo* (*In bar* or *Hidden*) separate from *Logo size* (ID 14): *Small* 34 pt, *Medium* 43 pt (default) or *Large* 52 pt.

## Row prefixes

Use the feature’s icon before its name. Draw fine lines with small accents that show meaning, such as a warning or success. Use heavier strokes at 24 pt or smaller. In the launcher, centre the icon in the app icon column and draw it 2 pt smaller than an app icon. Settings and actions reuse the icon of their page or feature.

*Icon colour follows theme* is off by default. Turn it on to tint LX1’s feature icons with the theme’s accent. *Icon colour* controls macOS app icons separately. Keep app icons, key signs and the Google logo distinct.

Put a dot before every message, such as *Could not run the command*, on *Solid* and on *Glass*. `message_drop` draws it: in the theme’s danger colour when something failed or was refused, and in the plain colour for all the rest, such as *Copied*. `is_fault` decides, for every place. Say a refusal with `refuse` or `say_fault` and an end with `tell`, which know it. For any other message the words decide, and [`message_faults_tests.blood`](../src/panel/message_faults_tests.blood) holds which are faults: a new message has to be added there. Count its width, `ALARM_W`, in the room for the words, and add the screen to `TOLD` in [`message_dots_tests.blood`](../src/panel/message_dots_tests.blood). The words stay in ink. Words that only say what is wrong, such as a refused link, use `lk.wrong`. `news_drop` is for what is new.

Don’t rely on colour alone to show a state. For a function, show *Running*, *Done* or *Failed* on the row or in the footer. Draw these words with `state_style`, which uses the theme’s state colour and falls back to ink or the danger colour where needed for contrast.

The header sign belongs only to the function run or Storage work shown on that page. It is not a button. Keep the status in words on the page, and keep background status in the Background row or list, not in the search bar.

## Glass

On *Glass*, the launcher window blurs and tints what shows through. A colour that reads well on *Solid* may not read well on glass. [`glass.blood`](../src/look/glass.blood) checks the words over every grey a page can have.

1. **Mix colours against the surface beneath them.** Use `lk.tint`, `lk.mix` or `lk.line`. Keep the optional *Glow* at the window edge, the extra tint under the search and footer (`draw_calm`) and the plate under a translation (`wash`). LX1 draws no white outline on glass.
2. **Use ink for words on glass.** The styles in `Look` and the link colour from `linked` use ink.
3. **Give highlights a shape.**

| What to show | On glass |
|---|---|
| Found letters in a line of a note | The same stamp as in the list |
| A wrong letter in a text to type | A stamp as wide as the letter |
| The choices of a form that are not taken, faint | A line under the one that is |

4. **No faint words.** What is faint on the solid look is muted on glass. In *improve text*, the words waiting for a rewrite use muted ink directly on the pane.
5. **Use the theme’s neutral selection.** Draw it with `selection` or `row_ground` from [`flood.blood`](../src/look/flood.blood). On *Glass*, keep the native Liquid Glass highlight under the selected row. On *Solid* and in Settings, draw a flat fill. Give the words `lk.on_row(true)`. While something else has the keyboard, the row is a faint grey.
6. **Menus, dialogs, code and charts stay solid.** Draw a menu or a dialog with `look`, and give code and charts `lk.flat()`.
7. **LX1 is solid when macOS asks for it**, with Reduce Transparency or Increase Contrast. The saved choice stays, and settings say why under the row.
