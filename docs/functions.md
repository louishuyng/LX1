# Write a function

A function is one script you run by name from Muỗi. Type its name, select its row and press <kbd>↵</kbd>. If it asks for input, fill in the answers before it runs. A function needs no JSON and no folder of its own. A program that shows lists or forms of its own is an [extension](extensions.md). To let Claude Code or Codex write it with you, add the [skills](skills.md).

![Search for say hello with the Say Hello function row selected.](media/steps/function-find.webp "Find Say Hello by typing its name.")

To bring over Raycast Script Commands, [choose your scripts folder](import.md#get-the-files-ready). Muỗi reads the same [header](#the-header). The first line must say what runs the file, and Muỗi skips `icon` and `refreshTime`.

## Start with one file

1. In Muỗi, type `new function` and press <kbd>↵</kbd>.
2. Enter `Say Hello` in *Name* and press <kbd>↵</kbd> to go to *Asks for*. Enter `name`, then press <kbd>↵</kbd> to go to *Shows*. Leave it set to *All of it*. You can enter up to three labels separated by commas in *Asks for*, or leave it empty.

   ![New function form with Say Hello as the name, name under asks for, and all of it under shows.](media/steps/function-make.webp "These settings give the script one text input and a full output page.")

3. Press <kbd>⌘↵</kbd>. Muỗi creates `say-hello.sh` and shows the script.

   ![The example Say Hello script declares a text argument called name and shows Run and Edit actions.](media/steps/function-made.webp "Use the script page to run or edit the example.")

4. On the script page, press <kbd>⌘↵</kbd> to open the input. Enter `Fern` and press <kbd>↵</kbd>. The result reads `name: Fern`. To edit the script instead, press <kbd>↵</kbd> on the script page.

You can also put a script in `~/.config/muoi/functions` or link to one that lives elsewhere. For example, if an executable copy of Tea Timer is already at `~/scripts/tea-timer.sh`, link it with:

```sh
mkdir -p "$HOME/.config/muoi/functions"
ln -s "$HOME/scripts/tea-timer.sh" "$HOME/.config/muoi/functions/"
```

[Tea Timer](../functions/tea-timer.sh) is a complete example. It asks for a time and a tea, and counts down.

## Bring a Raycast Script Command

Type `import from Raycast`, choose *Scripts* and select the folder that contains the script. No export is needed. Choose each subfolder separately.

![After importing, type the title. Here Say Hello appears in the search results.](media/steps/function-find.webp)

Check the [header](#the-header) and the first line, such as `#!/bin/sh`. The script needs a title and permission to run. Muỗi ignores `icon` and `refreshTime`. It runs the command only when you ask.

Press Space to exclude a script, then Return to [import the selected scripts](import.md#bring-them-over). Muỗi links to each original file. Moving it breaks the link. Review the command before allowing its first run.

## The header

Comments at the top of the file say what the function is. They start with `#` or `//`. The first line says what runs the file, such as `#!/bin/bash` or `#!/usr/bin/env python3`.

![The script page shows the name and text argument read from the Say Hello header.](media/steps/function-made.webp)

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

Tea Timer combines a text field and a choice. Open the function, enter `45s` for the time, then press <kbd>↵</kbd> to reach *tea*. Use <kbd>←</kbd> or <kbd>→</kbd> to select *Green*. Press <kbd>↵</kbd> to run the script with `45s` and `green tea` as separate arguments.

![Tea Timer has 45s entered and Green selected before running.](media/steps/function-answer.webp "The form shows the tea choice before the timer starts.")

Each argument is one JSON object on one line.

| Field | Meaning |
|---|---|
| `type` | `text`, `password` or `dropdown` |
| `placeholder` | What the form calls it |
| `optional` | `true` lets the user leave a text or password field empty. The script then gets an empty argument |
| `percentEncoded` | `true` encodes the answer for use in a link |
| `data` | The choices of a `dropdown`: `[{ "title": "Green", "value": "green tea" }]`. The user sees `title`, the script gets `value` |

The script gets the answers as `$1`, `$2` and `$3`. No shell reads them on the way, so a quote, a space or a `;` in an answer is plain text. Keep it so in your script: write `"$1"`, with the quotes.

> [!WARNING]
> **A password is not safe from other accounts on the Mac.** Muỗi shows it as dots, never saves it and drops it when the run starts. But the script gets it as an argument, as in Raycast, and while the script runs every account on this Mac can read it with `ps`. On a Mac that you share, let the script read the password from the Keychain with `security find-generic-password -w`.

## Results

Create [Say Hello](#start-with-one-file) with *Shows* set to *All of it*, then run it with `Fern`. The `fullOutput` page shows `name: Fern`.

![The Say Hello output page reads name: Fern.](media/steps/function-output.webp "The example output reads ‘name: Fern’.")

| `mode` | When it goes well | When it fails |
|---|---|---|
| `fullOutput` | A page with all it printed, as it comes | The same page |
| `compact`, `inline` | Its last line, at the bottom of Muỗi | A page with all it printed |
| `silent` | Muỗi closes at once. A [strip](#leave-it-in-the-background) shows the last line | The strip says that it failed |

The table assumes you stay in Muỗi. If you leave before a run finishes, it [goes on in the background](#leave-it-in-the-background). A failed `compact` or `inline` run opens the output page from the main list or the functions list when the action menu is closed. Muỗi does not run an `inline` function on a timer.

A nonzero exit code marks a run as failed. The page shows plain text. Muỗi removes colour codes and trims long output from the start. What a script writes to standard output and to standard error at the same moment can change places.

> [!TIP]
> A run has no time limit. Its row says *Running*, then *Done* or *Failed* until you look, and so does the footer. The [icon](#watch-a-run) shows it too. On the running function’s output page, press <kbd>⌘.</kbd> to stop it and all it started. Quitting Muỗi does the same. One function runs once at a time, and eight can run together. Muỗi does not update itself while one runs, or for 12 hours while a result waits for you.

## Leave it in the background

Press <kbd>esc</kbd> or close Muỗi, and the run goes on. From one second on, a row above the footer of the main list says so. Press <kbd>⌘B</kbd> or click the row to open the run with all it printed.

![The row above the footer says that Backup Photos is running, with its last line and ⌘B.](media/steps/release-1-5-0-background.webp "Press ⌘B to open it again.")

The same row tells about a scan or a clean-up in [Storage](storage.md#leave-it-running) and about [Keep awake](system-commands.md#keep-awake). When there is more than one, the row counts them and <kbd>⌘B</kbd> opens the list *Background*. Press <kbd>↵</kbd> to open one, or <kbd>⌘.</kbd> to stop it. A result stays there until you look at it. The row goes away as soon as you type.

![The Background list over the main list. Deploy Site failed, Sync Notes is done and Backup Photos is running.](media/steps/release-1-5-0-background-list.webp "What failed comes first.")

If a run ends while Muỗi is closed, a strip tells you for six seconds, at the place of the search bar. Click it to open the result. If you don’t, a notification of macOS takes over when the run failed or took ten seconds or more. Click that at any time before you quit Muỗi. It goes away once you have seen the result. A `silent` function that went well leaves nothing to open, so its notification opens Muỗi.

macOS asks whether Muỗi may notify you the first time a run goes on with Muỗi closed. If you say no, the strip still works and Muỗi does not ask again. To change your answer, open *General* → *macOS* → *Notifications* in settings.

A notification shows the name, the last line and how long it took. For a function that asks for a password it leaves the last line out. See [Privacy](privacy.md#notifications).

## Watch a run

The function’s icon goes down like a key when it starts, and three lights run on it. It comes back up with a green tick when it is done, or a red cross when it failed.

![Three functions. Backup Photos is running with three lights, Deploy Site has a tick and Sync Notes a cross.](media/steps/release-1-4-1-functions.webp "The word at the end of the row says the same as the icon.")

The mascot at the search wears a small sign with the same news on every other page and while you type, so you can go on with something else. If you [hid the mascot](look-and-sound.md#choose-where-the-mascot-sits), the sign shows alone before the words. The tick, the cross and the word stay until you look. With **Reduce Motion** on in macOS, the icons hold still.

## Keys

![Tea Timer with 45s entered and Green selected. Press ⌘↵ to run from either field.](media/steps/function-answer.webp)

| Key | What it does |
|---|---|
| <kbd>↵</kbd> | Goes to the next answer, or runs it from the last one |
| <kbd>⌘↵</kbd> | Runs it from any answer |
| <kbd>←</kbd> <kbd>→</kbd> | Choose from a dropdown |
| <kbd>⌘.</kbd> | Stop |
| <kbd>⌘B</kbd> | In the main list, opens what is [in the background](#leave-it-in-the-background) |
| <kbd>⇧⌘C</kbd> | Copies the result |
| <kbd>⌘E</kbd> | Opens the file in your text editor |
| <kbd>⌘,</kbd> | Goes to its row in settings, where you record a shortcut that starts it from any app |
| <kbd>⇧⌘H</kbd> | Hides it from search. `/functions` still lists it |
| <kbd>⌘⌫</kbd> | Moves the file to Trash, or removes the link and leaves its file alone |

## What it may do

> [!NOTE]
> A function runs as you. It can read your files and go online, as any program.

- Before the first run of a script that Muỗi did not write, it says which file it is and asks. It asks again when the file changed, or when a link leads to a different file. It does not notice a change in a program that the script calls.
- It gets none of Muỗi's permissions or tokens.
- It gets only these variables: `HOME`, `PATH`, `LANG`, `USER`, `LOGNAME`, `TMPDIR`, `PYTHONUNBUFFERED` and `PYTHONDONTWRITEBYTECODE`. `PATH` holds Homebrew, `/usr/local/bin`, `~/.local/bin` and mise. For the rest of your own setup, start the script with `#!/bin/zsh -l`.
- It gets nothing to read on standard input, so a script that waits for typing goes on with an empty line or ends.
- Each new run starts with empty text fields and the first choice in each dropdown. Muỗi keeps the result in memory until you quit. It saves neither answers nor results to disk.

## When it does not work

![A successful run of Say Hello prints name: Fern. Compare the output with the argument you entered.](media/steps/function-output.webp)

| Muỗi says | Do this |
|---|---|
| Nothing, and the function is not in the list | Add `# @raycast.title`, and check that the file is not in a folder inside the functions folder |
| *Its first line must say what runs it* | Start the file with a line such as `#!/bin/sh` |
| *Muỗi cannot read its argument1* | Put the whole JSON on one line. A `dropdown` needs `data` |
| *It may not run yet: chmod +x …* | Run that command. Muỗi changes no file outside its own folder |
| *It could not start* | Check that the program on the first line is there |
| `command not found` on the page | Use the whole path, or `#!/bin/zsh -l` |
