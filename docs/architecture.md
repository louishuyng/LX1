# Architecture

LX1 is one process with one window. It stays running with the window hidden, so opening it takes no start-up. This page is for people who change the code.

```mermaid
flowchart LR
  K[Key or shortcut] --> M[Msg] --> O[on: changes State]
  O --> D[draw: State to view]
  O -->|sets a flag| L[Main loop]
  L -->|calls macOS| O
```

*A handler never calls macOS. It sets a flag, and the main loop acts on it, itself or through a thread it started.*

## Layers

```mermaid
flowchart TD
  main --> panel
  main --> features
  panel <--> features["features: clipboard, monitor, files, links, snippets, notes, ai, functions, extensions, settings, update, start, emoji"]
  panel --> shared["shared: look, text, system"]
  features --> shared
```

*Calls go down. Only the panel and the features know each other both ways.*

1. **`look`, `text` and `system` know no feature.** They may use `State`, `Msg` and `Win`, and nothing else of the panel. Nobody uses what is in `main.blood`.
2. **Only the main loop and the threads it starts call macOS to change something.** Handlers set a flag. A function without `needs {…}` cannot call macOS, so the compiler holds this one.
3. **A feature asks another feature at its door,** the file named after its folder. `ai` holds two features and the account that both use, so it has four doors: `ai.blood`, `chat.blood`, `improve.blood` and `account.blood`. `extensions` has five more: `store.blood`, `owned.blood`, `ext_settings.blood` and `ext_pics.blood` for the settings, and `store_window.blood` for the window of the store. `files` has one more, `where.blood`: the settings show and change where to look.

4. **A file that ships uses nothing from a `*_tests` file,** also not in a `test` of its own. A release leaves those files out and reads every other test, so `blood check .` passes and the release does not build. Move such a test to a `*_tests` file.

