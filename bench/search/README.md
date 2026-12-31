# The Search Cases

`cases.json` holds one made-up Mac (apps, links, notes, files, extensions) and 215 searches on it, 206 of them from version 1.0.0, each with the row that a person would expect first. The project's own tester wrote those 206. No real search, file or note was read, so they show whether the order makes sense, not how people really search.

| Set | Searches | Used for |
|---|---|---|
| `tune` | two of three | changing the order |
| `held` | every third | a check after a change, never for tuning |
| `fresh` | 36 | written after the order was done, before anyone saw a result |

## Run it

The folder must not exist yet. The tool makes it and fills it with empty files. Give its real path, `/private/tmp/…` and not `/tmp/…`.

```sh
blood build --release muoi.cases.main -o build/cases
build/cases find bench/search/cases.json /private/tmp/muoi-cases build/results.json
build/cases time bench/search/cases.json medium
```

`find` lists every search with a wrong first row, or with a row that must stay away, and writes all rows to the results file. `time` types every search letter by letter, five times, and says how long the list took: `small` is the Mac of the cases, `medium` has 250 apps, 50 links and 500 notes, `full` has 500 apps, 300 links and as many notes as Muỗi keeps, and `files` looks for 100,000 made-up files once. Drawing is not in these times, and the [file search has a benchmark of its own](../file-search/README.md) with files on the disk. `make budget` runs `medium` and `files` for every pull request.

## Results

Version 1.0.0, 26 December 2026, Apple M3 Pro, 36 GB, macOS 26.6.2, while other work ran on the Mac:

| | Middle | 95 of 100 keys | Slowest |
|---|---|---|---|
| `medium` | 0.26 ms | 0.33 ms | 0.81 ms |
| `full` | 0.97 ms | 1.45 ms | 14.1 ms |

All 206 searches of that version have the right first row.

## Add a case

```json
{"id": "short-20", "kind": "alias", "typed": "gc", "who": "Minh", "why": "his alias, and Google Chrome has the same initials",
 "first": ["link:github-code"], "top3": [], "never": [], "state": {}, "set": "tune"}
```

`first` lists every row that is right on top, and `top3` what has to stay among the first three. `never` lists rows that must not show, and `found:*` stands for everything but the two rows under the search. `state` changes the Mac for one case: `learned` (what was chosen before), `off` (features that are off), `gone` (deleted apps).
