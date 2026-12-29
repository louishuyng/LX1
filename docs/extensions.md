# Write an extension

An extension is a small program in any language. It tells Muỗi what to show as JSON, one object a line, and Muỗi draws it in the user's theme, font and size. It has four kinds of screens: a list, a page, a form and a text to type.

Three complete ones are in [extensions](../extensions), all in Ruby: *Ports*, *Homebrew*, and *Blood Rush*, a typing test that keeps results. To try one, copy its folder to `~/.config/muoi/extensions`. In Muỗi, type `/extensions`, select the extension and press <kbd>↵</kbd>. To give yours to other people, read [Publish an extension](publish-an-extension.md). To let Claude Code or Codex write it with you, add the [skills](skills.md).

![The Extensions list has Blood Rush selected above Homebrew and Ports, followed by a separate store row.](media/steps/extension-find.webp "The example Extensions list shows Blood Rush, Homebrew, and Ports.")

See [the Hello example](#start-with-one-file) for the fields in `muoi.json` and [the store’s file list](publish-an-extension.md#files) for the extra fields it requires. To test local changes, [run the extension from your checkout](publish-an-extension.md#from-zero-to-accepted). If it fails, check [limits and error output](#limits).

## Start with one file

![The finished Hello extension displays From Python.](media/steps/extension-hello-page.webp)

1. In Muỗi, press <kbd>⌘,</kbd> for settings. Select *extensions*, press <kbd>→</kbd> for its options, then press <kbd>↵</kbd> on *folder*. Muỗi creates `~/.config/muoi/extensions` if needed and opens it.
2. Make a folder named `hello` in it, with this `muoi.json`:

   ```json
   {
     "muoi": 1,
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

4. Open Muỗi, type `hello`, select *Hello* and press <kbd>↵</kbd>. Check that the prompt shows `/usr/bin/python3 hello.py` in `~/.config/muoi/extensions/hello`.

   ![The Run Hello prompt shows /usr/bin/python3 hello.py, with Run it and Back actions.](media/steps/extension-hello-trust.webp "This example uses the folder ~/hello. Extensions run as you and can read your files or go online. They get none of Muỗi’s permissions or tokens.")

5. Press <kbd>↵</kbd> to allow the command you just wrote, or <kbd>Esc</kbd> to go back. When you allow it, the page shows the heading *Hello* and the line *From Python.*

`/usr/bin/python3` needs Apple's Command Line Tools. `/usr/bin/ruby` comes with macOS.

| In `muoi.json` | Meaning |
|---|---|
| `muoi` | The version of this format, `1` |
| `id` | The name of the folder |
| `title`, `about` | The name to search for, and one line about it |
| `run` | The program and its arguments. No shell reads them, so `*`, `$` and `\|` are plain text |

The store asks for [more fields](publish-an-extension.md#files). An extension of your own needs none of them.

The program starts in its own folder. It can find tools from Homebrew, `/usr/local/bin`, `~/.local/bin` and mise.

What it saves belongs in the folder that `MUOI_DATA` names in its environment: `~/.config/muoi/extension-data/<id>`. Muỗi makes it before the program starts, and only your account can open it. It is not part of the extension's own files, so saving there does not make Muỗi ask again.

## Try it

From the repository root, run `make try id=my-tool` for an extension you wrote in `extensions/my-tool`. This creates a link under `~/.config/muoi/extensions`. It will not replace an existing folder or link.

![Example review: Hello asks to run /usr/bin/python3 hello.py. Check the path before you approve.](media/steps/extension-hello-trust.webp)

Open Muỗi, type the extension title and check the command and folder before allowing it. Edit the program, close the extension and open it again. Muỗi checks the extension files and asks again if they changed. Keep saved data in `MUOI_DATA`, outside the linked folder.

Before submitting, run `make check-extension id=my-tool`. This checks the package, not the interaction you just tried.

## Debug it

![A page response in Muỗi. This Python example displays Hello and From Python.](media/steps/extension-hello-page.webp)

From the repository root, replay a selection in the sample program:

```sh
printf '%s\n' '{"on":"pick","screen":"words","id":"hello","action":"read"}' | /usr/bin/ruby extensions/_template/main.rb
```

Expect a page titled *hello* containing “What you say when you meet someone.” To see the list instead, send `{"on":"open"}`.

Write one JSON object per line to standard output and flush it. Send diagnostics to standard error. If the program exits without an answer, check the last line of standard error shown by Muỗi. See [Limits](#limits).

## muoi.json

For a local extension, set `muoi` to 1, match `id` to the folder name, give it a nonblank `title` and supply a nonempty `run` array. The first entry names the program. Each remaining entry is one argument. No shell expands them. The local reader accepts a manifest up to 65,536 bytes. `about` is optional locally.

![The titles in the Extensions list come from each manifest. Blood Rush appears above Homebrew and Ports.](media/steps/extension-find.webp)

See [Hello](#start-with-one-file) for a working manifest. For the store, include `about`, `version`, `author`, `license`, `category`, `words`, `uses` and `from` as shown in [Files](publish-an-extension.md#files). Check the [store rules](publish-an-extension.md#rules) for field limits and allowed commands.

## What Muỗi sends

One object a line, on standard input.

![Submitting this review form sends the comment and verdict to the extension.](media/steps/extension-form.webp)

| Line | When |
|---|---|
| `{"on":"open"}` | The user opened the extension |
| `{"on":"pick","screen":"…","id":"…","action":"…"}` | The user chose an action. `id` is the selected item of a list, and empty on a page |
| `{"on":"send","screen":"…","values":{"…":"…"}}` | The user sent a form |
| `{"on":"typed","screen":"…","ms":30000,"right":212,"wrong":9,"keys":230,"done":false}` | The user finished [a text to type](#a-text-to-type) |
| `{"on":"back","screen":"…"}` | The user went back to `screen`. Needs no answer |

A program may stay and wait for the next line, or end after a screen. The screen stays, and Muỗi starts the program again for the next *pick*, *send* or *typed*.

## What you send

One object a line, on standard output. Print each line at once: in Python, use `print(…, flush=True)`.

### A list

Send this list, then type `5000` in Muỗi to find the `5000 node` row.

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

`note` is muted text after the title, and `tag` is one word at the right edge. Muỗi searches the items itself, so typing never waits for you.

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

A field with a nonempty `options` list is a choice. A field without choices takes one line of text.

### A text to type

Send this test and start typing `river stone quiet` in Muỗi. The first letter starts the clock. The test ends when you reach the end of the text or run out of time.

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

Muỗi draws the text and checks each letter itself, so no key waits for you. The clock starts at the first key. `seconds` is 10 to 600, or 0 for no clock. The screen is over when the time is up or the last letter is typed, and then you get one line:

| In `typed` | Meaning |
|---|---|
| `ms` | How long it took, at least 1 |
| `right`, `wrong` | The letters that stand at the end. A space is a letter too |
| `keys` | Every letter that was typed, also those that <kbd>⌫</kbd> took back |
| `done` | The whole text was typed |

- Speed in words a minute is `right / 5` divided by the minutes. Muỗi shows the same number during the test.
- Answer `typed` with a screen, which takes the place of this one. If the user leaves before the end, you get no `typed`.
- Letters search nothing here. <kbd>Tab</kbd> does the first action, and <kbd>↵</kbd> does nothing until the screen is over. The other actions have their usual keys.
- Send words that a plain Latin keyboard can type, on one line. Muỗi turns input methods such as Telex off here, and refuses a line break or a tab.
- When a new screen opens on top and the user comes back, the test starts over.
- An older Muỗi refuses this screen, so write the first version that has it in `from`.

### Actions

A list, a page and a text to type take up to nine actions, and <kbd>⌘K</kbd> lists them. The first one is <kbd>↵</kbd> (<kbd>Tab</kbd> on a text to type), the second <kbd>⌘↵</kbd>, and the ones after that <kbd>⌥⌘3</kbd> to <kbd>⌥⌘9</kbd>. End the title of an action that asks again with `…`.

![With jq selected in Homebrew, press ⌘K to list its actions.](media/steps/homebrew-list.webp)

### Something to do

![Ports lists a node process on port 5000. A copy request can put the address on the clipboard.](media/steps/extension-list.webp)

| Line | What Muỗi does |
|---|---|
| `{"do":"copy","text":"…"}` | Copies the text |
| `{"do":"open","link":"…"}` | Opens a link, a file or an app's own link, and closes |
| `{"do":"say","text":"…"}` | Shows a short message at the bottom |
| `{"do":"close"}` | Closes the panel |

## Which screen goes where

![The confirmation form opens above the Ports list. Esc returns to the list.](media/steps/ports-confirm.webp)

- The first screen after a *pick* or a *send* opens on top. <kbd>esc</kbd> goes back to the one before it, at once.
- Any other screen takes the place of the one on top. Use this to show progress, or to update a list.
- A screen with the `id` of an earlier one takes the place of that one and closes what was above it. Use this to go back to the list after an item was deleted.

## Limits

Muỗi ends a program that takes too long or sends too long a line. It refuses a screen that breaks another limit and keeps the one before it. Both times it says why.

![A typing screen shows river completed and stone quiet still to type. The text limit applies to the whole exercise.](media/steps/extension-type.webp)

- **Five seconds** for an answer. If the work takes longer, first show a page that says so.
- **1,000 items** in a list, and **1 MB** in a line.
- **Twelve fields** in a form.
- **5,000 letters** in a text to type.

When the program fails, Muỗi shows the last line of its standard error. A line on standard output that does not start with `{` is skipped, so a stray `print` does no harm.

## What an extension may do

It runs as you, so it can read your files and go online, as any program you start. Install only what you trust.

![The Hello prompt offers Run it and Back. Choose Back if you do not trust the program.](media/steps/extension-hello-trust.webp)

- Muỗi shows the command and asks before the first run, and again after any file in the folder changed. Keep what your program saves in `MUOI_DATA`, or Muỗi asks every time. For an extension from the store, the install is your yes. Its updates do not ask, unless they start another program or say that they use more.
- It gets none of the permissions you gave Muỗi, such as Accessibility. macOS asks for it by its own name.
- Muỗi never sends it your clipboard, the text you selected, or a token.
- Muỗi ends the program, and all it started, when you leave it or close the panel.
