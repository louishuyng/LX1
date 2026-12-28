# Architecture

Muỗi is one process with one window. It stays running with the window hidden, so opening it takes no start-up. This page is for people who change the code.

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
3. **A feature asks another feature at its door,** the file named after its folder. `ai` holds two features and the account that both use, so it has four doors: `ai.blood`, `chat.blood`, `improve.blood` and `account.blood`. `extensions` has four more, for the settings: `store.blood`, `owned.blood`, `ext_settings.blood` and `ext_pics.blood`. `files` has one more, `where.blood`: the settings show and change where to look.

`blood run tools/layers.blood -- src` checks the first and the third. When it stops you, the function usually lives in the wrong folder: move it instead of adding one that passes the call on.

## Files

`main.blood` is the main loop: it acts on the flags and calls macOS. `outside_tests.blood` gives random text to everything that reads what others send.

### `panel/`: the window and what every view shares

| File | What it holds |
|---|---|
| `state.blood`, `moves.blood` | All that Muỗi knows and every message, and what each message changes |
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
| `tabs.blood` | The *google* and *ask* tabs in the search bar: how they fold, the blood under them, and how often their shortcuts were used |
| `window.blood` | Placing and dragging the window, and the one function that puts the glass of macOS behind one or takes it away |
| `access.blood` | Asking for the Accessibility permission when something needs it, and going back after |
| `caps.blood` | Making Caps Lock a second ⌥ |
| `sound.blood` | Which action sounds, and playing it |
| `veins.blood` | The veins on the first screen: one line for each part of an open app's memory, and a pulse for its CPU |
| `pour.blood`, `gulp.blood` | The blood that covers a change of theme or window size, and the blood that lets the list out of the compact bar |

### `start/`: the intro

| File | What it holds |
|---|---|
| `start.blood` | Which screen is open, what was answered, what each key does, and the words |
| `start_page.blood` | The intro window, its keyboard controls and layout, and the non-input overlay that hands it off to the panel |
| `start_shapes.blood` | What the cells become: the word, key caps, folders, blocks and the panel, each as a list of lit cells |
| `start_letters.blood` | The signs of the keys on a cap, as a table |
| `start_cells.blood` | The points that leave one shape and form the next, the picture they make, and the thread that draws it |

### `look/`: how things are drawn

| File | What it holds |
|---|---|
| `look.blood`, `taste.blood` | The colours, font and sizes of a frame, and the themes and sizes the user picks from |
| `glass.blood` | Every number of the glass look, the background of a window, and the test that its words can be read over any page |
| `scroll.blood` | How every list scrolls, and which rows show |
| `flood.blood`, `drop.blood` | The selection every list shares, and the drop that marks a row |
| `keycaps.blood`, `controls.blood` | The one look of a key and of a button, and the switches and choices of settings |
| `prose.blood` | Drawing Markdown: the lines of an answer and the boxes around code |
| `icons.blood`, `icon_art.blood` | Muỗi's icons, drawn from SVG in the theme's colours |
| `art.blood`, `engraving.blood` | Pixel art, and the large engraved mosquito |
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
| `mac.blood`, `processes.blood` | Calls to AppKit and Carbon, and what the kernel says about processes |
| `pasteboard.blood`, `selection.blood` | Reading and writing the macOS clipboard, and the selected text of the app behind |
| `keychain.blood`, `transport.blood` | Keeping tokens, and HTTPS through `curl` |
| `own_files.blood` | The folders Muỗi keeps its own files in, which only this user can open |
| `web.blood`, `signed.blood` | Downloads through `curl`, and what a key of the maker signed |
| `heard_keys.blood` | The one file that hears keys pressed in other apps, only while filling in is on. It listens and cannot hold a key back |

### Features

