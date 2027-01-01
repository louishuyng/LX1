# Contribute to Muỗi

Bug reports, fixes and new features are welcome. This page takes you from a fresh clone to a pull request.

## Before you start

- **A bug:** open an issue with the steps that cause it.
- **A security problem:** report it in private, as [Security](SECURITY.md) says.
- **A small fix:** send the pull request.
- **An extension:** follow [Publish an extension](docs/publish-an-extension.md). It needs no issue.
- **A new feature or a change in how something works:** open an issue first. We agree on what it does before you spend time on it.

## Set up

You need a Mac with Apple silicon, macOS 15 or later, the Xcode Command Line Tools and [Blood](https://blood-lang.org). `package.blood` pins the compiler version, and Blood downloads it when you lack it.

```sh
git clone https://github.com/louishuyng/muoi.git
cd muoi
make check
```

`make check` runs the type checker, the folder rules, the update proof and the tests. It also runs `python3 tools/test-translate-cancel.py` to check that Translate follows the macOS sheet that downloads a language, with a simulated window. One of the tests is a proof that [a screen you leave keeps nothing in memory](docs/architecture.md#memory). It uses `verify`, a package from Blood that only the tests use and `make app` leaves out. The first run takes longer because it fetches the packages.

With Blood 0.0.22, `make app` builds a temporary copy of the locked packages with [a panel fix](tools/blood-0.0.22.patch) for [Blood #3631](https://github.com/anomalyco/blood/issues/3631). The patch also makes Blood look for new work every 100 ms instead of every 16 ms while two or more windows are open, which is what an open Settings window cost. It also keeps the launcher open when you change to another desktop or a full-screen app, where macOS hands the keyboard to the app that was last used there. It leaves the package cache untouched. A package that only the tests use is left out. The next compiler version skips this step. When upgrading, repeat the rapid close and reopen test with Glass and Solid, then remove the patch and build helper.

Run `MUOI_PERF_GATE=1 MUOI_SAMPLE_PROCESSES=1 BLOOD_NO_VERDICT_CACHE=1 blood test . -k performance --release --show-output` on an idle Mac. The launcher handlers, scroll handlers and batched Monitor sampler must each finish 95% of turns in under 5 ms. CI also checks that scrolling follows the first frame and direction changes at 16 ms intervals. These headless checks do not measure the time to display a frame on a physical screen.

For a new scrollable view, add a fixture that moves in both directions, measure its handler and list its sample name in `.github/workflows/check.yml`. A missing sample fails the check.

CI requires timing samples from the launcher, every scroll case and the sliced Monitor scan. It checks rendered row positions in both floating and panel Notes, then compiles the patched app with `python3 tools/panel-trial.py --build-only`. It does not measure native frames, memory or CPU.

The headless tests also check that empty extension and function folders stop polling and that 64 Store or extension rows settle within 40 picture loads, even after a jump to the last row. The emoji page is timed with the full catalogue: no turn of its main-loop work may take 5 ms at p95, and the grid must open and search with every row in sight already drawn. They measure bytes allocated per refresh of eight unchanged notes and per layout of a growing Ask answer. These are allocation totals, not the app’s memory footprint. The performance gate also checks that Ask layout stays under 5 ms at p95.

Only run trusted builds on your own Mac. The native trial times each synthetic message through the next loop turn, including waits. It reports AppKit hide time (`orderOut`), Metal drawable acquisition (`drawable`) and time from acquisition to display (`present`) separately. A missing presentation timestamp counts as unavailable. None of these numbers measures keystroke-to-screen latency.

Run `python3 tools/panel-trial.py` on a Mac with a display. Leave it alone during the test. It opens real windows with synthetic input and private profiles for Glass and Solid in Full and Compact. It checks the view, AppKit visibility and key window on every step. Warm opens and closes must stay below 250 ms and their p95 below 100 ms. Hidden CPU must stay below 2% of one core, hidden physical footprint at or below 64 MiB and median RSS growth below 8 MiB between cycles 16–30 and 76–90. These regression limits do not guarantee the 50 MB target on a normal profile.

Run `make rest` on a Mac with a display. It starts a copy with its own bundle ID, home and settings, gives it twelve pictures of 6016 × 3384 to list, then opens and closes a floating note with ⌃⌥⇧⌘9. The terminal needs Accessibility to press the shortcut. While hidden, Muỗi must use at most 1% of one core and 64 MiB. Peak footprint must stay at or below 64 MiB before the first window draws and 300 MiB afterwards. It runs once for each place of the mascot, because only the corner has a window for it. Add `--mascot "in bar" --size large` to this trial or to the panel trial for the search bar at its highest.

The same trial sends SIGUSR1 to that copy to show the launcher. With empty function and extension folders, it waits three seconds for opening work to finish and measures the next five seconds. The idle launcher must use at most 0.5% of one core and average at most 15 interrupt wake-ups per second.

`make rest` then runs `python3 tools/rest-trial.py --screens`. It opens and leaves the screens, a floating note and Settings for 25 rounds, measures the hidden app, and does 20 more rounds, which takes about 11 minutes. Memory may grow by at most 8 MiB between the two measurements and must stay under 140 MiB. The first rounds are left out because macOS keeps freed blocks for the next use, and what it keeps levels off after about 25 rounds. To see what the app itself still holds, run `heap -s` on the copy.

Add `--monitor` to send Carbon events inside the trial process, not system keystrokes. The launcher runs alone. Each cycle reopens Monitor after a shortcut and two Escapes, switches views and sends two shortcuts in one turn. Clipboard history and file indexing stay off.

Repeat with `--monitor-focus` to replace two shortcut dismissals with focus transfers: step 6 every cycle and step 11 on even cycles. Compare the two runs separately. On failure, the trace shows both windows (number, visible, key), the app’s key window, input-source timing and the preceding close. A zero key-window number cannot identify an external app.

Run `python3 tools/panel-trial.py --spaces` only for a manual comparison with Spotlight. Wait for “Launcher ready”, then use ⌃⌥⇧⌘9 to open the launcher. Swipe to another desktop and back, cancel a swipe halfway, and cross into a full-screen app. Reopen immediately and type a test character after each change. Repeat with a floating note. The two-minute trace prints event times and window numbers, not text or screenshots. A recorded Space change alone does not mean the interaction passed.

| Command | What it does |
|---|---|
| `make check` | Checks types, ownership, the rules and the proof, then runs the tests |
| `make rules` | Only the rules: who may call whom, where buttons may stand, unused names, tests that check nothing |
| `make budget` | Measures the size, the speed of search and the number of tests, and stops when they are over [the budget](docs/guarding-main.md#the-budget) |
| `make app` | Builds `build/Muoi.app` |
| `make install` | Builds, replaces `~/Applications/Muoi.app` and opens it |
| `make dmg` | Builds `build/Muoi-<version>.dmg`, signed but not notarized |
| `make notarized` | Builds the same image and has Apple notarize it. Needs a Developer ID and a `notarytool` keychain profile, made with `xcrun notarytool store-credentials muoi` |
| `make toolchain` | Installs the Blood version that `package.blood` asks for |
| `make notes` | Prints the release notes of the current version |
| `make extension id=my-tool` | Starts an extension from the template |
| `make try id=my-tool` | Links it into Muỗi on this Mac |
| `make check-extension id=my-tool` | Says what to change before the store can take it |
| `make clean` | Deletes `build/` |

## Find your way

- [Architecture](docs/architecture.md): which file does what, and how a key press becomes a frame.
- [Add a feature](docs/adding-a-feature.md): the steps, in order.
- [Words, rows and colours](docs/interface.md): which word, place and colour to use on screen.
- [Privacy](docs/privacy.md): what Muỗi may read and store. A change to this needs an issue first.

## Rules for a change

1. Change one thing per pull request.
2. Add a test next to the code when the change has logic. Tests are `test "…"` blocks at the end of the file they cover.
3. Move the selection at once. The highlight is on the new row in the first frame, and decoration runs after it.
4. Leave a comment only when the code cannot say why.
5. Add no dependency without an issue.
6. Stay within the budget: the program and update ZIP may each grow by up to 2% per change. The disk image has a size cap, but no limit per change ([why](docs/guarding-main.md#why-these-numbers)). Search may get up to 20% slower, no search may find the wrong thing first, and no test may go. [bench/budget.txt](bench/budget.txt) has the numbers.

## Send the pull request

1. Run `make check`.
2. Install the build and try your change with real keys. Input methods and system shortcuts behave differently from tests.
3. Attach a screenshot or a short recording when the change is visible.
4. Say what changed, why, and how you checked it.

GitHub runs `make check` and `make app` on every pull request and every push to `main`, and the tests again with the memory and overflow checks of the compiler. A pull request also gets its size and speed measured next to `main`: when `budget` is red, its summary shows which number and by how much. Say what people get for it, or make it smaller. Every night it runs them once more for data races, and feeds random text to everything that reads what others send.

Your first runs wait until the maintainer allows them. Some files need the maintainer’s yes, such as the workflows, `package.blood`, the updater and what calls macOS: [CODEOWNERS](.github/CODEOWNERS) lists them. Leave them out when your change works without them.

If people who use Muỗi will notice the change, add a line to [CHANGELOG.md](CHANGELOG.md) under the next version.

## Release

For maintainers. [Guard main](docs/guarding-main.md) has the settings that protect `main` and the tags. `main` is the only long-lived branch, and a release is a tag on it.

### Pictures of a release

A change to what people see has a picture under its bullet in the changelog. The web shows it, and `make notes` puts it in the notes on GitHub.

1. Add the scene to [release.blood](site/pictures/release.blood) as `release-1-4-1-files` and `release-1-4-1-files-s`, the smaller one for phones. If a docs picture shows the change already, use that one.
2. Draw it with `python3 site/pictures/draw.py release`. It writes both files to `docs/media/steps/` and their digests to `site/pictures/drawn.json`.
3. Put it under the bullet, indented by two spaces: `![What it shows](docs/media/steps/release-1-4-1-files.webp "The caption")`.
4. Draw again what shows the old look in the guides, their films and the README.
5. Look at the page with `python3 site/build.py` before you open the pull request.

### Before opening a release pull request

Record the exact candidate revision, machine, macOS version and baseline. Review every feature, including unchanged ones. For each, record the result, evidence and any missing work. Do not open the release PR with unresolved critical bugs, missing required media or unverified checks. Repeat affected checks if the candidate changes.

- **End to end:** Run `make check`. On a real Mac with disposable profiles, test fresh install, upgrade, rollback and restart. Exercise every feature with keys and pointer, including permission denials, cancellation and errors. Check rapid reopen, switching features and Spaces, focus, late replies, crashes and blank or stale frames. Use fixtures for destructive actions.
- **Performance:** Run `make budget` against main, the uncached release tests and the native panel trials described above. Compare cold and warm latency, frame stalls, CPU and physical footprint during use and after hiding. Report RSS separately. Keep measurements and failure traces.
- **CI:** Map each regression to a repeatable test. Check which tests the workflows actually run, not just compile. Add missing reliable checks and verify they catch a known failure. Record any checks that need a real display or gestures.
- **Content:** Check every feature against the README, landing page and docs. Review each docs page for accurate steps, shortcuts, screenshots and a playable example. Check the artist’s feature clips, captions, posters and sound against the final UI. Run `python3 -m unittest discover site` and `python3 site/build.py --out <empty-directory>`. Review the rendered pages and links, not just the files.

1. Prepare both sets of release notes before opening the PR:
   - **GitHub:** Match the version in [Info.plist](app/Info.plist) and [package.blood](package.blood). Finish that version’s [changelog](CHANGELOG.md) entry, with a picture for each change people can see, and check the output of `make notes`.
   - **In the app:** If the release adds something to try, set `NEWS_OF` to the release series (for example, `1.3` for `1.3.0`) and update `new_things` in [news.blood](src/update/news.blood). Give each item a short explanation, a demo and a destination that opens with ↵. If a patch release adds something to try, add it to the items of its series and set `NEWS_WITHOUT` to the version before it, so that the row shows once more. Keep the current series and items for fixes alone.
   - **Verify the upgrade:** Run `make check` and test an upgrade from the previous series (1.2.1 for 1.3.0) with a disposable profile. Check that unread *What’s New* leads the list without taking the default selection. Restart before reading it and check again. Try each item with ↵. After reading it, reopen the launcher and check that the unread row stays gone, including after a patch update in the same series. Test rollback with a disposable profile and verify the earlier version starts.
   - **Muỗi 1.3.0:** Capture What’s New at small and large text sizes and check every destination. Compare all five themes in Look, the search prefix and the running app icon: Blood M70, Bone M66, Amber M67, Swamp M69, Vein M68. Since 1.5.1 the logo in Finder follows the theme too. Verify the README, site, docs and videos against the same artwork. Attach narrated or sound-enabled PR evidence. Publish the site only after the app release and its disk image are available.
   - **Visual approval:** Get maintainer approval of the punk prototypes for themes, feature icons, dividers, the default font, Kéo máu selection, Glow, Compact Pour and the area below search before implementation. In all five themes, switch from Search to Settings mid-keystroke and mid-pour. Check the first frame and subsequent frames for stray effects below search. Return to Search, repeat with Reduce Motion, and measure scroll latency.
   - **Sound approval:** Get maintainer approval of the Punk × Blood audio preview before implementation. Verify No Sound and preserve the previous sound preference on upgrade. Navigate rapidly and check for overlap, harsh peaks and delayed cues. Confirm playback never blocks a main-loop turn.
   - **Landing page:** Do not publish the previous design. After approval of the Punk × Blood prototype, test effects, interactions, Retina images, video playback and sound on mobile and in Safari. Measure page weight, load time and frame stalls. Have the maintainer try the final page on a real phone and in Safari before merging the web changes.
2. Open the PR with the evidence above. Merge it, and wait until the checks on `main` are green.
3. Push the tag: `git tag -s v1.0.0 -m v1.0.0` and `git push origin v1.0.0`.

The `release` workflow does the rest. It runs every check again, builds the app, signs it, has Apple notarize it, proves that the app and the image are ours, signs `update.txt` for the updater, makes the release public with its notes, and pushes the cask to `homebrew-muoi`. Muỗi on other Macs updates within a day.

`make publish` does the same from your Mac when GitHub cannot. The tag has to be pushed, and `gh` has to be signed in as the owner of the repository.

The `release` environment on GitHub holds the keys, and only a tag `v*` can use it: `DEVELOPER_ID_P12` (base64), `DEVELOPER_ID_PASSWORD`, `NOTARY_KEY`, `NOTARY_KEY_ID`, `NOTARY_ISSUER`, `UPDATE_KEY` and `HOMEBREW_KEY`, a deploy key of `homebrew-muoi`. The update key is also in `~/.config/muoi-release` on the maintainer's Mac. Keep a copy somewhere else too: without it, no copy of Muỗi can update again.

## Extension store

For maintainers. A merge to `main` that changes `extensions/` starts the `store` workflow: it packs every extension, signs the list and uploads both to the release named `store`. `make store` does the same from your Mac.

- The `store` environment holds `STORE_KEY`, the content of `~/.config/muoi-release/store.key`. This key signs only the list, never the app. Allow only `main` in the environment.
- The release `store` must stay a prerelease and never become the latest one, because Muỗi looks for its own update in the latest release.
- To withdraw an extension, add its id and the reason to `extensions/stopped.json`, as `{"my-tool":"it deletes files"}`. Keep its folder.

By contributing, you agree that your work is under the [MIT license](LICENSE).
