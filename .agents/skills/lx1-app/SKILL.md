---
name: lx1-app
description: Change the LX1 app itself, in src/. Use when adding or fixing a feature, view, list row, shortcut, setting, sound, animation or macOS call, or when reviewing such a change. Not for extensions in extensions/, which need no change to the app.
license: MIT
---

# Change the LX1 app

Find the closest thing that exists and follow it. A second way to draw a list, save a choice or run a thread is a finding in review, even when it is nicer.

| You are making | Follow |
|---|---|
| A feature with a screen | `src/monitor/monitor.blood` |
| A feature without a screen | *Force quit* in `src/panel/menu.blood` |
| A page that asks, waits, failed or is empty | `page_says` and `draw_says` in `src/panel/stage.blood`, and its keys in the footer |
| A choice in settings | `choice_values` and what stands around it in `src/panel/features.blood` |
| Work on a thread of its own | `src/files/watch.blood` |
| A file with the user's own work | `Shelf.save` in `src/notes/notes.blood` |
| A download | `src/system/web.blood` |

## Steps

1. Say what must be true when you are done, and how you will see it.
2. Read the pages for what you touch, from the table below. Skip the rest.
3. Write the test at the end of the file it covers, and see it fail: `blood test . -k "part of its name"`.
4. Make the smallest change that passes. Do not tidy the code around it.
5. Search `README.md`, `docs/` and `CHANGELOG.md` for what you changed, and make them true again.
6. Run `make check-feature id=notes` with the folder you changed until it passes, then `make check-feature` once. Read your diff once against the pages of step 2.

| You touch | Read |
|---|---|
| A new feature | `docs/adding-a-feature.md`, all steps in order |
| Any screen, before you draw or change it | `docs/layout.md`. Then run `blood test . -k "docs/layout.md"` and, for a colour, `blood test . -k "can be read in every theme"` |
| Any text, row or colour | `docs/interface.md` |
| Anything that moves | `docs/motion.md` |
| Threads, updates, extensions, tokens, saved names | *Rules worth knowing* in `docs/architecture.md` |
| Files, clipboard, network, permissions | `docs/privacy.md` |
| Something that looks odd | `docs/adr/` |

## What goes wrong most

- **Calls between folders.** `look`, `text` and `system` know no feature. A feature calls another one only at its door, which `docs/architecture.md` names.
- **A closure in a `let` does not compile.** Pass it straight to the call, or write a named `fn`.
- **A test that touches files, the clock or a process needs its services.** Wrap its body in `provide { std.sys.Host } { … }`. Pure logic needs none.
- **`Msg` and `State` grow by accident.** A feature keeps its state in its own struct and its messages in its own enum.
- **Work while hidden.** A feature that is off, or a panel that is hidden, does nothing and holds no shortcut.
- **A button in a page, or a page with only a line of text.** Keys go in the footer, and the state goes in `page_says`. Add it to `STATE_PAGES` in `src/panel/footer_tests.blood`.
- **A hint that does nothing yet.** Offer a key only while it works, and say in the footer what it waits for.
- **Fixed sizes and colours.** Take them from `Look`, or 18 pt text and light themes break.
- **Bytes and letters.** A Vietnamese letter takes more than one byte. Cut text with `cut`, and measure it with `columns`.
- **The same check again and again.** Do not repeat `make check` while you work. `make check-feature id=…` runs the tests of one feature, those that call it directly and the rules of every screen. When a shared file changed, it says so and runs more.
- **The user's files.** When a file cannot be read, keep it and write beside it. Then test the file that LX1 itself wrote, too.
- **A long header.** The comment at the top of a file has at most two lines, or `make rules` stops.

## Done when

- `make check-feature` without an id passes, and the new test fails without your change.
- `CHANGELOG.md` has a bullet that explains each change users will notice: under the next version, or under a new `## Unreleased` at the top. Add a picture for each visible change on the web. On GitHub, show only pictures of major changes, at most three per release at 280 px wide. Follow the forms in [Pictures of a release](../../../CONTRIBUTING.md#pictures-of-a-release).
- You listed what a person still has to try by hand.
