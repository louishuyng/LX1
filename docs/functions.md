# Write a function

A function is one script of your own that you run from Muỗi. You type its name, fill in what it asks for, press <kbd>↵</kbd> and read the result. It needs no JSON and no folder of its own. A program that shows lists or forms of its own is an [extension](extensions.md). To let Claude Code or Codex write it with you, add the [skills](skills.md).

Muỗi also runs a script made for Raycast's Script Commands, because it reads the same header. The first line must say what runs the file, and Muỗi skips `icon` and `refreshTime`.

## Start with one file

1. In Muỗi, type `new function` and press <kbd>↵</kbd>.
2. Give it a name, such as `Say Hello`. Under *asks for*, type up to three words with commas between them, or leave it empty.
3. Press <kbd>⌘↵</kbd>. Muỗi writes a script that works and shows it.
4. Press <kbd>↵</kbd> to change it in your text editor, or <kbd>⌘↵</kbd> to run it.

You can also put a file of your own in `~/.config/muoi/functions`, or a link to one that lives elsewhere:

```sh
mkdir -p ~/.config/muoi/functions
ln -s ~/scripts/tea-timer.sh ~/.config/muoi/functions/
```

[Tea Timer](../functions/tea-timer.sh) is a complete example. It asks for a time and a tea, and counts down.

## The header

Comments at the top of the file say what the function is. They start with `#` or `//`. The first line says what runs the file, such as `#!/bin/bash` or `#!/usr/bin/env python3`.

```sh
#!/bin/bash

# @raycast.schemaVersion 1
# @raycast.title Tea Timer
# @raycast.mode fullOutput
# @raycast.description Counts down while your tea steeps.
# @raycast.argument1 { "type": "text", "placeholder": "time (3m or 45s)" }

echo "You typed $1."
```

| Key | Meaning |
|---|---|
| `title` | The name to search for. A file without it is not a function, and Muỗi leaves it out |
| `mode` | Where the result goes. See [Results](#results). `fullOutput` when missing |
| `description` | One line about it |
| `argument1`, `argument2`, `argument3` | What it asks for. See [Answers](#answers) |
| `needsConfirmation` | `true` asks before every run |
| `currentDirectoryPath` | The folder it runs in. The folder of the script when missing. For a link, that is where the real file is |
| `schemaVersion` | `1`. With any later number, Muỗi says that the function needs a newer Muỗi |

Muỗi skips every key that is not in this table, `icon` and `refreshTime` among them. It reads the first 200 lines of a file of up to 1 MB, and up to 200 functions. It does not look into folders inside the functions folder.

## Answers

Each argument is one JSON object on one line.

| Field | Meaning |
|---|---|
| `type` | `text`, `password` or `dropdown` |
| `placeholder` | What the form calls it |
| `optional` | `true` lets the user leave it empty. The script then gets an empty argument |
| `percentEncoded` | `true` encodes the answer for use in a link |
| `data` | The choices of a `dropdown`: `[{ "title": "Green", "value": "green tea" }]`. The user sees `title`, the script gets `value` |

The script gets the answers as `$1`, `$2` and `$3`. No shell reads them on the way, so a quote, a space or a `;` in an answer is plain text. Keep it so in your script: write `"$1"`, with the quotes.

**A password is not safe from other accounts on the Mac.** Muỗi shows it as dots, never saves it and drops it when the run starts. But the script gets it as an argument, as in Raycast, and while the script runs every account on this Mac can read it with `ps`. On a Mac that you share, let the script read the password from the Keychain with `security find-generic-password -w`.

## Results

| `mode` | When it goes well | When it fails |
|---|---|---|
| `fullOutput` | A page with all it printed, as it comes | The same page |
| `compact`, `inline` | Its last line, at the bottom of Muỗi | A page with all it printed |
| `silent` | Muỗi closes at once. A strip shows the last line for about two seconds | The strip says that it failed, for four seconds |

Muỗi does not run an `inline` function on a timer.

A function fails when its exit code is not 0. The page shows plain text: Muỗi removes colour codes and keeps the last 1 MB. What a script writes to standard output and to standard error at the same moment can change places.

A run has no time limit, and goes on when you press <kbd>esc</kbd> or close Muỗi. Its row says *running*, then *done* or *failed* until you look. <kbd>⌘.</kbd> stops it and all it started. Quitting Muỗi does the same. One function runs once at a time, and eight can run together. Muỗi does not update itself while one runs, or for 12 hours while a result waits for you.

## Keys

| Key | What it does |
|---|---|
| <kbd>↵</kbd> | Goes to the next answer, or runs it from the last one |
| <kbd>⌘↵</kbd> | Runs it from any answer |
| <kbd>←</kbd> <kbd>→</kbd> | Choose from a dropdown |
| <kbd>⌘.</kbd> | Stop |
| <kbd>⇧⌘C</kbd> | Copies the result |
| <kbd>⌘E</kbd> | Opens the file in your text editor |
| <kbd>⌘,</kbd> | Goes to its row in settings, where you record a shortcut that starts it from any app |
| <kbd>⇧⌘H</kbd> | Hides it from search. `/functions` still lists it |
| <kbd>⌘⌫</kbd> | Moves the file to Trash, or removes the link and leaves its file alone |

## What it may do

A function runs as you. It can read your files and go online, as any program.

- Before the first run of a script that Muỗi did not write, it says which file it is and asks. It asks again when the file changed, or when a link leads to a different file. It does not notice a change in a program that the script calls.
- It gets none of Muỗi's permissions or tokens.
- It gets only these variables: `HOME`, `PATH`, `LANG`, `USER`, `LOGNAME`, `TMPDIR`, `PYTHONUNBUFFERED` and `PYTHONDONTWRITEBYTECODE`. `PATH` holds Homebrew, `/usr/local/bin`, `~/.local/bin` and mise. For the rest of your own setup, start the script with `#!/bin/zsh -l`.
- It gets nothing to read on standard input, so a script that waits for typing goes on with an empty line or ends.
- Muỗi keeps your answers and the result in memory until you quit it. It saves neither.

## When it does not work

| Muỗi says | Do this |
|---|---|
| Nothing, and the function is not in the list | Add `# @raycast.title`, and check that the file is not in a folder inside the functions folder |
| *its first line must say what runs it* | Start the file with a line such as `#!/bin/sh` |
| *Muỗi cannot read its argument1* | Put the whole JSON on one line. A `dropdown` needs `data` |
| *it may not run yet: chmod +x …* | Run that command. Muỗi changes no file outside its own folder |
| *it could not start* | Check that the program on the first line is there |
| `command not found` on the page | Use the whole path, or `#!/bin/zsh -l` |
