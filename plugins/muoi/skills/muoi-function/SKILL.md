---
name: muoi-function
description: Write, try or fix a function for Muỗi (Muoi), the keyboard launcher for macOS. A function is one script with a @raycast header that Muỗi runs by name, with up to three answers. Use when someone wants Muỗi to run a script or a command for them, has a Raycast Script Command to bring over, or mentions ~/.config/muoi/functions. Not for a list or page of its own, which is an extension.
license: MIT
---

# Write a Muỗi function

A function is one script in `~/.config/muoi/functions`. Muỗi asks for what it needs, runs it and shows what it printed.

It fits when the script needs at most three answers and prints text. When the user wants a list to choose from, or something to press on the result, write an extension: use the skill `muoi-extension`.

## 1. Read the contract of the installed version

```sh
for app in /Applications/Muoi.app "$HOME/Applications/Muoi.app"; do
  [ -d "$app" ] && defaults read "$app/Contents/Info" CFBundleShortVersionString
done
```

Nothing printed means that Muỗi is somewhere else or not installed. Ask which. Two different versions: ask which one they open. Then read the contract of that version:

```sh
curl -fsSL https://raw.githubusercontent.com/louishuyng/muoi/v<version>/docs/functions.md
```

- **The file is not there (404), but `README.md` at the same tag is:** this Muỗi has no functions. Look in `CHANGELOG.md` on `main` for the version that brought them. Under *Unreleased*, no version has them yet. Tell the user which, and stop: a function would not run.
- **`README.md` is not there either:** the user built Muỗi. Read `main` and say that it may describe a newer version.
- **No network:** if your sandbox has none, ask the user to allow this one `curl`. If you still cannot read the contract, stop and say so. Do not write from memory.

It has every key, field and limit. Read the file itself, not a summary. Use only the keys in its table, and do not invent one such as `@muoi`.

## 2. Agree on it

Say the title, what it asks for, what it prints, and what it acts on: which repository, folder or account. When the user's request says all of it already, go on. Otherwise propose it and wait for a yes. When it deletes, sends, stops or approves, always wait for a yes.

## 3. Write it

Make `~/.config/muoi/functions/<name>.sh`, or another ending for another language. Never write over a file that is there.

- Run `chmod +x` on the file you made. Its first line says what runs it. Shells, Ruby 2.6 and Perl come with macOS. `/usr/bin/python3` needs Apple's Command Line Tools.
- Each argument is one JSON object on one line.
- Every answer is text that may hold anything. In a shell, write `"$1"` with the quotes. Never put an answer into `eval`, `sh -c`, or the code of `osascript` or `python -c`: hand it over as an argument.
- An answer that names a file or folder stays in one folder: refuse an empty name, `.`, `..`, any `/`, and a link.
- Check each answer before you use it. On a wrong one, print one line that says what to type, and end with an exit code that is not 0.
- **Deletes, sends, stops or approves:** set `needsConfirmation` to `true`. Take one exact name or number, never "the newest" or "all", and print what was done to which thing. The script starts after the yes, so what it prints warns nobody.
- **Passwords and tokens:** never in the file. Use a tool that is signed in already, such as `gh`, or the Keychain with `security find-generic-password -a "$USER" -s my-tool -w`. The user puts it there: `security add-generic-password -a "$USER" -s my-tool -w` asks for it. Hand it to another program on standard input, because arguments can be read with `ps`, and never print it. An argument of type `password` can be read with `ps` by every account on this Mac while the script runs. Use it only when nothing else works, and tell the user this first.
- Do not download code and run it, and send no usage data.

**A script that the user has already:** read all of it first. Say what it changes and what is unsafe in it, such as an answer without quotes or a delete without `needsConfirmation`. Ask before you change it or run `chmod +x` on it, because both change their own file. Then make a link to it, and do not copy it. Make no link to an unsafe script before the user decided.

## 4. Try it without Muỗi

Muỗi gives the script few variables and nothing to read. Do the same, with an awkward answer. Do this only when you read in the script that it changes nothing, or that it stops at `DRY_RUN` before it does. Otherwise do not run it, and only check its syntax, with `bash -n` for a Bash script.

Start in the folder that Muỗi uses. That is the one in `currentDirectoryPath`, or else the folder of the script. For a link, that is where the real file is. Here it is the functions folder:

```sh
cd ~/.config/muoi/functions &&
env -i HOME="$HOME" USER="$USER" LOGNAME="$USER" TMPDIR="$TMPDIR" LANG=en_US.UTF-8 DRY_RUN=1 \
  PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 \
  PATH="/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$HOME/.local/share/mise/shims:/usr/bin:/bin:/usr/sbin:/sbin" \
  ~/.config/muoi/functions/my-tool.sh "it's a \"test\"; \$HOME *" < /dev/null
echo "exit code $?"
```

Do not try a real delete, message, stop or approval, not even once. Let a script that you write only say what it would do, without secrets, when `DRY_RUN` is set. It has one such stop, right before the one command that changes something. Read that line again before the first trial, because a stop in the wrong place does the real thing. Muỗi never sets it, so there the script does the real thing. Tell the user that this part was not tried.

Try an empty and a wrong answer too, and never a real password or token. Check that each argument is valid JSON.

## 5. Let the user run it

Ask the user to open Muỗi, type the title and press <kbd>↵</kbd>. Before the first run, and after each change, Muỗi says which file it is and asks whether to run it. That answer belongs to the user. Do not give it in any way: no keys pressed in Muỗi for them, and no `defaults` command or edit on Muỗi's saved settings, where the answer is kept under `functions`. Do not read those settings either.

Tell them what the function can change, so that they know what they say yes to. The extension store takes no functions.
