# Write an extension

An extension is a small program in any language. It tells LX1 what to show as JSON, one object a line, and LX1 draws it in the user's theme, font and size. It has four kinds of screens: a list, a page, a form and a text to type.

See [Components](https://lx1.sh/components/) for previews, code you can copy and the messages behind each action.

Three complete ones are in [extensions](../extensions), all in Ruby: *Ports*, *Homebrew*, and *Blood Rush*, a typing test that keeps results. To try one, copy its folder to `~/.config/lx1/extensions`. In LX1, type `/extensions`, select the extension and press <kbd>↵</kbd>. To give yours to other people, read [Publish an extension](publish-an-extension.md). To let Claude Code or Codex write it with you, add the [skills](skills.md).

![The Extensions list has Blood Rush selected above Homebrew and Ports, followed by a separate store row.](media/steps/extension-find.webp "The example Extensions list shows Blood Rush, Homebrew, and Ports.")

See [the Hello example](#start-with-one-file) for the fields in `lx1.json` and [the store’s file list](publish-an-extension.md#files) for the extra fields it requires. To test local changes, [run the extension from your checkout](publish-an-extension.md#from-zero-to-accepted). If it fails, check [limits and error output](#limits).

## Get one from the store

The store is a window of its own. Type `/store`, or open *Settings* → *Extensions* and press the button beside the store.

![The store with a list of ten extensions, and the page of Blood Rush with its pictures.](media/steps/store-window.webp "Move through the list. The page beside it follows.")

- <kbd>↑</kbd> <kbd>↓</kbd> move through the list, and typing searches names, keywords and authors.
- <kbd>⌘F</kbd> opens the filters: a category, what an extension touches, what you installed, and the order. <kbd>↵</kbd> or a space ticks one. The line over the list says what narrows it, and <kbd>Esc</kbd> clears it.
- <kbd>←</kbd> <kbd>→</kbd> show the next picture while the search is empty. <kbd>⌘[</kbd> and <kbd>⌘]</kbd> always do.
- <kbd>↵</kbd> installs, updates or opens the extension. Read *Before you install* first: it says what the extension touches and which program it starts.
- <kbd>⌘K</kbd> has the rest: its settings, its source on GitHub, a link to copy, and moving it to the Trash.

![The filters of the store beside the page of Case Converter, with Developer ticked.](media/steps/store-filters.webp "⌘F opens the filters, and Esc goes back to the list.")

Close the store, and you are back in the launcher or in Settings, where you came from.

## Start with one file

![The finished Hello extension displays From Python.](media/steps/extension-hello-page.webp)

1. In LX1, press <kbd>⌘,</kbd> for settings. Open the *Extensions* tab and press the button beside *Folder*. LX1 creates `~/.config/lx1/extensions` if needed and opens it.
2. Make a folder named `hello` in it, with this `lx1.json`:

   ```json
   {
     "lx1": 1,
     "id": "hello",
     "title": "Hello",
     "about": "Says hello",
     "run": ["/usr/bin/python3", "hello.py"]
   }
   ```

3. Beside it, make `hello.py`:

   ```python
   import json

   print(json.dumps({"show": "page", "title": "hello", "text": "# Hello\n\nFrom **Python**."}), flush=True)
   ```

4. Open LX1, type `hello`, select *Hello* and press <kbd>↵</kbd>. Check that the prompt shows `/usr/bin/python3 hello.py` in `~/.config/lx1/extensions/hello`.

   ![The Run Hello prompt shows /usr/bin/python3 hello.py, with Run it and Back actions.](media/steps/extension-hello-trust.webp "This example uses the folder ~/hello. Extensions run as you and can read your files or go online. They get none of LX1’s permissions or tokens.")

5. Press <kbd>↵</kbd> to allow the command you just wrote, or <kbd>Esc</kbd> to go back. When you allow it, the page shows the heading *Hello* and the line *From Python.*

`/usr/bin/python3` needs Apple's Command Line Tools. `/usr/bin/ruby` comes with macOS.

| In `lx1.json` | Meaning |
|---|---|
| `lx1` | The version of this format, `1` |
| `id` | The name of the folder |
| `title`, `about` | The name to search for, and one line about it |
| `run` | The program and its arguments. No shell reads them, so `*`, `$` and `\|` are plain text |

The store asks for [more fields](publish-an-extension.md#files). An extension of your own needs none of them.

The program starts in its own folder. It can find tools from Homebrew, `/usr/local/bin`, `~/.local/bin` and mise.

What it saves belongs in the folder that `LX1_DATA` names in its environment: `~/.config/lx1/extension-data/<id>`. LX1 makes it before the program starts, and only your account can open it. It is not part of the extension's own files, so saving there does not make LX1 ask again.

## Try it

From the repository root, run `make try id=my-tool` for an extension you wrote in `extensions/my-tool`. This creates a link under `~/.config/lx1/extensions`. It will not replace an existing folder or link.

![Example review: Hello asks to run /usr/bin/python3 hello.py. Check the path before you approve.](media/steps/extension-hello-trust.webp)

Open LX1, type the extension title and check the command and folder before allowing it. Edit the program, close the extension and open it again. LX1 checks the extension files and asks again if they changed. Keep saved data in `LX1_DATA`, outside the linked folder.

Before submitting, run `make check-extension id=my-tool`. This checks the package, not the interaction you just tried.

## Debug it

![A page response in LX1. This Python example displays Hello and From Python.](media/steps/extension-hello-page.webp)

From the repository root, replay a selection in the sample program:

```sh
printf '%s\n' '{"on":"pick","screen":"words","id":"hello","action":"read"}' | /usr/bin/ruby extensions/_template/main.rb
```

Expect a page titled *hello* containing “What you say when you meet someone.” To see the list instead, send `{"on":"open"}`.

Write one JSON object per line to standard output and flush it. Send diagnostics to standard error. If the program exits without an answer, check the last line of standard error shown by LX1. See [Limits](#limits).

## lx1.json

For a local extension, set `lx1` to 1, match `id` to the folder name, give it a nonblank `title` and supply a nonempty `run` array. The first entry names the program. Each remaining entry is one argument. No shell expands them. The local reader accepts a manifest up to 65,536 bytes. `about` is optional locally.

Design `icon.png` in your own style. It doesn’t have to look like LX1. In lists, the Store, Settings and the extension header, LX1 neither tints your artwork to match the theme nor replaces it with a line icon. The same colour settings as for app icons still apply: *grayscale*, *on selection* and *full colour*.

Inside a screen, choose from [89 named icons](#a-list) or use your own images.

### Settings

`settings` is a list of [fields](#a-form) that the user fills in. LX1 shows them on the page of your extension in *Settings* and sends their values with every line.

```json
{
  "settings": [
    { "id": "place", "label": "Place", "needed": true },
    { "id": "drafts", "label": "Drafts", "kind": "switch", "value": "yes" },
    { "id": "token", "label": "Token", "kind": "secret" }
  ]
}
```

- The line that opens your extension is then `{"on":"open","n":1,"settings":{"place":"Huế","drafts":"yes","token":"…"}}`.
- When a field with `"needed": true` is empty, LX1 asks for it before your program starts.
- A `secret` setting shows dots. LX1 keeps the value in macOS Keychain on this Mac, without iCloud sync. Before typing, the user sees which extension receives it and that it can send it to a service. Never log it or echo it in a reply.
- For the Store, include `"network"` in `uses` and put `Token destination: https://api.example.com` on its own line in your README. Replace the example with the host that receives the token. Leave out paths, credentials, ports and queries. Do not put values, defaults or options in secret fields in the manifest or Store shots.

![The titles in the Extensions list come from each manifest. Blood Rush appears above Homebrew and Ports.](media/steps/extension-find.webp)

See [Hello](#start-with-one-file) for a working manifest. For the store, include `about`, `version`, `author`, `license`, `category`, `words`, `uses` and `from` as shown in [Files](publish-an-extension.md#files). Check the [store rules](publish-an-extension.md#rules) for field limits and allowed commands.

## What LX1 sends

One object a line, on standard input.

![Submitting this review form sends the comment and verdict to the extension.](media/steps/extension-form.webp)

| Line | When |
|---|---|
| `{"on":"open"}` | The user opened the extension |
| `{"on":"pick","screen":"…","id":"…","action":"…"}` | The user chose an action. `id` is the selected item of a list, and empty on a page |
| `{"on":"send","screen":"…","values":{"…":"…"}}` | The user sent a form |
| `{"on":"typed","screen":"…","ms":30000,"right":212,"wrong":9,"keys":230,"done":false}` | The user finished [a text to type](#a-text-to-type) |
| `{"on":"search","screen":"…","text":"…"}` | The user typed in a list with `"filter":"program"` and rested for 0.12 seconds |
| `{"on":"more","screen":"…","after":"…"}` | The user is near the end of a list with `"more":true`. `after` is the `id` of its last row |
| `{"on":"sampled","hex":"#336699"}` | The user picked [a colour on the screen](#something-to-do). `hex` is empty after <kbd>esc</kbd>, and then it needs no answer |
| `{"on":"back","screen":"…"}` | The user went back to `screen`. Needs no answer |

Each line that waits for an answer has a number, `"n"`. Put the same `"n"` in your answer, so that a late one never takes the place of a newer one. A `search` and a `more` need it.

**While you work.** If the extension is still opening, working or waiting after 350 ms, LX1 shows a running sign in the header, not in place of the icon. It respects Reduce Motion and stops on completion, failure, cancellation or leaving the screen. Don’t send a spinner. To show how far you’ve got, send a page with `"kind":"busy"` and `progress` from 0 to 1. Replace it with the same `id` when done. See [Status and progress](https://lx1.sh/components/#status).

A program may stay and wait for the next line, or end after a screen. The screen stays, and LX1 starts the program again for the next *pick*, *send* or *typed*.

## What you send

One object a line, on standard output. Print each line at once: in Python, use `print(…, flush=True)`.

### A list

Send this list, then type `5000` in LX1 to find the `5000 node` row.

![The 5000 node row is selected, with 127.0.0.1 and a new tag.](media/steps/extension-list.webp "The example list is filtered to port 5000.")

```json
{
  "show": "list",
  "id": "all",
  "title": "ports",
  "items": [
    { "id": "1", "title": "5000 node", "note": "127.0.0.1", "tag": "new" }
  ],
  "actions": [
    { "id": "read", "title": "read" },
    { "id": "stop", "title": "stop…" }
  ]
}
```

`note` is muted text after the title, and `tag` is one word at the right edge. LX1 searches the items itself, so typing never waits for you.

A row can also have an `icon`, which says what it is, such as `folder` or `warning`. `tick` is `yes`, `part` or `no` and puts a box before the row. `progress` is from 0 to 1. `actions` names the actions that fit the row.

The names for `icon`: `add`, `appearance`, `apps`, `bluetooth`, `book`, `bookmark`, `branch`, `bug`, `building`, `cache`, `calculator`, `calendar`, `camera`, `cart`, `chart`, `chat`, `clipboard`, `clock`, `close`, `cloud`, `code`, `disk`, `document`, `done`, `down`, `downloads`, `edit`, `emoji`, `extension`, `favorite`, `flag`, `folder`, `headphones`, `hidden`, `image`, `inbox`, `info`, `key`, `keyboard`, `laptop`, `left`, `like`, `link`, `list`, `lock`, `mail`, `map`, `mic`, `money`, `music`, `mute`, `note`, `notification`, `pause`, `people`, `person`, `phone`, `pin`, `play`, `power`, `question`, `rain`, `refresh`, `remove`, `right`, `screen`, `search`, `settings`, `sleep`, `sound`, `speed`, `status`, `stop`, `store`, `sun`, `tag`, `terminal`, `text`, `tool`, `translate`, `trash`, `up`, `upload`, `video`, `visible`, `warning`, `web`, `wifi`, `window`.

**Search by your program.** With `"filter": "program"` LX1 sends you the words as `search`, and you answer with the list that fits them, with `filter` in it again. The old rows stay until yours come.

**More rows.** With `"more": true` LX1 asks for the next rows near the end. Answer with only the new ones and `"add": true`. An answer without `"more": true` is the end.

```json
{ "show": "list", "id": "all", "add": true, "more": true, "n": 5,
  "items": [{ "id": "41", "title": "8080 ruby" }] }
```

**A changed row.** The same `"add": true` changes the row with the same `id`, adds one that is new, and takes one away with `"gone": true`. You can send it at any time, for example when a picture has arrived.

**Emphasise part of a title.** Keep the plain `title` for search and Copy. In [Marked titles](https://lx1.sh/components/#title-runs), the S in *httpServer24* stands out. Each of the 1 to 32 entries in `titleRuns` has `text` and may have a colour role in `tone` and a boolean `bold`. Joined in order, the runs must match the title byte for byte. Never split a grapheme, such as a letter and its accent. VoiceOver reads the name and the emphasis.

**Replace the icon.** Set `mark` to a short label like `"aB"` (up to four columns) or a still canvas with an `id`, `"box":[32,32]` and 1 to 8 shapes. Keep an `icon` as a fallback. [Clock marks](https://lx1.sh/components/#mark) use `day` and `night` for faces and `text` for hands. LX1 adjusts the hands for at least 3:1 contrast. Include the time in `note` so VoiceOver can read it with the title. No image file is needed.

**Preview a row.** Put `text` and `facts` in the item’s `page`. Add `parts` to replace the text or picture on screen, not the facts. VoiceOver reads the text and facts. [Row details](https://lx1.sh/components/#row-detail) shows a tick 123 milliseconds into a second. Try <kbd>↑</kbd> <kbd>↓</kbd> or your list keys (<kbd>⌃K</kbd> <kbd>⌃J</kbd> by default). The preview follows the selection. <kbd>↵</kbd>, <kbd>⌘K</kbd> and Copy still act on the row.

Marks and row previews are static. Send shapes inline, without files, clicks, focus, nested lists, scroll areas or `draw` updates. Use [colour roles and limits](#limits) for these fields.

### A page

Send this page to show a heading and body text above a table with the process number.

![The node heading and Markdown text sit above a table showing process 833.](media/steps/extension-page.webp "The example page displays Markdown and a process fact.")

```json
{
  "show": "page",
  "title": "node",
  "text": "# node\n\nMarkdown.",
  "facts": [{ "name": "process", "value": "833" }],
  "actions": [{ "id": "stop", "title": "stop…" }]
}
```

`facts` is a table under the text. The first three always show, and the first five in a larger window.

**Line up a heading with the facts.** In a page with [layout parts](https://lx1.sh/components/#layout), start a row of height `26` with `{"kind":"space","w":"inset"}`, then put the heading in a bold text part. Leave the row’s gap at zero. This space matches the 10 points inside each side of the facts table. A numeric width grows with the text. Use `"inset"` only for the width of a space in a row.

**Layout in the ten LX1 examples.** Follow [Layout, space and type](layout.md). Use 13 for body text and 16 on a 20-point line for a page title. Only the speed in Blood Rush and the time in Unix Time use 22 on a line of 26, once per page or list detail. Leave 4, 8, 12, 16 or 24 between groups and 12 after a drawn icon. Line up the words above Information with its names. Both the heading and each fact take 26 points. LX1 scales these sizes with the text, except for the fixed 10-point inset. List details already have that inset. Keep a separate column at least 12 points away. If a page may overflow, put the parts in a `scroll`. Store samples must fit without scrolling. Check at 480 × 440 with 18-point text. These choices are optional for your own design.

In `text`, start a fenced code block with a language such as `sh` or `json` to colour it. LX1 adds *Copy* to the block. Copying writes the code to the clipboard without sending an action to the extension.

**Point to lines in a block.** Add `codeMarks` to the page. In [Code warnings](https://lx1.sh/components/#code-marks), one warning points to both occurrences of the same key.

```json
{"block":1,"lines":[2,3],"tone":"warning","label":"Repeated key: port.","detail":"Both values kept."}
```

Each entry counts fenced blocks and source lines from 1, before wrapping. Give at least one line number and don’t repeat any. The paragraph immediately before the block must be exactly `label`, one space and `detail`: *Repeated key: port. Both values kept.* LX1 replaces only that paragraph. A mismatch leaves the original Markdown alone. VoiceOver reads the warning once, then the line numbers and code.

Click *Copy* or press <kbd>⌃⌘C</kbd> by default to copy the original block, including spellings like `1e+2`, without the warning or line numbers. If you show only 40 lines, offer a separate *Copy formatted* action and send the complete result with `do: copy`.

### A form

Send this form to collect a comment and a verdict. Type a comment, then press <kbd>↵</kbd> to move to *verdict*. Use <kbd>←</kbd> or <kbd>→</kbd> to change it from *approve*. Pressing <kbd>↵</kbd> on *verdict* submits the form.

![The form shows Looks good. in the comment field and approve selected as the verdict.](media/steps/extension-form.webp "The example form is filled in but has not been submitted.")

```json
{
  "show": "form",
  "title": "new",
  "send": "post",
  "fields": [
    { "id": "text", "label": "comment" },
    {
      "id": "kind",
      "label": "verdict",
      "options": ["comment", "approve"],
      "value": "approve"
    }
  ]
}
```

A field with a nonempty `options` list is a choice. A field without choices takes one line of text. `"kind": "switch"` makes it `yes` or `no`, and `"kind": "secret"` shows dots. Unlike a saved setting, a secret in an ordinary form goes to your program on submission but LX1 does not keep it in Keychain.

### A text to type

Send this test and start typing `river stone quiet` in LX1. The first letter starts the clock. The test ends when you reach the end of the text or run out of time.

![In a 30-second typing test, river is complete and stone quiet remains.](media/steps/extension-type.webp "The example typing exercise shows progress after the first word.")

```json
{
  "show": "type",
  "id": "test",
  "title": "30 seconds",
  "text": "river stone quiet",
  "seconds": 30,
  "actions": [
    { "id": "again", "title": "new words" },
    { "id": "modes", "title": "choose a length" }
  ]
}
```

LX1 draws the text and checks each letter itself, so no key waits for you. The clock starts at the first key. `seconds` is 10 to 600, or 0 for no clock. The screen is over when the time is up or the last letter is typed, and then you get one line:

| In `typed` | Meaning |
|---|---|
| `ms` | How long it took, at least 1 |
| `right`, `wrong` | The letters that stand at the end. A space is a letter too |
| `keys` | Every letter that was typed, also those that <kbd>⌫</kbd> took back |
| `done` | The whole text was typed |

- Speed in words a minute is `right / 5` divided by the minutes. LX1 shows the same number during the test.
- Answer `typed` with a screen, which takes the place of this one. If the user leaves before the end, you get no `typed`.
- Letters search nothing here. <kbd>Tab</kbd> does the first action, and <kbd>↵</kbd> does nothing until the screen is over. The other actions have their usual keys.
- Send words that a plain Latin keyboard can type, on one line. LX1 turns input methods such as Telex off here, and refuses a line break or a tab.
- When a new screen opens on top and the user comes back, the test starts over.

### Actions

A list, a page and a text to type take up to 200 actions, and <kbd>⌘K</kbd> lists them. The first one is <kbd>↵</kbd> (<kbd>Tab</kbd> on a text to type), the second <kbd>⌘↵</kbd>, and the ones after that <kbd>⌥⌘3</kbd> to <kbd>⌥⌘9</kbd>. The rest are in the menu. End the title of an action that asks again with `…`.

| In an action | What it does |
|---|---|
| `does` | LX1 does it without your program: `{"copy":"{title}"}`, `{"open":"{link}"}` or `{"reveal":"{path}"}`. A name in braces is from the row, or from its `values` |
| `sure` | A question that LX1 asks first. The *pick* then has `"sure":"yes"` |
| `icon`, `section`, `style` | How it stands in the menu. `style` can be `danger` |
| `always` | With `true` it is about the screen and not about a row |
| `key` | Request `cmd+shift+r` or `shift+cmd+r` for ⇧⌘R. Use `cmd` with `shift` or `opt` and a lowercase letter, or `cmd+backspace`. Write each modifier once, in any order. A page with `parts` also accepts `space` or a single lowercase letter. LX1 keeps reserved keys. `make check-extension` names the action and invalid key in a shot or a first screen it checks. |

**An action never runs twice by itself.** A second press waits for the answer to the first. When your program ends after it read a *pick* and did not answer, LX1 asks the user whether to run it again. When the user closes the launcher, an action goes on for up to 60 seconds.

**Deleting files.** LX1 has no public Trash action. Your extension must ask for confirmation with `sure` before deleting anything. Only after a matching `pick` with `"sure":"yes"` may your program move or delete the reviewed files, using its own macOS permissions. Small Storage stops at confirmation and never moves files.

![With lark selected in Homebrew, press ⌘K to list its actions.](media/steps/homebrew-list.webp)

### Something to do

![Ports lists a node process on port 5000. A copy request can put the address on the clipboard.](media/steps/extension-list.webp)

| Line | What LX1 does |
|---|---|
| `{"do":"copy","text":"…"}` | Copies the text |
| `{"do":"open","link":"…"}` | Opens a link, a file or an app's own link, and closes |
| `{"do":"say","text":"…"}` | Shows a short message at the bottom. `"tone":"bad"` says that it failed. With `"undo":"restore"`, <kbd>⌘Z</kbd> sends the action `restore` while the message stands there |
| `{"do":"close"}` | Closes the panel. `"say":"…"` shows a last message first |
| `{"do":"sample"}` | Lets the user pick one colour on the screen. It works only as the answer to an action, one colour for each press |

## Which screen goes where

![The confirmation form opens above the Ports list. Esc returns to the list.](media/steps/ports-confirm.webp)

- The first screen after a *pick* or a *send* opens on top. <kbd>esc</kbd> goes back to the one before it, at once.
- Any other screen takes the place of the one on top. Use this to show progress, or to update a list.
- A screen with the `id` of an earlier one takes the place of that one and closes what was above it. Use this to go back to the list after an item was deleted.

## Limits

LX1 ends a program that takes too long or sends too long a line. If a screen breaks a required limit, LX1 keeps the previous screen and says why.

**Optional presentation.** `titleRuns`, `mark`, `item.page.parts` and `codeMarks` are optional. If a field is invalid or exceeds its limit, LX1 falls back to the plain content. `make check-extension` reports the field in a shot or first screen it checks.

These fields accept colour roles only: `text`, `muted`, `accent`, `ground`, `good`, `warning`, `bad`, `series1` to `series9`, plus `day` and `night` for clock faces. Don’t send hex values or percentages here. Text needs at least 4.5:1 contrast even when selected. The colour rules for standalone canvases haven’t changed.

For charts, `series1` to `series9` follow the current theme, including custom themes. For a two-line chart, start with `series1` and `series2`. At full strength they contrast at least 3:1 with the window, including on Glass. If you add a background or reduce opacity, check contrast again. Colour alone is not enough: give each series its own shape and repeat it in the legend and on the line or points. The [chart markers](https://lx1.sh/components/#chart-markers) are a diamond, square, triangle, circle, plus, chevron, down triangle, hexagon and bar, in that order. LX1 keeps your shapes and explicit hex colours.

![A typing screen shows river completed and stone quiet still to type. The text limit applies to the whole exercise.](media/steps/extension-type.webp)

- **1 GiB of memory** for a running program and its children together. Once a second, LX1 adds their macOS memory footprints, not their resident sizes. This avoids counting shared read-only pages once per process. The limit still applies while an action finishes for up to 60 seconds after you leave. If a sample exceeds the limit, LX1 stops the program and its helpers. Try Again starts the program with your search intact. It doesn’t repeat the action. If you’ve left, LX1 uses your notification preference.
- **Five seconds** without an answer, and the footer says so. The user waits or stops it. If the work takes longer, first show a page that says so.
- **1,000 rows** in a list, including additions, and **1 MiB** per JSON line.
- **256 KiB** for the optional presentation fields per screen, including `add` updates.
- **1 KiB** and **8 shapes** per mark. LX1 draws at most **24** canvas marks in the visible list.
- **200 parts**, **8 levels** deep, **8 layout canvases** and **1,000 shapes** per screen, including the marks in view.
- **16 warnings** and **64 marked lines** across a page.
- **100 fields** in a form and in the settings, and **200 actions**.
- **5,000 letters** in a text to type.

When the program fails, LX1 shows the last line of its standard error. A line on standard output that does not start with `{` is skipped, so a stray `print` does no harm.

## What an extension may do

It runs as you, so it can read your files and go online, as any program you start. Install only what you trust.

![The Hello prompt offers Run it and Back. Choose Back if you do not trust the program.](media/steps/extension-hello-trust.webp)

- LX1 shows the command and asks before the first run, and again after any file in the folder changed. Keep what your program saves in `LX1_DATA`, or LX1 asks every time. For an extension from the store, the install is your yes. Its updates do not ask, unless they start another program or say that they use more.
- It gets none of the permissions you gave LX1, such as Accessibility. macOS asks for it by its own name.
- LX1 never sends it your clipboard, the text you selected, or a token that you did not give it in its settings. It gets the words you type only in a list that it searches itself.
- LX1 ends the program, and all it started, when you leave it or close the panel, except for an action that still runs.
