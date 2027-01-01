# Working on Muỗi

Muỗi is a keyboard launcher for macOS, written in Blood. The app is one process with one namespace (`muoi`) and one `State`. An extension is a program of its own, in any language.

Two skills hold the steps. Read the one that fits before you start:

- [muoi-app](.agents/skills/muoi-app/SKILL.md): change the app, in `src/`.
- [muoi-extension](.agents/skills/muoi-extension/SKILL.md): write an extension, in `extensions/`. It needs no change to the app.

## Before you change the app

- [docs/architecture.md](docs/architecture.md) says which file does what.
- Do not guess Blood from Rust or Swift. `blood guide` lists its topics, `blood guide std` is the standard library, and `blood show <name>` prints a function and who calls it.
- Look for a helper first. A second function with the same name does not compile.

## Rules that no test catches

1. A turn of the main loop takes under 5 ms. Slow work goes to a thread and comes back as a message.
2. A handler changes `State` or sets a flag. The main loop, or a thread it started, calls macOS.
3. Saved ids never change: `feature_id`, `action_id`, `choice_id`, `taste_id`. Change the word on screen instead.
4. Words, rows and colours follow [docs/interface.md](docs/interface.md). On screen, never write “other”: say which one.
5. What Muỗi reads, stores or sends is in [docs/privacy.md](docs/privacy.md). A change to that, or to how something looks or works, needs a yes from the maintainer first.
6. No new dependency. No secret in code, tests or logs. Test data is invented.

`make rules` checks who may call whom between the folders of `src/`. When it stops you, move the function to the folder it belongs to.

## Every list

Every list, on every screen, moves with ↑ ↓ and with the user's Down and Up keys, ⌃J and ⌃K by default. Bind them with `list_keys` and add the screen to the list navigation tests in `src/panel/list_keys_tests.blood`, `nested_keys_tests.blood` or `window_keys_tests.blood`. A question from macOS never closes the launcher or takes these keys away after it is answered.

Every launcher page uses the shared `footer`, and every action that is not a list choice belongs in ⌘K with its own shortcut.

## Every page

1. No button in the content of a launcher page. What a key does is a hint in the footer, also for a question, an error and a deletion. `make rules` stops a `button(` outside the settings, the setup and the permission card.
2. A hint is offered only while its key does something, and a click on it does the same. If a key must wait, the footer says for what.
3. No page is empty or only a line of text. What waits, asks, failed or has nothing to show says so in `page_says`, or in `stage_words` for a list, with the mascot beside the words. Say what is missing and what to do next.
4. Add each new state to `STATE_PAGES` in `src/panel/footer_tests.blood`. The tests there click every hint and check that no window hides one.
5. Look at the page as a picture, in the smallest window too, before you say it is done.

[Pages that wait or ask](docs/interface.md#pages-that-wait-or-ask) has the details.

## Leave no memory behind

What a screen, function, extension, note or settings page loads goes when the user leaves it. Drop it in `leave_view` in `src/panel/leave.blood`, and give pictures to `loosen`. `src/panel/leave_tests.blood` proves this for every way through the screens, and a new screen does not compile until it says there what it holds. Never answer `0` in its `held_in` to get past it. [Memory](docs/architecture.md#memory) says what may stay, and why.

## Before you say it is done

- Before opening a release PR, complete the [release checklist](CONTRIBUTING.md#release) on the integrated candidate. Feature-level checks alone do not count. Prepare and verify both GitHub notes and in-app *What’s New*.
- Run `make check`, or `make check-extension id=…` for an extension.
- Run `make budget` when you touched search or added code of some size. Never raise a number in `bench/budget.txt` or delete a test to get past it: say what it costs and let the maintainer decide.
- Every change to what people see needs a picture in the changelog on the web. Draw it with the app’s own code in `site/pictures/`, with invented data, and put it under its bullet in [CHANGELOG.md](CHANGELOG.md). [Pictures of a release](CONTRIBUTING.md#pictures-of-a-release) has the steps. Draw the docs pictures and films that show the old look again too.
- Say what you could not check. How a key press feels is for a person to try in the installed app.
- Leave commits, pushes and releases to the maintainer unless they explicitly authorise you to perform those actions for a named version. That authorisation applies only to that version. Follow the [release checklist](CONTRIBUTING.md#release), including all required reviews, checks and signing steps.
- Leave `make install` to the maintainer.
