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

`make check` runs the type checker, the rules of the folders, a proof of the update and every test. The first run takes longer because it fetches the packages.

With Blood 0.0.22, `make app` builds a temporary copy of the locked packages with [a panel fix](tools/blood-0.0.22.patch) for [Blood #3631](https://github.com/anomalyco/blood/issues/3631). It leaves the package cache untouched. The next compiler version skips this step. When upgrading, repeat the rapid close and reopen test with Glass and Solid, then remove the patch and build helper.

Run `MUOI_PERF_GATE=1 MUOI_SAMPLE_PROCESSES=1 BLOOD_NO_VERDICT_CACHE=1 blood test . -k performance --release --show-output` on an idle Mac. The launcher handlers and batched Monitor sampler must each finish 95% of turns in under 5 ms. Neither test measures the time to display a frame.

Run `python3 tools/panel-trial.py` separately. It opens real windows with synthetic input and private profiles for Glass and Solid. Leave the Mac alone while it runs. It flags warm opens or closes at 1 second, p95 at 100 ms, or an 8 MiB rise in median RSS between cycles 16–30 and 76–90. These are regression thresholds, not proof that the app never leaks.

| Command | What it does |
|---|---|
| `make check` | Checks types, ownership, the rules and the proof, then runs the tests |
| `make rules` | Only the rules: who may call whom, unused names, tests that check nothing |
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

1. Set the version in `app/Info.plist` and finish its part of `CHANGELOG.md`. When it brings something to try, set `NEWS_OF` and `new_things` in `src/update/news.blood`, which people see after the update.
2. Merge it, and wait until the checks on `main` are green.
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
