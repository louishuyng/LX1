# Guard main

Anyone may send a pull request. This page says what GitHub checks before a merge, why, and which settings of the repository make it count. It is for the maintainer, and for a contributor whose check is red.

## What stops a pull request

| Check | It is red when |
|---|---|
| `check` | types, folder rules, proofs, tests or either app build fail, a launcher or sliced Monitor timing is missing, or its p95 reaches 5 ms |
| `memory` | a test reads wrong memory or overflows a number |
| `budget` | the app gets too big or too slow, a search finds the wrong thing first, the app does not start, or a test is gone |
| `extension` | an extension breaks a [rule of the store](publish-an-extension.md#rules). It runs only when `extensions/` changes |

## The budget

[`bench/budget.txt`](../bench/budget.txt) holds the limits, one line each. A number has a limit of its own, a limit on how far one change may move it from `main`, or both. The first stops slow growth, the second stops a jump.

`make budget` measures your tree. To compare it with `main` as GitHub does:

```sh
git worktree add --detach build/main origin/main
make budget against=build/main
git worktree remove --force build/main
```

It takes about two minutes. The table is also in the summary of the `budget` job.

When it is red and people get something for the cost, say so in the pull request and raise the number in `bench/budget.txt`. The maintainer decides.

### Why these numbers

Measured on 26 December 2026 with version 1.0.0, on GitHub's `macos-15` machine (a virtual M1 with 3 cores).

| | Measured | How far it moved with no change |
|---|---|---|
| Program | 5,905,136 bytes | 0 bytes in 2 builds |
| Image | 4,817,354 bytes | 25 bytes in 3 images |
| One key in the main list | 0.38 to 0.40 ms | 4% in 6 runs |
| Memory after 8 seconds | 30 to 32 MB | 7% in 5 starts |

- **Sizes:** the program and the update ZIP can each grow by at most 2% per change. The disk image and update ZIP each have an 8,000,000-byte cap. In [#32](https://github.com/louishuyng/muoi/pull/32), GitHub measured the disk image at [104,210 bytes over main with the full emoji list](https://github.com/louishuyng/muoi/actions/runs/51996278005) and [135,261 bytes over main with a shorter list](https://github.com/louishuyng/muoi/actions/runs/52004046881/job/160790773495). The image did not track the size of the added content. We do not know why, so the table still shows the difference but it no longer blocks a change.
- **Time** on a shared machine says little alone. The job therefore builds both trees, lets them take turns five times on the same machine, and compares the best run of each. The 20% is five times what we saw with no change.
- **Work** is the number of allocations. It is the same in every run, so it shows a small loss that time hides. Counting instructions would be better, as [rustls does](https://github.com/rustls/rustls/blob/main/ci-bench/README.md), but GitHub's Macs do not offer the counter.
- **Not in the budget:** how long the app takes to show. Nothing in the app says when it is ready, and its processor time in the first seconds went from 0.37 to 0.63 s with no change.

GitHub's numbers differ from those of your Mac, because the compiler links another SDK. Compare only numbers of one machine.

## Investigate a slow panel

Use [the native trial](../tools/panel-trial.py) on a trusted Mac with the display awake. Alternate the two builds on that Mac and keep each mode separate. [Google Benchmark explains why run order matters](https://google.github.io/benchmark/random_interleaving.html). Do not compare the trial's private profile with a normal profile that indexes files and records clipboard history.

- For a long turn, use `sample` on the trial process to locate a wait. Use [Time Profiler and Thread State Trace](https://developer.apple.com/videos/play/wwdc2023/10248/) to distinguish CPU work from blocking. A stack sample alone cannot explain a specific slow turn.
- For missing frames, compare [animation hitches](https://developer.apple.com/videos/play/tech-talks/10856/) with [Metal System Trace](https://developer.apple.com/videos/play/wwdc2020/10603/) where available. Use [presentedTime](https://developer.apple.com/documentation/metal/mtldrawable/presentedtime?language=objc) rather than command submission to date a displayed frame.
- For growth after hiding, compare `footprint` and `vmmap -summary` at the same point in successive runs. Use [Allocations and VM Tracker](https://developer.apple.com/documentation/xcode/analyzing-the-memory-usage-of-your-metal-app) to separate heap growth from graphics resources. [Leaks](https://developer.apple.com/library/archive/documentation/Performance/Conceptual/ManagingMemory/Articles/FindingLeaks.html) will not flag a cache the app can still reach.

Check installed templates with `xcrun xctrace list templates`. Keep recordings separate from timing runs.

## Who may let what through

[`.github/CODEOWNERS`](../.github/CODEOWNERS) lists the files that need a yes from the maintainer: what GitHub runs, what agents load and follow, what builds and signs the app, the checks, updates, accounts, the parts that call macOS, and the promises about privacy. An extension in a folder of its own is not in the list.

The file alone stops nobody. GitHub asks the owner for a review, and blocks the merge only when a ruleset says so ([About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)). Today only the maintainer can merge at all. The ruleset matters against a slip, and from the day a second person can write.

## Settings

Only the owner can set these, on the pages of the repository.

**Settings → Rules → Rulesets → New ruleset → New branch ruleset**

| Field | Value |
|---|---|
| Ruleset name | `main` |
| Enforcement status | Active |
| Bypass list | Add bypass → Repository admin, then change “Always allow” to “For pull requests only” |
| Target branches | Add target → Include default branch |
| Restrict deletions | on |
| Block force pushes | on |
| Require a pull request before merging | on |
| ↳ Required approvals | 1 |
| ↳ Dismiss stale pull request approvals when new commits are pushed | on |
| ↳ Require review from Code Owners | on |
| ↳ Require approval of the most recent reviewable push | on |
| Require status checks to pass | on |
| ↳ Add checks | `check`, `memory`, `budget`, each from GitHub Actions |

- **The bypass** is there because nobody can approve their own pull request. The maintainer merges their own with “bypass rules”, and so sees that it is an exception. “For pull requests only” also means that `main` takes no direct push, not even from the maintainer. Choose “Always allow” to keep direct pushes.
- **Leave `extension` out.** A required check that does not run [stays pending and blocks the merge](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks). Look at it yourself before you merge an extension.
- **Leave “Require signed commits” off.** Most contributors do not sign.

**Settings → Rules → Rulesets → New ruleset → New tag ruleset**, because a tag `v*` starts a release: name `releases`, Active, bypass Repository admin, target `v*`, with Restrict creations, Restrict updates and Restrict deletions on.

**Settings → Actions → General**

| Field | Value |
|---|---|
| Require actions to be pinned to a full-length commit SHA | on |
| Approval for running fork pull request workflows from contributors | Require approval for all external contributors |
| Workflow permissions | Read repository contents and packages permissions |
| Allow GitHub Actions to create and approve pull requests | off |

Before you approve a run, read what the pull request changes in `.github/`, `Makefile` and `tools/`.

## Pull requests and secrets

A pull request runs its own code: `make app`, the tests, and even its own version of the workflow. So the machine it runs on must have nothing to steal.

| Workflow | Starts on | Can write | Secrets |
|---|---|---|---|
| `check` | pull request, push to `main`, release | no | none |
| `extension` | pull request | no | none |
| `nightly` | clock, by hand | no | none |
| `store` | push to `main` | releases | environment `store`, only for `main` |
| `release` | tag `v*` | releases | environment `release`, only for `v*` |

Keep it so:

1. **Use `pull_request`, never `pull_request_target` or `workflow_run` with code of the pull request.** The first gives a fork [no secrets and a token that only reads](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request). The others run [with the rights of the repository](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/).
2. **Keep every secret in an environment**, and never at the level of the repository.
3. **Put nothing that a stranger wrote into `run:`.** The title of a pull request, a branch or a file name goes through `env:` and quotes ([script injection](https://docs.github.com/en/actions/reference/security/secure-use)).
4. **Pin an action to its full commit**, check out with `persist-credentials: false`, and start with `permissions: contents: read`.
5. **Share no cache** between pull requests and a workflow that has secrets. We have none.

A merge is the moment when code gets near the keys: `store` and `release` build what is on `main`. Reading the pull request is what protects them.

## What others do

| Project | What we took |
|---|---|
| [Bun](https://github.com/oven-sh/bun/blob/main/.github/CODEOWNERS) and [Zed](https://github.com/zed-industries/zed/blob/main/.github/CODEOWNERS) | A short list of owners that begins with the list itself |
| [Ghostty](https://github.com/ghostty-org/ghostty/blob/main/CODEOWNERS) | Owners by part of the app. It has teams for that, we have one person |
| [rustls](https://github.com/rustls/rustls/blob/main/ci-bench/README.md) | Compare counted work with `main`, and time only with many runs |
| [Rectangle](https://github.com/rxhanson/Rectangle/blob/main/.github/workflows/build.yml) | A pull request builds with a token that only reads and with no signature |
