# 6. A feature stands alone, and the panel knows only its door

- **Status:** accepted by Louis on 2027-01-01 for all features in 1.6.0.
- **Scope:** the folders of `src/` that hold a feature. What people see, saved ids and files on disk do not change.

## Context

A small change costs an agent minutes and gigabytes. The compiler is not the reason, and the size of the namespace is not either. Measured on v1.5.1 with an M-series Mac of 12 cores, while other builds ran:

| After one edit | Time | CPU | Memory |
|---|--:|--:|--:|
| Check the types, edit inside a function of Monitor | 0.7 s | 0.5 s | 160 MB |
| Check the types, one more field in `State` | 31 s | 39 s | 1.6 GB |
| Run one test that does not touch `State` | 5.7 s | 7 s | 0.6 GB |
| Run one test that draws the panel | 16 s | 28 s | 1.7 GB |

Blood checks and hashes each function by what it can reach. So the cost of a change is the amount of code that can reach it, and `State` is how everything reaches everything: about 1,450 of 3,240 functions take it. From Monitor, 706 of 1,172 tests are in reach, although only 5 are its own. One more field in `State` gives 798 tests other code.

At run time all features share one process, so macOS can only say what LX1 takes, not which feature took it. Some features have a limit of their own, such as 8 MB for Storage and 4 MB for undo in Notes. Most have none.

## Decision

Each feature gets its own namespace, state, messages and door. It no longer takes `State`.

```mermaid
flowchart LR
  subgraph Before
    P1[panel] <--> S1[(State)]
    N1[notes] <--> S1
    M1[monitor] <--> S1
    G1[storage] <--> S1
  end
  subgraph After
    P2[panel<br/>holds State] -->|door| N2[notes<br/>own state]
    P2 -->|door| M2[monitor<br/>own state]
    P2 -->|door| G2[storage<br/>own state]
  end
```

*The door limits access to state. It does not cut transitive calls from panel tests.*

1. **A namespace for each feature,** such as `muoi.monitor` for `src/monitor/`. It stays in the same package, as `muoi.store_tool` does today, so no file moves. Blood allows reads of private fields inside the package. Only the home namespace can write them.
2. **Its own state.** `State` keeps one field for each feature, and only the feature reads what is inside.
3. **A door of six functions:** `on` takes a message, `rows` and `draw` show the feature, `run` does its work in the main loop, `leave` lets go, and `held` says how many bytes it holds.
4. **The panel lends and the feature asks.** A door gets `Around`, which can only be read: the query, the selected row, the look, the choices and the time. It returns `Wish` values, such as *close*, *sound* or *free these pictures*. The panel carries them out.
5. **The panel may know** the type of the state, the messages and the door. Nothing else. `tools/layers.blood` stops `State` in a folder that has moved, so the rule grows with each step.

### What crosses the door

These are roles, not a trait. Omit unused roles. A calculator needs no window or sampler. Keep the message, worker and drawing inputs specific to the feature. Pass borrowed fields rather than cloning a catalogue for each key. Pass time only to work that needs it.