| File | What it holds |
|---|---|
| `clipboard/clipboard.blood`, `clips.blood` | The clipboard view, and its history on disk |
| `emoji/emoji.blood`, `emoji_page.blood`, `emoji_motion.blood` | A worker loads the bundled catalogue, filters it by macOS version, and searches it in English and Vietnamese. The page keeps the grid, admits one new glyph per turn, and queues clipboard work for the main loop |
| `monitor/monitor.blood`, `usage.blood` | The activity monitor, and reading CPU, memory and disk |
| `files/files.blood` | File results in the main list: asking for them, how many stay, where they go, what a row says |
| `files/where.blood` | The question where Muỗi may look, the folders the user chose, and the *files* page in settings |
| `files/all_files.blood`, `sift.blood` | The page with every file that fits and its filters, and what each filter stands for |
| `files/index.blood`, `find.blood` | The names of the files on this Mac, packed in memory, and finding and ranking them on several cores |
| `files/watch.blood` | The two threads behind it: one owns the index and answers, one hears from macOS what changed in home. Folders outside home are compared with the disk when the panel opens |
| `links/links.blood` | Quick links: what one holds, finding and opening it |
| `links/links_page.blood`, `link_files.blood` | The links view and its form, and links from and to a file that Raycast reads too |
| `snippets/snippets.blood`, `snippet_words.blood` | Snippets: what one holds, finding, saving and pasting it, and why a name, a keyword or a text cannot stay |
| `snippets/snippet_page.blood`, `snippet_form.blood` | The snippets view and the row in the main list, and the form with its preview. Its name and its text are edited on a pad, as a note is |
| `snippets/snippet_files.blood`, `snippet_run.blood` | The list on disk, snippets from and to a file, and what they need from the main loop. The thread of functions does the reading and writing |
| `snippets/typed.blood`, `fill.blood` | Filling in while you type: finding a keyword in the last letters, and each step until its text stands there. Both only take values and give values |
| `snippets/fill_page.blood` | The one question about filling in, the apps where Muỗi does not listen, and how both are saved |
| `snippets/fill_run.blood` | When Muỗi may listen, and doing with macOS what `fill.blood` says. A thread of its own asks an app what stands before the caret |
| `notes/notes.blood` | Notes as files |
| `notes/note_rows.blood`, `note_view.blood`, `chart.blood` | The Markdown of a note as rows, drawing them, and Mermaid flowcharts |
| `notes/notes_page.blood`, `note_keys.blood`, `note_input.blood` | What keys and clicks do to notes, and where an input method such as Telex writes: in a note, or in the form of a snippet |
| `notes/note_window.blood`, `notes_run.blood` | The window that floats, the lists of notes, and what notes need from the main loop |
| `ai/ai.blood`, `task.blood`, `worker.blood` | One question at a time to either AI, answered by a thread of its own so that the panel never waits |
| `ai/chat.blood`, `chat_page.blood` | Asking the AI: the talk, what each key does, and how the page is drawn |
| `ai/improve.blood`, `improve_box.blood`, `improve_page.blood` | Improving the selected text: its steps, the small box beside the text, and what is said around it |
| `ai/account.blood`, `claude.blood` | The ChatGPT account, and Claude through an API key |
| `ai/oauth.blood`, `identity.blood` | Signing in, and checking who signed in |
| `ai/connect_tests.blood` | Tests of the sign-in and the answers, against a server on this Mac that behaves badly |
| `extensions/extensions.blood`, `ext_page.blood` | The open extension, its stack of screens, what each key does, and how they look |
| `extensions/ext_type.blood` | The screen with a text to type: what was right, its clock, and how it looks |
| `extensions/ext_protocol.blood`, `ext_files.blood`, `ext_run.blood` | What an extension and Muỗi say to each other, the folder and its fingerprint, and the thread that runs the program |
| `extensions/store.blood`, `store_page.blood`, `store_run.blood`, `catalogue.blood` | The store: when to look and what ↵ does, how it looks, the thread that downloads and proves, and the signed list |
| `extensions/owned.blood`, `ext_settings.blood`, `ext_pics.blood` | What the user chose for each extension, their pages in settings, and their pictures |
| `extensions/store_tool.blood`, `store_files.blood`, `store_rules.blood`, `store_pack.blood` | The tool of the store, which is a program of its own: checks an extension against the rules, packs them all and signs the list |
| `functions/functions.blood`, `fn_page.blood` | The open function: its question, form and result, what each key does, its shortcuts, and how it looks |
| `functions/fn_files.blood`, `fn_run.blood`, `fn_text.blood` | The folder of scripts and their headers, the thread that runs them and reads what they print, and that text as rows |
| `settings/settings.blood`, `settings_page.blood`, `keyboard.blood` | What the settings hold, how they look, and the keyboard shown while you record a shortcut |
| `settings/appearance.blood`, `fonts.blood` | The controls and the preview of the look page, and the font list |
| `update/update.blood`, `update_run.blood` | When Muỗi looks for a new version, and the thread that gets it, proves it and trades the two apps |
| `update/release.blood`, `sign.blood` | The signed file that names a version, and the maker's tool that signs it, which is a program of its own |
| `update/news.blood` | The page with what a version brought, and a moving picture of each thing |

## Rules worth knowing

