---
name: muoi-extension
description: Write, fix or review a Muỗi extension, a small program in any language that shows lists, pages, forms or a text to type in the launcher by printing JSON lines. Use when someone wants Muỗi to show their own data or tool, mentions muoi.json or the extension store, or works in extensions/ or ~/.config/muoi/extensions.
license: MIT
---

# Write a Muỗi extension in this repository

Read these first. This page only adds what is different here.

- [plugins/muoi/skills/muoi-extension/SKILL.md](../../../plugins/muoi/skills/muoi-extension/SKILL.md), sections 2 to 5: how to write and try one, the words, and what an extension never does. People who use Muỗi get the same page.
- `docs/extensions.md`: the whole contract, with every field, line and limit. Read it here and not from GitHub.
- `docs/publish-an-extension.md`: the rules of the store.

## Steps

1. Run `make extension id=my-tool`. It copies `extensions/_template`, a list and a page in Ruby. Work only in `extensions/my-tool`, and not in `~/.config/muoi/extensions`.
2. Write the program, and try it without Muỗi.
3. Fill in `muoi.json`, `README.md`, `CHANGELOG.md` and `shots/`, as section 4 of [store.md](../../../plugins/muoi/skills/muoi-extension/references/store.md) says.
4. Run `make check-extension id=my-tool` until it says that the extension is ready.
5. Ask the user to run `make try id=my-tool` and open it in Muỗi. Never say yes for them.

## Choose the screen

| The user wants to | Send | Example in `extensions/` |
|---|---|---|
| Find one of many things | a list. Muỗi searches it, so send all items, up to 1,000 | `ports` |
| Read about one thing | a page, with the numbers in `facts` | `homebrew` |
| Give a few answers | a form | *stop…* in `ports` |
| Type a given text against the clock | a text to type. Muỗi marks the letters and counts | `blood-rush` |

Take the words on screen from `docs/interface.md` when they fit.