`blood run tools/layers.blood -- src` checks all but the second. `make check-feature` uses the same folders to choose its tests: [Check one feature](../CONTRIBUTING.md#check-one-feature). When it stops you, the function or the test usually lives in the wrong place: move it instead of adding one that passes the call on.

## Files

`main.blood` is the main loop: it acts on the flags and calls macOS. `outside_tests.blood` gives random text to everything that reads what others send.

### `panel/`: the window and what every view shares

| File | What it holds |
|---|---|
| `state.blood`, `moves.blood` | All that LX1 knows and every message, and what each message changes |
| `leave.blood` | What a screen lets go of when it is left, and freeing pictures in the main loop |
| `panel.blood`, `bars.blood`, `rows.blood` | Drawing the panel, its search bar and footer, and the rows of the main list |
| `frame.blood`, `tall_list.blood` | How the window is divided into a list and a detail, and the list of tall rows |
| `wheel.blood` | Which list the wheel turns, and which row the keys are on |
| `features.blood` | The list of features, their names, shortcuts and options |
| `keys.blood`, `hotkeys.blood` | Shortcuts: defaults, how they are shown and saved, and which ones work now |
| `preferences.blood` | What 1.1.4 can save, what lives in separate lists and which edits reach disk |
| `import.blood`, `import_page.blood` | The import page, its shortcuts and what came over on this visit |
| `import_files.blood`, `import_work.blood` | The shared Raycast reader, preview, save and undo. The functions thread reads the chosen files and folder |
| `menu.blood` | The ⌘K menu: the actions of the selected row, their shortcuts and the filter |
| `apps.blood` | Finding apps, and the pinned ones |
| `search.blood`, `rank.blood`, `search_words.blood` | The search of the main list, how it ranks, and the words people type for a thing with another name |
| `search_cases.blood` | The maker's tool that measures that search, which is a program of its own |
| `suggestions.blood` | What you open most: learning it, ranking by it, forgetting it |
| `google.blood` | The Google search and its address |
| `tabs.blood` | [Google and Ask in the search bar](look-and-sound.md#google-and-ask-in-the-search-bar): *Icon and keys* shows the current shortcuts as you type, *Icon only* reveals them on hover or while holding the modifiers, and *Hidden* hides only the tabs. Long queries displace keys before icons. No usage counts. |
| `window.blood` | Placing and dragging the window, and the one function that puts the glass of macOS behind one or takes it away |
| `access.blood` | Asking for the Accessibility permission when something needs it, and going back after |
| `caps.blood` | Making Caps Lock a second ⌥ |
| `sound.blood` | Which action sounds, and playing it |
| `way_back.blood` | What shows when Settings or the store closes: the chain of windows, and the launcher that waits in it |
| `desk.blood` | What the windows of Settings and the store share: where they open, the search in the title bar and the footer |
| `tick_list.blood` | The filters of Files and of the store: a list of boxes to tick, with a count beside each |
| `stage.blood` | The picture and the words of an empty list and of a page that waits or asks, and the row that offers a new version |
| `situation.blood` | Which situation picture a page shows: one answer for the launcher, and one for the store |
| `compact.blood` | When the compact bar expands to show results |
| `mask.blood` | The logo in the search bar: its three sizes, its place, and the sign of the current job on it. Also the logo fitted into the cards of the look |
| `chores.blood` | What goes on in the background, as one list that is worked out each time and never stored. Each feature with such work adds a `ChoreId` and says how to open and stop it |
| `app_pictures.blood` | Which apps have their icon in the window, and drawing the next ones |
| `background.blood` | The row under the main list that tells about the chores, and the list it opens |
| `waits.blood` | What each window waits for, where the sign of that wait stands, and when it is due |
| `signs.blood` | The one clock of the signs of work, which sign of a window moves, and how it is painted without a new draw |
| `strip.blood` | Telling that a chore ended while the panel is closed, in the one way the user chose: the strip, a notification of macOS or only the list. A feature calls `tell_ended`, and nothing else may tell. The strip also tells what macOS did not take |

### `start/`: the intro

| File | What it holds |
|---|---|
| `start.blood` | Which screen is open, what was answered, what each key does, and the words |
| `start_page.blood` | The intro window, keyboard controls and layout |
| `start_shapes.blood` | Shortcut and choice previews |
| `start_letters.blood` | The signs of the keys on a cap, as a table |
| `setup.blood` | Live appearance preview |
| `opening.blood` | The opening scene: the logo, the strap that becomes the search field, and when each part moves |
| `setup_tabs.blood` | Google and Ask in the preview of the setup window, which has pictures of its own |

### `look/`: how things are drawn

| File | What it holds |
|---|---|
| `look.blood`, `taste.blood` | The colours, font and sizes of a frame, and the themes and sizes the user picks from |
| `palette.blood` | The light and the dark colours of every built-in theme, and the text colours worked out from them |
| `theme_book.blood`, `theme_files.blood`, `theme_storage.blood` | The user’s own themes: which one is worn, what a file may say, and the thread that reads and writes them. `app/LX1Appearance.m` tells when macOS turns light or dark |
| `fit.blood` | Cutting text to the room it has, by the width its letters have in the font the user picked. Whatever is drawn is cut here; `text/cut.blood` counts letters |
| `glass.blood` | Every number of the glass look, the background of a window, and the test that its words can be read over any page |
| `scroll.blood` | How every list scrolls, and which rows show |
| `flood.blood` | The selected row, for every list, menu and form. On glass, `app/RowGlass.m` puts a glass of macOS under it |
| `cards.blood` | Groups of rows on cards, for the settings and every window that is not the launcher |
| `drop.blood` | The Rails mark and the drop before a message |
| `keycaps.blood`, `controls.blood` | The one look of a key and of a button, and the switches and choices of settings |
| `prose.blood` | Drawing Markdown: the lines of an answer and the boxes around code |
| `icons.blood`, `icon_art.blood` | The sticker of each feature in its own colours, and the signs of keys |
| `work_sign.blood` | The strokes of work that runs, of its tick or cross, and of the three icons that hold them |
| `corner_mark.blood` | The mark in the corner of an app’s or an extension’s icon, and the icon cut away around it |
| `listed_signs.blood` | The signs in front of the rows of a list: networks, devices, times and templates |
| `marks.blood` | The small signs that stand beside words: arrows, a tick, a file, a copy and a video |
| `solid.blood`, `mascot.blood` | The pixels of the logo at the size of the screen, and the one picture beside the words of a page. The saved names keep the word mascot |
| `situation_art.blood`, `usage_art.blood` | The situation pictures and the levels of an app in Monitor as shapes, drawn in the colours of the theme |
| `art.blood` | The dither pattern, and an app icon in the style the user picked |
| `mesh.blood`, `pictures.blood` | Smooth shapes as triangles, and pictures on their way to the screen |

### `text/`: text without drawing

| File | What it holds |
|---|---|
| `plain.blood` | Text as people type it in a search, with or without accents |
| `cut.blood`, `words.blood` | Cutting text to a number of columns, and which words are new and where lines end |
| `markdown.blood` | The Markdown of an answer as lines of a page, also while half of it is still to come |
| `paths.blood` | Paths with `~` for the home folder |
| `blanks.blood` | The `{…}` parts of a quick link or a snippet: reading them, what they ask for, and filling them in |
| `pad.blood` | A text with a caret, a selection and undo, and the keys that need nothing else. It knows nothing of files, the clipboard or drawing |
| `heard.blood`, `telex.blood` | A key pressed in a different app as a plain value, and how little of it is kept; what Telex and VNI make of a word |

### `system/`: what macOS gives

| File | What it holds |
|---|---|
| `control_worker.blood` | Serial requests to the system controls in `app/LX1*.m`. Only an explicit command can request permission. |
| `brush.blood` | Drawing a row of text into pixels on any thread |
| `shrinker.blood` | Reading a picture from disk in the size it is drawn at, on any thread |
| `mac.blood`, `processes.blood` | Calls to AppKit and Carbon, and what the kernel says about processes |
| `pasteboard.blood`, `selection.blood` | Reading and writing the macOS clipboard, and the selected text of the app behind |
| `keychain.blood`, `transport.blood` | Keeping tokens, and HTTPS through `curl` |
| `own_files.blood` | The folders LX1 keeps its own files in, which only this user can open |
| `web.blood`, `signed.blood` | Downloads through `curl`, and what a key of the maker signed |
| `login.blood` | Whether macOS starts LX1 at login, and whether this start came from it |
| `notify.blood` | Notifications of macOS, sent by `app/LX1Notify.m`. Only the app holds that class, so a test sends nothing |
| `heard_keys.blood` | The one file that hears keys pressed in other apps, only while filling in is on. It listens and cannot hold a key back |

### Features

| File | What it holds |
|---|---|
| `clipboard/clipboard.blood`, `clips.blood` | The clipboard view, and its history on disk |
| `clipboard/clip_picture.blood` | The large picture of the selected copy, read by a thread of its own |
| `emoji/emoji.blood`, `emoji_page.blood`, `emoji_motion.blood` | A worker loads the bundled catalogue, filters it by macOS version, and searches it in English and Vietnamese. The page keeps the grid and queues clipboard work for the main loop |
| `emoji/emoji_pictures.blood` | The rows of the grid as pictures. The worker draws those in sight with its answer, then six more on each side, and the main loop only uploads them |
| `monitor/monitor.blood`, `usage.blood` | The activity monitor, and reading CPU, memory and disk |
| `monitor/usage_chart.blood` | The chart of the selected app, and the 300 ms in which it takes a new reading |
| `storage/storage.blood`, `disk_keys.blood` | What fills the disk: the suggestions, filters and ticks, what a review and a clean-up came to, and what each key does |
| `storage/disk_tree.blood` | All that was measured, packed into one row of numbers for each file or folder, and the rule for what may be ticked |
| `storage/disk_plan.blood`, `disk_scan.blood` | Which folders are measured, as what, and the thread that leads a scan: it hears the page and tells what was found |
| `storage/disk_walk.blood`, `disk_table.blood` | Up to 6 threads that read folders with `getattrlistbulk`, and the one table they add to. What a folder is comes from the whole list of the folder around it, so 1 thread and 6 find the same |
| `storage/disk_parts.blood` | Which folders the map shows, with true paths, at any moment of a scan: the large ones, one tile for the small ones, and shares that add up to 100 |
| `storage/disk_map.blood`, `disk_tiles.blood` | Where each tile is and how it moves, and how a tile looks and which words have room on it |
| `storage/storage_page.blood` | The page around the map |
| `storage/storage_run.blood` | The thread that runs the helper in `app/Storage.swift` for each look and each item, and how long what was measured stays |
| `storage/held.blood` | What the page and the measured trees take, the most they may, and how a fault ends them without the clean-up |
| `panel/storage_host.blood` | What Storage needs of the panel: the turn of the main loop with its channels, the keys that reach the menu or the Trash, and the pages that wait or ask |
| `storage/disk_chore.blood` | What Storage tells the list of background work |
| `files/files.blood` | File results in the main list: asking for them, how many stay, where they go, what a row says |
| `files/where.blood` | The question where LX1 may look, the folders the user chose, and the *files* page in settings |
| `files/all_files.blood`, `sift.blood` | The page with every file that fits and its filters, and what each filter stands for |
| `files/index.blood`, `find.blood` | The names of the files on this Mac, packed in memory, and finding and ranking them on several cores |
| `files/watch.blood` | The two threads behind it: one owns the index and answers, one hears from macOS what changed in home. Folders outside home are compared with the disk when the panel opens |
| `files/file_icons.blood` | The icons of macOS for the files on screen, drawn by a thread of their own and let go with the screen |
| `links/links.blood` | Quick links: what one holds, finding and opening it |
| `links/links_page.blood`, `link_files.blood` | The links view and its form, and links from and to a file that Raycast reads too |
| `snippets/snippets.blood`, `snippet_words.blood` | Snippets, in a namespace of its own: what one holds, finding it, and why a name, a keyword or a text cannot stay |
| `snippets/snippet_page.blood`, `snippet_form.blood` | The snippets view and the row in the main list, and the form with its preview. Its name and its text are edited on a pad, as a note is |
| `snippets/snippet_files.blood`, `held.blood` | The list on disk and snippets from and to a file, which the thread of functions reads and writes. What the page and filling in hold, and the most they may |
| `panel/snippets_host.blood` | What Snippets needs of the panel: saving, pasting, the lent clipboard, and the turns of the main loop |
| `snippets/typed.blood`, `fill.blood` | Filling in while you type: finding a keyword in the last letters, and each step until its text stands there. Both only take values and give values |
| `snippets/fill_page.blood` | The one question about filling in, the apps where LX1 does not listen, and how both are saved |
| `snippets/fill_run.blood` | When LX1 may listen. A thread of its own asks an app what stands before the caret |
| `notes/notes.blood`, `note_history.blood` | Notes as files and undo across visits |
| `notes/note_rows.blood`, `note_renew.blood`, `note_syntax.blood`, `note_view.blood`, `chart.blood` | Markdown rows, laying out only what changed of them, fenced code highlighting, drawing and Mermaid flowcharts |
| `notes/notes_page.blood`, `note_keys.blood`, `note_vim.blood`, `panel/notes_host.blood` | What keys and clicks do to notes, and where an input method such as Telex writes: in a note, or in the form of a snippet |
| `notes/note_window.blood`, `notes_run.blood` | The window that floats, the lists of notes, and what notes need from the main loop |
| `notes/note_media.blood`, `media_paste.blood`, `app/LX1Paste.h` | A paste belongs to one selection. A worker checks free space, copies in chunks and publishes a complete file in `media`. Only the Markdown link enters undo history |
| `notes/media_view.blood`, `app/LX1Paper.m` | The desktop worker decodes visible pictures and video posters. Each window owns its uploaded images. A reply from a closed view cannot bring a picture back |
| `notes/media_cleanup.blood` | Recheck notes, templates and file contents before moving unreferenced copies to the Trash. An unreadable note stops cleanup |
| `notes/templates.blood`, `template_page.blood` | Templates as files and the ones built in, and how they look under an empty note and in a list of their own |
| `notes/note_actions.blood` | What <kbd>⌘K</kbd> offers for a note, in the launcher and in the window that floats |
| `notes/note_desk.blood` | One worker reads templates, writes exports, prepares thumbnails and handles Trash requests. One request at a time fits the reply channel |
| `notes/note_export.blood` | A note as Markdown with its media, and as the blocks that `app/LX1Paper.m` breaks into the pages of a PDF |
| `panel/notes_host.blood` | The logo in the title row of the window that floats. Place and size are those of `panel/mask.blood` |
| `ai/ai.blood`, `task.blood`, `worker.blood` | Ask, Improve and their account, in a namespace of their own. One question at a time to either AI, answered by a thread of its own so that the panel never waits |
| `ai/chat.blood`, `chat_page.blood` | Asking the AI: the talk, what each key does, and how the page is drawn |
| `ai/improve.blood`, `improve_box.blood`, `improve_page.blood` | Improving the selected text: its steps, the small box beside the text, and what is said around it |
| `ai/improve_lane.blood` | The line and the signs beside the words of that box, the seconds of a long wait, and what VoiceOver says |
| `ai/account.blood`, `claude.blood` | The ChatGPT account, and Claude through an API key |
| `ai/oauth.blood`, `identity.blood` | Signing in, and checking who signed in |
| `ai/connect_tests.blood` | Tests of the sign-in and the answers, against a server on this Mac that behaves badly |
| `panel/ai_host.blood` | What Ask, Improve and the account need of the panel: the selected text, the lent clipboard, the browser for a sign-in, and the turns of the main loop. `panel/ai_limits_tests.blood` holds the largest real talk and text |
| `extensions/extensions.blood`, `ext_page.blood` | The open extension, its stack of screens, what each key does, and how they look |
| `extensions/ext_type.blood` | The screen with a text to type: what was right, its clock, and how it looks |
| `extensions/ext_protocol.blood`, `ext_files.blood`, `ext_run.blood` | What an extension and LX1 say to each other, the folder and its fingerprint, and the thread that runs the program |
| `extensions/ext_memory.blood` | The extension worker samples each running process tree once a second and confirms a memory stop before it reports one |
| `extensions/store.blood`, `store_run.blood`, `catalogue.blood` | The store: when to look and what an offer can do now, the thread that downloads and proves, and the signed list |
| `extensions/store_window.blood`, `store_find.blood` | The window of the store: what it has open and what each key does, and its search, filters and order |
| `extensions/store_draw.blood`, `store_detail.blood`, `store_shot.blood`, `store_art.blood` | How that window looks: the list and the filters, the page of one extension, its screens as pictures, and the icons, which load while the window is open |
| `extensions/held.blood` | What the open program, the window of the store and its list hold in bytes, and the limits of the three |
| `panel/extensions_host.blood` | What an open extension needs of the panel: its rows, what each key does, how its screens are drawn, its page in settings, and the turns of the main loop |
| `panel/store_host.blood` | What the store needs of the panel: its window, what each key does, the frame of its page, and the turns of the main loop |
| `extensions/owned.blood`, `ext_settings.blood`, `ext_pics.blood` | What the user chose for each extension, their pages in settings, and their pictures |
| `extensions/store_tool.blood`, `store_files.blood`, `store_rules.blood`, `store_pack.blood` | The tool of the store, which is a program of its own: checks an extension against the rules, packs them all and signs the list |
| `functions/functions.blood`, `fn_page.blood` | The open function: its question, form and result, what each key does, its shortcuts, and how it looks |
| `functions/fn_chores.blood` | The runs of functions as chores: which ones count, opening and stopping one |
| `functions/fn_face.blood` | Which sign the icon of a function has, how long a result stays, and the sign at the search bar |
| `functions/fn_files.blood`, `fn_run.blood`, `fn_text.blood` | The folder of scripts and their headers, the thread that runs them and reads what they print, and that text as rows |
| `settings/settings.blood`, `settings_page.blood`, `keyboard.blood` | What the settings hold, how a row looks, and the keyboard shown under the shortcuts |
| `settings/settings_window.blood`, `settings_moves.blood` | The settings window: its tabs, search, tables and footer, and what its keys and clicks do |
| `settings/settings_form.blood`, `settings_art.blood` | The controls of the look, and the pictures of the window, which go when it closes |
| `settings/appearance.blood`, `fonts.blood`, `window_size.blood` | The preview of the look page, the font list, and sizing the launcher |
| `update/update.blood`, `update_run.blood` | When LX1 looks for a new version, and the thread that gets it, proves it and trades the two apps |
| `update/release.blood`, `sign.blood` | The signed file that names a version, and the maker's tool that signs it, which is a program of its own |
| `update/news.blood` | The page with what a version brought, and a moving picture of each thing |
| `panel/update_host.blood` | What Update needs of the panel: starting the look and the trade, the greeting, and the rows and the layout of the news |

## Rules worth knowing

- **A shortcut with ⌥ alone is registered system-wide while the panel shows.** An input method would otherwise turn ⌥M into `µ`.
- **What a screen loads goes when the screen goes.** See [Memory](#memory).
- **Saved names never change.** `feature_id`, `choice_id`, `action_id` and `taste_id` are keys in the user's settings.
- **Colours and sizes come from `Look`.** A fixed colour breaks the light theme, and a fixed height breaks 18 pt text.
- **Apply the new look directly.** The page changes `taste`. The main loop calls `change_look` to update `worn` and the panel geometry.
- **A token never leaves the Keychain and the worker thread.** A Claude key is in state only while its page is open. Neither is in defaults, logs or the arguments of a process.
- **An extension runs without LX1's permissions.** LX1 starts itself with `--run-extension`, and that process turns into the program after telling macOS that it answers for itself. Never start one in another way.
- **An extension runs only with the files the user said yes to.** The hash is taken right before each start. Everything about the program happens on its own thread, so the panel never waits for it.
- **A function goes on when the user leaves.** It starts through `start_alone`, so it has no permissions of LX1 either. It is a chore until the user has seen how it ended. `needs_lx1_up` keeps an update from ending it halfway.
- **The store has a key of its own.** Its list is signed, only ever gets newer, and names the SHA-256 of each zip and of the files in it. Files are proven in a hidden folder, then trade places with the old ones. What the user changed or made is never replaced without a second yes.
- **An extension is updated on its own only when it reaches no further.** A new command or a new word in `uses` waits for the user.
- **One sound for one action.** `cue_of` finds it from what the action changed. Set `s.cue` only for what that cannot see, and use `refuse` and `tell` for messages.
- **LX1 starts a program with a list of arguments, never through a shell.** From macOS, each by its full path: `open`, `curl`, `trash`, `defaults`, `hidutil`, `tccutil`, `ditto`, `sw_vers`, `codesign`, `spctl`, `pkill`, `pmset` and `osascript`. Apart from those, only LX1 itself, and the extensions and functions that the user said yes to.
- **LX1's own code calls native functions only from macOS.** `package.blood` lists each in `ffi`, and an `extern service` declares it where it is used. `ui` and `ui.app`, which come with Blood, call their own. None of it uses `std.Unsafe`: `image_rgba` in `system/mac.blood` copies the pixels that AppKit drew before it reads them.
- **An update needs two signatures.** The release file is signed with LX1's own key, and the app with Apple's Developer ID. LX1 checks both, then asks Gatekeeper, and checks the app again right before the trade.
- **The old version stays until the new one runs.** LX1 starts itself with `--trade-update`, and that process trades the two apps in one step. It puts the old one back when the new one does not say within 15 seconds that it runs.
- **The intro waits for a plain opening and depends only on the saved `start` line `over`.** An update acknowledges readiness before waiting for the intro window or showing its greeting. A rollback shows its note before offering an unseen intro.
- **A quit from macOS is a SIGTERM.** `answer_macos` sees to it, because the answer of pkg/ui would stop a log out.
- **A link never runs code.** `link_refusal` refuses `javascript:` and its like, and what opens the link is always written out, never filled in. A link from a file that leaves the web asks twice the first time.
- **File results may arrive after the row you see.** The panel never waits for them while you type. They always go below the apps and links, so none of those rows moves and <kbd>↵</kbd> opens one at once. When they arrive the selected row stays selected. On any other row <kbd>↵</kbd> waits up to 200 ms for the answer to the last letter. A question asked while folders are still being read is answered once more when they are, because its first answer can miss files.
- **No file name is read before the user says where.** `reads_files` is false until the question is answered.
- **A scan of the disk is never written to disk,** and reads no contents. It has a thread of its own, and one folder at a time comes back to the main loop. macOS can hold a thread that opens a folder until you answer its question, so nothing ever waits for the threads that read: a quit gives them half a second and then ends the process.
- **Storage never clears by path alone.** The helper takes the token of the review, holds the item beside its place, compares it again, and only then moves or deletes what it holds. What it cannot say for sure counts as the worst. `tools/test-storage.py` tries this on invented files.
- **A date is read only when it can change the list.** `dated` skips a file that no date could bring in. Only the *files* page reads them all, on the thread of the index.
- **The index of file names is never written to disk.** It is read again at each start and dropped when *files* is off.
- **A note belongs to the user.** `Shelf.save` compares the file with what it last read, and never writes over an edit made elsewhere. A text that could not be saved stays in memory and is tried again.
- **A snippet file that cannot be read is never written over.** `load_snippets` then sets `off`, and nothing is saved until LX1 starts again. Only a damaged file is set aside, as `unread.json`.
- **All snippets together hold up to 8 MB.** The main loop copies them for each save, so `SNIPPETS_SIZE` is what keeps that turn short.
- **A snippet looks up at most 20 different values.** Each copy, date or id is work in the turn that pastes, so `MOST_VALUES` limits them, and the same date is written once.
- **A paste that waits is for one app.** A snippet with `{selection}` is dropped when the panel opens again or another app comes to the front.
- **Emoji are drawn by the worker, not by the renderer.** The first drawing of an emoji takes macOS about 0.3 ms, and the renderer has room for about 300 of them before it starts over. A row comes as one picture instead, with the same pixels. Symbols stay text, because they have the colour of the theme.
- **A picture belongs to one window.** The floating note has its own copies of the key signs, uploaded with `upload_to`.
- **A talk with the AI is never written to disk.** `forget_chat` drops it when the panel closes.
- **A clipboard on loan comes back, also when LX1 quits.** `end_improve` and `end_typing` wait for the app that is copying or pasting, and then return it. What someone copied since stays.
- **The original text is on disk before LX1 pastes over it.** See `keep_last` in `improve.blood`.
- **Settings live in the app's defaults,** under `sh.lx1.app`. Append new IDs to the tables. [ADR 4](adr/0004-keep-new-settings-separate.md) explains why the new entries stay out of the lists that 1.1.4 replaces.
- **`SIGUSR1` shows or hides the panel.** Use it to open LX1 from another tool: `pkill -USR1 -x LX1`.

## Memory

LX1 runs all day with its windows closed, so what stays in memory stays for hours. The rule is short: **what a screen loads for itself goes when the user leaves the screen,** by <kbd>Esc</kbd>, by a shortcut that opens a different screen, or by closing the panel.

```mermaid
flowchart LR
  A[Screen is open] -->|a different screen| B[leave_view]
  A -->|the panel closes| C[rest_panel] --> B
  B -->|text and lists| D[Dropped at once]
  B -->|pictures| E[loosen] -->|main loop| F[free_loose]
```

*A handler cannot free a picture, because that calls macOS. It puts the picture in `s.loose`, and the main loop frees it.*

`leave_view` and `rest_panel` are in [`src/panel/leave.blood`](../src/panel/leave.blood). Windows of their own, such as Settings and a floating note, free what they hold when they close.

A launcher that opened Settings or the store only hides. It keeps its page until the window closes and shows it again. When something else needs the launcher meanwhile, `land_panel` lets the page go through `rest_panel` first.

These stay on purpose, and each has a limit:

| What stays | Why | Until |
|---|---|---|
| Apps, file names, clips, note texts, links and snippets | The search answers from memory | The feature is turned off, or the item is deleted |
| A conversation in *ask* | You can look something up and come back | The panel closes |
| A form you changed and did not save | It would lose what you typed | You save or discard it |
| Output of a function you have not looked at, up to 1 MiB for each function | You left while it ran, or a strip leads to it | You looked at it and left |
| The icons of up to 88 apps | The list opens and scrolls without an empty row. A window holds only 256 pictures, so the rows in sight and ten on either side come first | An app far from the rows in sight, the one drawn longest ago first. `app_pictures.blood` |
| A visible system command sticker, at one size per window | The row or the picker header needs it. A failed upload uses the existing System icon without retrying every frame. | The row scrolls out of sight, the picker closes or the view changes |
| The active *Keep awake* assertion and its deadline | The Mac must stay awake after the launcher closes. Automatic updates wait. | Stop, expiry, disabling the command, quitting or a manual update |
| What *storage* measured, up to 8 MB. A disk with 5.6 million files took 4 MB | A scan reads the whole disk, and you may come back for a second look or to clear what you ticked | 15 minutes after you left, or 12 hours when you ticked something. `age_disk`, with a test in `leave_tests.blood` |
| The user's own templates, up to 100 of at most 64 KB. The one shown beside the list goes with the list | <kbd>⌘N</kbd> shows them without waiting for the disk | Notes is turned off |
| The window of a floating note, with its logo | A note that opens again at once | 10 seconds after it closes |
| Undo, redo and caret for up to 12 closed notes, 4 MiB total including allowances for edit buffers | Reopening a saved note picks up where you left off. Pending writes stay separate. | Oldest first at either limit, or when the file changes elsewhere, the note is deleted, the folder changes, Notes is turned off or LX1 quits |
| The logo in the search bar, one picture of at most 62 KB | Every page with a search shows it, and going from one to the next must not flash | The launcher closes, or the theme, place or size changes |
| Up to 16 app icons in colour | The next opening shows them at once | A newer icon takes the place |

### How it is proved

[`leave_tests.blood`](../src/panel/leave_tests.blood) holds the rule as a small model: which screen is open, whether it loaded something, whether Settings is open. `verify`, the model checker that comes with Blood, visits **every** state that model can reach. Then it takes each step in the real `State` and compares. It also counts each picture that is made and freed. A test of one path can miss a screen. This one cannot, because `next_view`, `held_in` and `fill` match every `View`: a new screen does not compile until they say what it holds.

[`limits.blood`](../src/panel/limits.blood) ends one feature that takes too much or fails, and the launcher goes on. An open note never ends for its undo: past 400 steps or 64 MiB it drops the oldest steps and always keeps the newest. A feature in a namespace of its own sees no `State`: what it needs from there, or from the main loop, is in `src/panel/<feature>_host.blood`. [`work.blood`](../src/system/work.blood) counts what a worker costs. [ADR 6](adr/0006-a-feature-stands-alone.md) says what they cannot catch.

The proof sees what is in `State`. It does not see memory that macOS or Metal keeps for a window. For that, `make rest` opens and leaves the screens of the real app 45 times and compares its memory after round 25 with its memory after round 45. The hidden app then takes more than right after a start, because macOS keeps freed blocks for the next use. That part levels off. Memory that a screen forgets does not.
