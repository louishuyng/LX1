# 3. A function is one script with a header that Raycast reads too

- **Status:** accepted on 2026-12-26 by Louis Huy Nguyen: the screens, the form, the header and how a password reaches the script. [Write a function](../functions.md) is the guide.
- **Scope:** scripts of the user's own, one file each. Extensions stay as [ADR 1](0001-extensions-describe-screens.md) describes them. Sharing functions, a store for them and running them on a timer are out of scope.

## Context

An extension needs a folder, a `muoi.json` and a program that speaks JSON. That is too much for a script of ten lines that asks for a word or two. People who come from Raycast already have such scripts, called Script Commands, with a header of comments.

We read all 885 scripts with a title and a mode in [raycast/script-commands](https://github.com/raycast/script-commands) at `9f60fbb`:

| What they use | Scripts |
|---|---|
| Mode `silent`, `compact`, `fullOutput`, `inline` | 611, 99, 91, 84 |
| No argument, one, two, three | 552, 240, 64, 29 |
| A list to choose from, a password | 4 arguments, none |
| `needsConfirmation` | 59 |
| A shebang | all but 1 |

## Decision

A **function** is one script with a header, in `~/.config/muoi/functions`. Its title is found in the main list. <kbd>↵</kbd> asks for what it needs, runs it and shows what it printed. *Function* is the only word on screen and in the docs for it.

### Header

Muỗi reads Raycast's own keys, `@raycast.*`, in lines that start with `#` or `//`, and adds none of its own. An old script works without a change, and a new one still works in Raycast. Quick links already do the same with `{argument}`.

| Key | In Muỗi |
|---|---|
| `title` | Needed. A file without it is not a function and is left out |
| `mode` | `fullOutput` when missing. See [Results](#results) |
| `argument1` to `argument3` | `type` (`text`, `password`, `dropdown`), `placeholder`, `optional`, `percentEncoded`, `data` |
| `description` | The line under the title |
| `needsConfirmation` | Asks before every run |
| `currentDirectoryPath` | Where it runs. The folder of the file when missing |
| `schemaVersion` | 1, or missing. With any later number Muỗi says that it needs a newer Muỗi |
| All the rest | Skipped, `icon` and `refreshTime` too. Every function has Muỗi's own function icon |

### What it asks for

- At most three answers, the limit that quick links have too.
- They are typed in a form, the one that extensions use. The search bar holds one answer at a time, and all of them stand below. A password shows as dots, and <kbd>←</kbd> <kbd>→</kbd> choose from a list.
- An answer is needed unless it says `optional`. A line break in pasted text becomes a space.

### Results

| `mode` | Good | Failed |
|---|---|---|
| `fullOutput` | A page with all it printed, as it comes | The same page, with the exit code |
| `compact`, and `inline` for now | Its last line, in the footer | The page |
| `silent` | Muỗi closes at once. A strip shows the last line for 2.4 seconds and takes no keys | The strip says that it failed, with the last line, for 4 seconds |

- Any exit code but 0 is a failure.
- Nothing has a time limit. <kbd>⌘.</kbd> ends the script and all it started. What a script leaves in the background when it ends by itself goes on.
- <kbd>esc</kbd>, or a click elsewhere, does not end a run, because a script stopped in the middle can leave half of its work undone. The row says *running*, then *done* or *failed* until you look. Quitting Muỗi ends every run.
- An update restarts Muỗi, so it waits while a function runs, while the strip shows, and up to 12 hours for a result that nobody has looked at.
- One function runs once at a time. Eight functions may run together.
- Output is plain text, not Markdown. Muỗi removes colour codes and keeps the last 1 MB, in memory only. Standard output and standard error come through two pipes, so lines written at the same moment can change places.

### Safety

- Muỗi starts the file itself, so its shebang chooses the language. Each answer is one entry of the argument list. No shell reads it.
- Muỗi shows the file and asks before the first run, and again when the SHA-256 of the file changed. It takes the hash right before each start. The question also covers the executable bit, which Muỗi sets after the yes.
- A question that comes by itself, because the file changed under the page the user was on, takes no <kbd>↵</kbd> or click for half a second. That key press was meant for the page before.
- A key that is held counts once. Its repeats never start a function, run it again or answer a question, on every page of a function and on its row. In all of Muỗi a held key never confirms, deletes or force quits.
- For a link, the hash covers the text of the file it leads to and the path of that file, so a link that leads elsewhere asks again too. Muỗi does not set the executable bit of a file outside its folder. It says which command does.
- The hash covers one file, not the programs that it calls. The question says so.
- It starts as an extension does: without Muỗi's permissions, with `HOME`, `PATH`, `LANG`, `USER`, `LOGNAME`, `TMPDIR` and two switches that make Python print at once and leave no cache files, and with empty standard input. `PATH` holds Homebrew, `/usr/local/bin`, `~/.local/bin` and mise. `#!/bin/zsh -l` loads the user's own.
- Muỗi saves no answer. A password is dropped when the run starts, also from the form that *run again* opens. An error message never holds an answer.
- **A password is an argument,** as in Raycast, decided on 2026-12-26. `ps` is setuid root on macOS, so any account on the Mac can read it while the script runs. Handing it over in another way would break scripts made for Raycast. Muỗi shows dots and says so in the question before the first run and in the guide. None of the 885 scripts asks for a password.

### Around it

- *New function* asks for a name, what it needs and how it shows the result. Muỗi writes a `#!/bin/sh` file, sets the executable bit and opens it in the text editor with `open -t`, because plain `open` runs a `.sh` file in Terminal. It never replaces a file.
- A link to a file elsewhere counts as a function, so `ln -s` brings a script in and keeps it where it is. Folders inside are not read.
- `functions` is a feature: a switch and a page in settings, and `/functions`. The page records a shortcut for each function. *Hide from search* in <kbd>⌘K</kbd> turns one off in the main list.

## How it fits the code

Functions are a folder of their own, `src/functions/`, about 1,750 lines with tests. An extension's program sends screens. For a function, Muỗi makes the form from the header and the page from the output.

| Part | Where |
|---|---|
| Question, hash, dropping permissions, own process group, environment | Shared with extensions |
| Reading the header and the folder | `fn_files.blood`, with tests against real headers |
| The thread that owns the runs and reads what they print | `fn_run.blood`. The one for extensions ends its program when the user leaves, which is wrong here |
| The text of a run, cut into rows as it comes | `fn_text.blood` |
| Steps, keys, settings and shortcuts | `functions.blood` |
| How it looks | `fn_page.blood` |

The code that starts a program without Muỗi's permissions stays in `extensions/`, where only its owner changes it. Functions call it through one function at that folder's door, `start_alone`. A second copy would be a second place to get it wrong.

A function could also have been a second kind of `Extension`. That is shorter, but every rule about extensions would then need an exception for functions.

## Alternatives

- **Keys of our own, `@muoi.*`:** the name is ours, but every old script needs an edit and no new one runs in Raycast.
- **Both:** two ways to write one thing, for as long as Muỗi exists. If we ever need a key that Raycast lacks, we add only that one.
- **Answers in the search bar,** as quick links take them: one key less for one answer. A password would be readable, a list cannot be shown, and two answers with spaces need quotes.
- **A `muoi.json` for one script:** no new reader, but it is what makes extensions too heavy here.

## Consequences

- A script that needs `refreshTime`, colours or its own icon runs, but without that part.
- A script that controls other apps with `osascript` (180 of the 885) has to get macOS's permission for itself. We have not tested how that question looks.
- While you write a function, each edit costs one more <kbd>↵</kbd> for the question.
- If the password type has to go, remove `FnKind.Password`. The compiler then names every place that knows of it.
- We follow a format that Raycast owns. Its version is still 1, and we refuse a later one.

## Evidence

On macOS 26, a small test started a script through a link, with a header like `#!/usr/bin/env -S ${HOME}/bin/tool script` and only `HOME` and `PATH` set. The tool got the path of the link and then `a; rm -rf $HOME "b" *` as one argument, untouched. The same file did not start without its executable bit, and a file without a shebang did not start at all.

## When to look at this again

Three people miss `inline` with a timer, or a function needs a fourth answer.
