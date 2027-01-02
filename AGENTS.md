# Working on LX1

LX1 is a keyboard launcher for macOS, written in Blood. The app is one process with one namespace (`lx1`) and one `State`. An extension is a program of its own, in any language.

Two skills hold the steps. Read the one that fits before you start:

- [lx1-app](.agents/skills/lx1-app/SKILL.md): change the app, in `src/`.
- [lx1-extension](.agents/skills/lx1-extension/SKILL.md): write an extension, in `extensions/`. It needs no change to the app.

## Before you change the app

- [docs/architecture.md](docs/architecture.md) says which file does what.
- Do not guess Blood from Rust or Swift. `blood guide` lists its topics, `blood guide std` is the standard library, and `blood show <name>` prints a function and who calls it.
- Look for a helper first. A second function with the same name does not compile.

## Rules that no test catches

1. A turn of the main loop takes under 5 ms. Slow work goes to a thread and comes back as a message.
2. A handler changes `State` or sets a flag. The main loop, or a thread it started, calls macOS.
3. Saved ids never change: `feature_id`, `action_id`, `choice_id`, `taste_id`. Change the word on screen instead.
4. Places, sizes, heights, spaces and click areas follow [docs/layout.md](docs/layout.md). Read it before you draw or change a screen, add a new screen to `PAGES` in `src/panel/layout_tests.blood`, and run `blood test . -k "docs/layout.md"`. A fault is mended, never listed.
5. Words, rows and colours follow [docs/interface.md](docs/interface.md). On screen, never write “other”: say which one.
6. What LX1 reads, stores or sends is in [docs/privacy.md](docs/privacy.md). A change to that, or to how something looks or works, needs a yes from the maintainer first.
7. No new dependency. No secret in code, tests or logs. Test data is invented.

`make rules` checks who may call whom between the folders of `src/`. When it stops you, move the function to the folder it belongs to.

## Every list

Every list, on every screen, moves with ↑ ↓ and with the user's Down and Up keys, ⌃J and ⌃K by default. Bind them with `list_keys` and add the screen to the list navigation tests in `src/panel/list_keys_tests.blood`, `nested_keys_tests.blood` or `window_keys_tests.blood`. A question from macOS never closes the launcher or takes these keys away after it is answered.

Every launcher page uses the shared `footer`, and every action that is not a list choice belongs in ⌘K with its own shortcut.

## Every page

1. Keep buttons out of launcher content except for Copy inside a code block, Translate’s controls and Storage’s Filters. Copy uses `draw_code_copy` and is also in the footer and ⌘K. Keep all Translate controls in their 1.5.1 positions, including Download and Retry in the pane and Swap both between the languages and in the footer. Keep Filters at the top right of Storage. Show each key’s action in the footer, even for a question, an error or a deletion. `make rules` still restricts `button(` to settings, setup and the permission card.
2. A hint is offered only while its key does something, and a click on it does the same. If a key must wait, the footer says for what.
3. No page is empty or only a line of text. What waits, asks, failed or has nothing to show says so in `page_says`, or in `stage_words` for a list, with its situation picture beside the words. Say what is missing and what to do next.
4. Add each new state to `STATE_PAGES` in `src/panel/footer_tests.blood`. The tests there click every hint and check that no window hides one.
5. Look at the page as a picture, in the smallest window too, before you say it is done.
6. No line between areas: group with space, titles and surfaces. `make rules` stops a thin line outside the places in [No lines between areas](docs/interface.md#no-lines-between-areas).

[Pages that wait or ask](docs/interface.md#pages-that-wait-or-ask) has the details.

## Leave no memory behind

What a screen, function, extension, note or settings page loads goes when the user leaves it. Drop it in `leave_view` in `src/panel/leave.blood`, and give pictures to `loosen`. `src/panel/leave_tests.blood` proves this for every way through the screens, and a new screen does not compile until it says there what it holds. Never answer `0` in its `held_in` to get past it. [Memory](docs/architecture.md#memory) says what may stay, and why.

## Before you say it is done

- Before opening a release PR, complete the [release checklist](CONTRIBUTING.md#release) on the integrated candidate. Feature-level checks alone do not count. Prepare and verify both GitHub notes and in-app *What’s New*.
- While you work, run `make check-feature id=notes` for the folder of `src/` you change, or `blood test . -k "part of a name"`. It runs what the change can break nearby, and says how many tests further away it left out. Run it outside a sandbox: tests of the clipboard, icons and windows fail in one.
- When a step is finished, run `make check-feature` without an id. It runs every test whose code changed since it last passed on this Mac, and nothing twice. For an extension, run `make check-extension id=…`.
- `make check` runs everything again. That is for the integrated candidate of a release and for GitHub, not for each step. Start it with `lockf -k -t 7200 /private/tmp/muoi-heavy.lock make check`, so that two heavy runs never meet on one Mac.
- Run `make budget` when you touched search or added code of some size. Never raise a number in `bench/budget.txt` or delete a test to get past it: say what it costs and let the maintainer decide.
- Every change to what people see needs a picture in the changelog on the web. Draw it with the app’s own code in `site/pictures/`, with invented data, and put it under its bullet in [CHANGELOG.md](CHANGELOG.md). Write what changed so the text stands on its own. GitHub shows pictures only for major changes: at most three per release, each 280 px wide. Follow the markup examples in [Pictures of a release](CONTRIBUTING.md#pictures-of-a-release). Draw the docs pictures and films that show the old look again too.
- Say what you could not check. How a key press feels is for a person to try in the installed app.
- Leave commits, pushes and releases to the maintainer unless they explicitly authorise you to perform those actions for a named version. That authorisation applies only to that version. Follow the [release checklist](CONTRIBUTING.md#release), including all required reviews, checks and signing steps.
- Leave `make install` to the maintainer.