- **A shortcut with ⌥ alone is registered system-wide while the panel shows.** An input method would otherwise turn ⌥M into `µ`.
- **Saved names never change.** `feature_id`, `choice_id`, `action_id` and `taste_id` are keys in the user's settings.
- **Colours and sizes come from `Look`.** A fixed colour breaks the light theme, and a fixed height breaks 18 pt text.
- **A new theme or window size waits for the blood.** The page changes `taste`; `change_look` puts it on, as `worn`, when the blood covers the window.
- **A token never leaves the Keychain and the worker thread.** A Claude key is in state only while its page is open. Neither is in defaults, logs or the arguments of a process.
- **An extension runs without Muỗi's permissions.** Muỗi starts itself with `--run-extension`, and that process turns into the program after telling macOS that it answers for itself. Never start one in another way.
- **An extension runs only with the files the user said yes to.** The hash is taken right before each start. Everything about the program happens on its own thread, so the panel never waits for it.
- **A function goes on when the user leaves.** It starts through `start_alone`, so it has no permissions of Muỗi either. `needs_muoi_up` keeps an update from ending it halfway.
- **The store has a key of its own.** Its list is signed, only ever gets newer, and names the SHA-256 of each zip and of the files in it. Files are proven in a hidden folder, then trade places with the old ones. What the user changed or made is never replaced without a second yes.
- **An extension is updated on its own only when it reaches no further.** A new command or a new word in `uses` waits for the user.
- **One sound for one action.** `cue_of` finds it from what the action changed. Set `s.cue` only for what that cannot see, and use `refuse` and `tell` for messages.
- **Muỗi starts a program with a list of arguments, never through a shell.** From macOS, each by its full path: `open`, `curl`, `trash`, `defaults`, `hidutil`, `tccutil`, `ditto`, `sw_vers`, `codesign`, `spctl`, `pkill`, `pmset` and `osascript`. Apart from those, only Muỗi itself, and the extensions and functions that the user said yes to.
- **Muỗi's own code calls native functions only from macOS.** `package.blood` lists each in `ffi`, and an `extern service` declares it where it is used. `ui` and `ui.app`, which come with Blood, call their own. None of it uses `std.Unsafe`: `image_rgba` in `system/mac.blood` copies the pixels that AppKit drew before it reads them.
- **An update needs two signatures.** The release file is signed with Muỗi's own key, and the app with Apple's Developer ID. Muỗi checks both, then asks Gatekeeper, and checks the app again right before the trade.
- **The old version stays until the new one runs.** Muỗi starts itself with `--trade-update`, and that process trades the two apps in one step. It puts the old one back when the new one does not say within 15 seconds that it runs.
- **The intro waits for a plain opening and depends only on the saved `start` line `over`.** An update acknowledges readiness before waiting for the intro window or showing its greeting. A rollback shows its note before offering an unseen intro.
- **A quit from macOS is a SIGTERM.** `answer_macos` sees to it, because the answer of pkg/ui would stop a log out.
- **A link never runs code.** `link_refusal` refuses `javascript:` and its like, and what opens the link is always written out, never filled in. A link from a file that leaves the web asks twice the first time.
- **File results may arrive after the row you see.** The panel never waits for them while you type. They always go below the apps and links, so none of those rows moves and <kbd>↵</kbd> opens one at once. When they arrive the selected row stays selected. On any other row <kbd>↵</kbd> waits up to 200 ms for the answer to the last letter. A question asked while folders are still being read is answered once more when they are, because its first answer can miss files.
- **No file name is read before the user says where.** `reads_files` is false on a new Mac until the question is answered. A Mac that had 1.0.0 goes on as it was.
- **A date is read only when it can change the list.** `dated` skips a file that no date could bring in. Only the *files* page reads them all, on the thread of the index.
- **The index of file names is never written to disk.** It is read again at each start and dropped when *files* is off.
- **A note belongs to the user.** `Shelf.save` compares the file with what it last read, and never writes over an edit made elsewhere. A text that could not be saved stays in memory and is tried again.
- **A snippet file that cannot be read is never written over.** `load_snippets` then sets `off`, and nothing is saved until Muỗi starts again. Only a damaged file is set aside, as `unread.json`.
- **All snippets together hold up to 8 MB.** The main loop copies them for each save, so `SNIPPETS_SIZE` is what keeps that turn short.
- **A snippet looks up at most 20 different values.** Each copy, date or id is work in the turn that pastes, so `MOST_VALUES` limits them, and the same date is written once.
- **A paste that waits is for one app.** A snippet with `{selection}` is dropped when the panel opens again or another app comes to the front.
- **A picture belongs to one window.** The floating note has its own copies of the key signs, uploaded with `upload_to`.
- **A talk with the AI is never written to disk.** `forget_chat` drops it when the panel closes.
- **The original text is on disk before Muỗi pastes over it.** See `keep_last` in `improve.blood`.
- **Settings live in the app's defaults,** under `dev.louishuyng.muoi`. Append new IDs to the tables. [ADR 4](adr/0004-keep-new-settings-separate.md) explains why the new entries stay out of the lists that 1.1.4 replaces.
- **`SIGUSR1` shows or hides the panel.** Use it to open Muỗi from another tool: `pkill -USR1 -x Muoi`.