- **Call a door only for an open feature or a request for its rows.** Leave the outgoing session once, while it is still open. A floating window or a worker finishing a requested job owns its own lifetime. The loop drains pending replies and releases resources without reopening a closed screen. Never broadcast leave on every navigation.
- **Panel** owns routing, selection, focus, footer and window geometry. It builds a read-only `Around` from sibling fields. A feature can request a redraw or new rows with a `Wish`. The panel decides how to keep the selection. Only the main loop performs platform work.
- **Notes** shares one shelf between the page and floating window. Leave one surface at a time. Keep failed saves until retry, not in a window. Count the shelf once. See [run_notes](../../src/notes/notes_run.blood).
- **Storage** owns its wire and scan generation. A scan goes on in the background after the page is left. Stopping it, a new scan, a fault or turning Storage off asks the worker to stop. Drain replies without applying stale tiles. Measure retained worker data after acknowledgement as well as the page at leave. See [run_disk](../../src/panel/storage_host.blood).
- **Extensions** owns program sessions, serials and pictures. A store download can outlive the list. Route replies by session and return image releases to the panel. In the Extensions move, guard leave by the open session, not the view name. [close_extension](../../src/panel/extensions_host.blood#L51) already returns immediately with no session. When open it queues Leave, which [the worker](../../src/extensions/ext_run.blood#L221) uses to forget the program. Keep draining replies. [hear_extension](../../src/panel/extensions_host.blood#L168) drops program replies with no open session or the wrong serial. A new session increments the serial. Catalogue scans are independent: Found still refreshes search and Settings.
- **Settings** edits shared choices by typed requests, not by borrowing each feature. It owns its navigation and capture state. **Start** owns setup progress and uses the same choice and permission requests. Neither owns the services that apply those requests. Both have separate window lifetimes.

Monitor keeps its sampler, pending scan and history together. The panel reads display metadata for the footer, and the loop reads the next deadline. Tests of the whole window belong in the panel, not inside the feature.

### Daily checks and release checks

`blood test --list --all-reaching src/monitor/*.blood` found 708 tests on the first pilot. Of those, 564 can reach `rows` alone. The panel already calls it only in Monitor, outside slash search. Blood includes branches that a test can never take. Removing those branches or stubbing the panel would change the thing under test.

The original `check-feature` heuristic picked 40 tests for this tree: 4 local, 3 more direct and 33 screen contracts. It measures proximity, not coverage. On the first trace it skipped 10 of the 21 tests that entered Monitor. Use it only while editing unmoved folders. Before every handoff run `make check-feature` without an id. Run `make check` on the combined candidate and in CI.

For Monitor, `tools/door_trace.py` instruments a copy, never the app. It runs the static set three times with 4, 2 and 4 jobs. It records the six doors and the row renderer called directly by the icon contract. The probes in Notes, Settings, Storage and Extensions are comparisons, not complete doors.

Keep Monitor's own tests, all tests that entered it, any test whose entries varied and any unreviewed process test. A missing or stale profile uses static reach. The pilot accepts only simple value and comparison changes in a named set of function bodies. New tests, signatures, constants, types, constructors, shared helpers and panel changes invalidate the record. A fresh profile needs a fresh review of child launches.

The same 21 tests entered Monitor in all three recordings. No test changed its set of entries. None of the 34 process tests launched LX1. The pilot reviewed those launch sites. A fresh profile keeps unreviewed process tests. The table compares uncached test runs on the same instrumented source, before adding the sampler test. The compiler and its children contribute to peak memory.

| Selection | Jobs | Passed | Wall time | Peak |
|---|---:|---:|---:|---:|
| Static reach | 2 | 708 | 117.40 s | 5,469 MiB |
| Static reach | 4 | 708 | 65.49 s | 5,462 MiB |
| Entries plus 4 local tests | 4 | 25 | 45.58 s | 3,115 MiB |

All 14 planted Monitor faults failed a test in both lists. Each witness passed on unchanged code. We ran the shared witnesses, not the entire static list per fault. The faults covered thresholds, status, filtering, sorting, the sampler, leaving, payload accounting and icon layout. The sampler test is new. The original 708 did not enter `run`.

This is a fast daily check with a measured catch rate, not a proof. Three runs cannot rule out a fourth path. Never use the profile to skip a test in `make check` on the combined candidate or in CI. Do not expand the pilot if the daily check misses a fault that the full set catches.

### A limit for each feature

Three places count, and a feature that moves only fills them in:

| What | Who counts | Limit | Checked by |
|---|---|---|---|
| Bytes a feature owns in the panel | `held` of the feature | `owned_in` in [limits](../../src/panel/limits.blood) while someone uses it | The main loop, after each turn of the open feature |
| Bytes and CPU of a worker | [WorkCost](../../src/system/work.blood), by the worker itself in every loop | `most_bytes`, and `rest` after leaving | The worker, which then drops its data and ends the job |
| CPU of each worker while LX1 is hidden | macOS, by the name that `main` gives the thread | [workers.txt](../../bench/workers.txt) | `make rest`, on the real app |
| Bytes open and left, heap and the opening frame | The [headless trial](../../tools/rest-features.blood) | [features.txt](../../bench/features.txt) | `make rest` |

A feature without a worker uses no CPU while hidden, because the main loop calls its door only when it is open. Monitor, Calculator and Translate are such features. macOS translates for Translate, and that work is not counted here. Helper threads and the main loop count as `shared` in the worker trial. A helper that matters gives its CPU to the worker with `goes_on` and a mark of its own.

The opening frame is CPU time of the main thread, because the wall clock also counts what else the Mac does. The trial prints the wall clock beside it, without a limit. A hidden worker may take 0.1% of one core, and `shared` 0.5%.

`missing` in features.txt means that a feature has not moved yet. It is not zero, and none may be left when the last wave is in.

**No normal use reaches a limit.** Each feature has one test with the largest data that a person can bring: the longest text, the full history, the widest window. Translate got 16 MiB for that reason, because undo keeps 400 steps and each can replace one text of 16 KB with another.

### What happens at a fault

`halt` ends one feature. Leaving drops what it holds, the main list shows one sentence in the footer, and the feature can be opened again. A feature that was not open says it when it opens next, and no other page does. [The tests](../../src/panel/limits_tests.blood) plant three faults: a Monitor and a Translate over their memory, a worker that takes memory for ever, and one that takes CPU for ever. After each, the launcher answers the next key.

**This does not cover a trap.** An index past the end, a failed `assert` or an overflow ends the process in Blood 0.0.22, also in a worker: a test program with the trap in a `fork` ended with code 101, and `join` never returned. No code in the app can catch it. So data from files, programs and macOS has to be read with checked access. Only a process of its own would contain a trap, as extensions and functions have today.

## Options we leave out

- **A package for each feature.** It hides the same things. It also needs 16 manifests and a list of allowed macOS calls for each. `blood check` accepts packages that need each other, so it would not even force a direction.
- **Only a namespace, with `State` as it is.** It is the quickest, and a change would still reach 706 tests.
- **A process for each feature.** macOS could then limit memory and CPU for each. Every list would cross a process on each key, and each process adds memory of its own. It stays the answer for code that LX1 did not write, such as extensions and functions.

## Consequences

- Aim for fewer than 60 tests in the daily loop. Do not discard real entries to meet the target. Report both the static and the recorded count.
- Names from `muoi` need the prefix, because Blood has no imports. `blood map` counts about 5,200 such links in 16 features, and 111 for Monitor. A script can do most of them. Diffs are large and dull.
- Passing `Around` and `Wish` is more to write than taking `State`. A new field that two features need becomes a question about the door.
- The signed executable measured 7,836,896 bytes on v1.5.1 and 7,836,880 bytes on the pilot, 16 bytes less. The pilot executable contains no Monitor trace marker. Packaging and the release budget still need the combined candidate.
- The check and the architecture serve different purposes. The namespace limits what can change. The trace estimates which tests observe it.

## Replaying the moves

Use a disposable candidate copy with packages already fetched. Set `PILOT` to the reviewed pilot checkout based on 71094ebe. Run the first command without `--write`, then read the diff. If it matches the intended changes, run the same command with `--write`. A second dry run should print no diff.

```sh
rtk python3 "$PILOT/tools/move-feature.py" all --pilot "$PILOT"
rtk blood check --all-errors muoi.main
rtk blood check --all-errors .
```

The script matches names and merges by content, not line number. The combined command stages all three moves and the three regression tests in a copy. A conflict, changed source, missing service or type error stops replay before it writes candidate source. The dry run is not a release check. It moves source, not the layer checker or measurements. Bring the checker, limits and trial hooks across separately. Keep the candidate's existing rules. For a new folder use `rtk python3 tools/move-feature.py emoji` as a draft only. Review effects, callers and borrowed fields. A prefix alone is not isolation.

R2 passed the Monitor and Calculator type checks. On R4.1 (tree 77cf3d12) the same command moves all three, adds the counting and passes both checks. A second run prints nothing. An unknown worker in `main` stops it before it writes. On R4.2 (tree 759a3186) it gives 300 source files that pass both checks. The script reads the root namespace from `src/main.blood`, so it also works once the root is `lx1`. On R3 we verified 159 candidate patch hashes, applied all three moves, got empty second diffs and passed both checks above. We shifted declarations in four files and got the same output apart from those shifts. Replay took 1.212 s for Monitor, 0.918 s for Calculator and 0.821 s for Translate, excluding compilation and review. Renaming the drawing call stopped replay without changing a file.

Calculator owns no screen or long-lived state. Translate owns its editor, layout, scheduling and service calls. The panel still coordinates permission, clipboard, service and focus lifetimes, menus and runner invalidation in [translation_host](../../src/panel/translation_host.blood). Its 31 functions taking panel state are not evidence of isolation. Review that boundary before using this split for another worker. R3 keeps both new clipboard tests in the 51 panel integration cases. Keep the existing leave proof. Translate's held count covers the edit and result, not all payload bytes.

## Remaining moves in 1.6.0

Merge the extension platform, new extensions, brand and rename first. Then replay isolation on the combined candidate. One integrator owns `src/panel/`, `src/main.blood`, shared helpers, layer rules, limits and trial fixtures. Each parallel owner edits only the named folder and supplies the integrator with call sites and typed requests. The counts below are named function signatures accepting `State` in R4.1, including helpers. They estimate review scope, not implementation time.

| Wave | Folders that can move in parallel | Shared contract to settle before the next wave |
|---|---|---|
| 0 | Monitor, Calculator, Translate, the counting | Done as a replay. Run it again on the combined tree. |
| 1 | Emoji (28) | Check one list from open to leave, including search, keys and footer. |
| 2 | Clipboard (30), Links (56), Snippets (75), Update (21) | Keep one owner for clipboard observation, paste and restore. Features send requests. |
| 3 | Notes (153), Files (58), Functions (81), Storage (185), AI (88) | One AI owner for Ask and Improve. Drain workers by session. Verify floating notes and interrupted scans. |
| 4 | Extensions and Store (292 together) | One owner for the catalogue, windows and serials. Exercise late replies and return to the opener. |
| 5 | What the panel holds itself: Suggestions, Google, Force Quit, Import, system commands, uninstall | The integrator alone. Keep search order, permissions and cancellation. |
| 6 | Settings (206) | Apply typed choices without taking over feature state. |
| 7 | Start (90) | After the new intro and Settings, reuse the choice and permission requests. |

Keep look, text, system and panel shared. Artwork never crosses the door. The R3 Store needs its own window drawn and closed in the headless trial. Do not compare it to a hidden launcher frame. Recheck the limit before release without silently raising it.

Starting entries in the same 708 tests, not totals for those features: Notes 81, Storage 48, Settings 83 and Extensions 371. Of those 371, 339 entered only `close_extension`. The remaining 32 are a projection, not a measurement after changing leave. Retain every genuine close.

Compilation was not timed separately. Blood's timing history for the 25 tests sums to 26.00 s across workers, not wall time. A smaller build might help pure feature tests, but panel contracts still need the app. Profile compile, link and execution before adding packages.

Before each handoff run the cached check without an id. On the combined candidate run the full checks, resource trials and budget. All tests in one run took more than 6 GB, so `make check-feature` runs them in groups of 350.

On R4.2 we compared the Store's opening frame on the plain candidate and with wave 0, in eight alternating pairs at a load of 13 to 20. Each run gives the p95 of 20 openings:

| CPU time | Plain R4.2 | With wave 0 |
|---|---|---|
| Median | 2.364 ms | 2.299 ms |
| Lowest to highest | 1.956 to 3.020 ms | 2.250 to 2.861 ms |
| Runs over 2.750 ms | 3 of 8 | 1 of 8 |

The mean difference was 0.049 ms less with wave 0, and single pairs differed by up to 0.54 ms. So these pairs show no cost of wave 0, and would not show one below about 0.3 ms.

**Proposal, not decided: a limit of 3.5 ms for the Store.** The limit of 2.750 ms stays until then. It dates from v1.5.1, where the Store was a page in the launcher, and now it is a large window of its own. 3.5 ms is 16% above the slowest run of either build. Twice the p95, the rule for the other rows, would give about 4.75 ms and catch a slowdown later. The brand changes the Store again, so the maintainer decides once, on the final candidate measured on a quiet Mac.
