---
name: muoi-extension
description: Write, fix or review a Muỗi extension, a small program in any language that shows lists, pages, forms or a text to type in the launcher by printing JSON lines. Use when someone wants Muỗi to show their own data or tool, mentions muoi.json or the extension store, or works in extensions/ or ~/.config/muoi/extensions.
license: MIT
---

# Write a Muỗi extension

`docs/extensions.md` is the whole contract: every field, line and limit. Read it first, and do not invent a field. For the store, read `docs/publish-an-extension.md` too.

## Steps

1. Say in one sentence what the user finds, and what <kbd>↵</kbd> does to it. If that takes two sentences, make it smaller.
2. Run `make extension id=my-tool`. It copies `extensions/_template`, a list and a page in Ruby. Work only in `extensions/my-tool`.
3. Write the program. Try it without Muỗi, with one line for each thing the user does:

   ```sh
   cd extensions/my-tool
   printf '%s\n' '{"on":"open"}' '{"on":"pick","screen":"words","id":"hello","action":"read"}' | /usr/bin/ruby main.rb
   ```

   Every line on standard output is one JSON object. An unknown line on standard input is not an error.
4. Fill in `muoi.json`, `README.md` and `CHANGELOG.md`. Ask for the GitHub name in `author` when you do not know it. A shot is no picture: save one line of JSON that the program could send, with made-up data, in each `shots/<n>.json`.
5. Run `make check-extension id=my-tool` until it says that the extension is ready. It checks the form, not whether the program is right.
6. Ask the user to run `make try id=my-tool` and open it in Muỗi. Never say yes for them.

The check also passes with the template's icon. Say so when a person still has to draw one.

## Choose the screen

| The user wants to | Send | Example in `extensions/` |
|---|---|---|
| Find one of many things | a list. Muỗi searches it, so send all items, up to 1,000 | `ports` |
| Read about one thing | a page, with the numbers in `facts` | `homebrew` |
| Give a few answers | a form | *stop…* in `ports` |
| Type a given text against the clock | a text to type. Muỗi marks the letters and counts | `blood-rush` |

## What goes wrong most

- **No answer in five seconds.** First show a page that says what is happening, then replace it.
- **The page stays there.** That page counts as the answer, so when the work fails after it, send one more that says why.
- **The output is held back.** Flush after every line.
- **It saves in its own folder.** Then its files change and Muỗi asks again each time. Save in the folder that `MUOI_DATA` names.
- **It builds a shell command from text.** Pass arguments as a list, because a title may hold anything.
- **A page does not say what it is about.** A *pick* on a page has an empty `id`. Put the item in the `id` of the page: it comes back as `screen`.
- **It stops or deletes at once.** Ask first, and end the action with `…`.
- **It uses more than it says.** `uses` names `network`, `files` and `programs`, and the README names each one.
- **It assumes a tool.** macOS comes with Ruby 2.6, Perl and the shells. `/usr/bin/python3` needs Apple's Command Line Tools, so the README has to say so.

## Words

Lower case, short, plain English. An action is a verb: *open*, *copy address*, *stop…*. Take the words of `docs/interface.md` when they fit.

## Never

- Read passwords, keychains, browser data or the files of another app.
- Send usage data anywhere.
- Download code and run it.
