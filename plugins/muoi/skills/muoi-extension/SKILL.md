---
name: muoi-extension
description: Write, try, fix or publish an extension for Muỗi (Muoi), the keyboard launcher for macOS. Use when someone wants Muỗi to show their own list, page, form or typing test, mentions muoi.json or ~/.config/muoi/extensions, or wants to send an extension to Muỗi's store as a pull request. Needs the app, not its source code.
license: MIT
---

# Write a Muỗi extension

An extension is a folder with a `muoi.json` and a small program in any language. The program prints JSON, one object a line, and Muỗi draws it.

For a script that asks for three answers at most and prints text, a function is less work: use the skill `muoi-function`.

## 1. Read the contract of the installed version

```sh
for app in /Applications/Muoi.app "$HOME/Applications/Muoi.app"; do
  [ -d "$app" ] && defaults read "$app/Contents/Info" CFBundleShortVersionString
done
```

Nothing printed means that Muỗi is somewhere else or not installed. Ask which. Two different versions: ask which one they open. Then read the contract of that version, here `1.0.0`:

```sh
curl -fsSL https://raw.githubusercontent.com/louishuyng/muoi/v1.0.0/docs/extensions.md
```

It has every field, line and limit. Read the file itself, not a summary, and do not invent a field. If the tag is not there, read `main` and say that it may describe a newer version. If your sandbox has no network, ask the user to allow this one `curl`. If you still cannot read the contract, stop and say so. Do not write the extension from memory.

When the idea needs something that only `main` has, say so, and let the user choose between an update and a simpler extension.

## 2. Agree on one sentence

Say what the user finds, and what <kbd>↵</kbd> does to it. If that takes two sentences, make it smaller. When the user's request says both already, go on. Otherwise propose it and wait for a yes. Look at `extensions/README.md` on `main` too: the store may have it already.

## 3. Write it

Make the folder `~/.config/muoi/extensions/<id>`, with `muoi.json` and the program. The `id` is the name of the folder: 2 to 32 of `a-z`, `0-9` and `-`. Never write over a folder that is there.

- Use Ruby 2.6, Perl or a shell: they come with macOS. `/usr/bin/python3` needs Apple's Command Line Tools.
- Flush after every line.
- Answer within five seconds. If the work takes longer, first show a page that says so, and send one more when it fails.
- Pass arguments to other programs as a list, never as a shell command built from text. A title may hold anything.
- Ask again before anything that deletes, stops, sends or approves, also when the user wants it on <kbd>↵</kbd>. The first action ends in `…` and opens a page that names the item, and an action on that page does it. A *pick* on a page has an empty `id`, so put the item in the `id` of the page: it comes back as `screen`. Check that the item is still one you listed.
- Save only in the folder that `MUOI_DATA` names. A file saved beside the program makes Muỗi ask again every time.
- Write no password or token into a file. Use a tool that is signed in already, such as `gh`.
- Never read passwords, keychains, browser data or the files of another app, send usage data, or download code and run it.

Words on screen are lower case and short. An action is a verb: *open*, *copy address*, *stop…*. Only `title` in `muoi.json` starts with a capital letter.

## 4. Try it without Muỗi

Send one line for each thing the user does, and read what comes back:

```sh
cd ~/.config/muoi/extensions/my-tool
printf '%s\n' '{"on":"open"}' '{"on":"pick","screen":"words","id":"hello","action":"read"}' |
  MUOI_DATA="$(mktemp -d)" /usr/bin/ruby main.rb
```

Every line that comes back has to be one JSON object that the contract allows. Try a failure as well.

Do not try a real delete, message or approval. Give the program a way to print what it would do, such as `MY_TOOL_DRY_RUN=1` in the environment, or made-up data.

## 5. Let the user try it

Ask the user to open Muỗi, type the title and press <kbd>↵</kbd>. Muỗi shows the command and asks whether to run it. That answer belongs to the user. Do not give it in any way: no keys pressed in Muỗi for them, and no `defaults` command or edit on Muỗi's saved settings, where the answer is kept. Do not read those settings either. Muỗi asks again after each change.

Stop here, unless the user wants it in the store.

## 6. Send it to the store

Only when the user asks. Read [references/store.md](references/store.md) and follow it to the end.
