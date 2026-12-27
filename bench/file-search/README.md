# The File Search Benchmark

It runs the same index and search that Muỗi ships: `index.blood`, `find.blood` and `watch.blood` are exact copies, because Blood reads no links, `plain.blood` is a copy without its tests, `sift.blood` and `paths.blood` are what the *files* page needs, and `marks.blood` is the part of `src/panel/rank.blood` that the search calls. Copy them again after you change the app.

## Run it

Needs Blood 0.0.22, and `fd` and `fzf` from Homebrew in `/opt/homebrew/bin`. `DIR` must not exist yet: `make` creates it and refuses a folder that is there. Give its real path, `/private/var/…` and not `/var/…`, because macOS reports changes under the real one. The million files take about 4 minutes to make.

```sh
blood build --release -o bench
./bench make  DIR 100000            # the made-up files, same names for the same seed (20251225)
fd -uu . DIR > LIST                 # the ready list that fzf gets
./bench ours  DIR 100000 20         # first read, index size, every key of 48 searches × 20, quality
./bench keys  DIR 10                # each single time, as CSV
./bench ways  DIR 100000 5          # other ways to search the same index
./bench live  DIR 50 60             # 50 changes of each kind, then 60 s of waiting
./bench live  DIR 0 60              # memory and waiting, with nothing else in the process
./bench tools DIR 100000 3 48 LIST  # fd, fzf, fd | fzf × 3 rounds, find × 48 runs
./bench home  FOLDER 5              # a real folder: counts and times, never a name
```

For a million files the last run used `tools DIR 1000000 1 5 LIST`: one round, and 5 runs of find, because one takes a minute. `make` writes files, `live` creates, renames and removes its own files in `DIR`, and the rest only read.

`home` leaves out Library, Desktop, Documents, Downloads, Pictures, Music and Movies, so macOS has nothing to ask.

## What the numbers are

- **A key** is the search for the 200 best files and reading the dates of those that could still be among the 20 shown. It leaves out drawing and the wait of up to 2 ms before the panel looks for the answer.
- **First read** runs at low priority, as in the app. `scan_ms` is the plain read, and `all_read_ms` goes through the thread that also watches for changes, which is what the app does.
- **Quality** counts where the wanted file stands. Near-names are there on purpose, and so are thousands of random names. Some of those match the typed words just as well, so 48 of 48 is not expected.
- **fd** gets the words joined by `.*`. **fzf** gets `--scheme=path --filter`. Each search is a new process that also reads the list. It reads the ready list as its input, or what fd writes through a pipe, and the bench sets up both itself. The runs in `results` used `/bin/sh` for that. fzf open in a terminal keeps its list in memory and would answer faster. That is not measured.
- **p99 of fewer than 100 runs is the slowest run.**

## The machine

Apple M3 Pro, 6 fast and 6 slow cores, 36 GB, macOS 26.6.2 (25G83), APFS, on power. Measured on 26 December 2026 with version 1.0.0, in one session, except the two `home` files, which are from 25 December and the search of that day. The Mac was in use, with a load of 13 to 14 when the first runs began. It went between 6 and 27 while fd, fzf and find ran, and a part of that is their own work. Endpoint security software runs on it and may slow every tool that opens folders. The disk cache was warm. A run right after a restart is not measured.

On 25 December the load was 4 to 7 and every tool was faster: a key took 0.9 ms in the middle, fzf 693 ms and fd 1,025 ms. The search changed since then, so both versions ran in turns on 26 December. They took 1.2 and 1.5 ms, and 1.4 and 1.4 ms, so most of the difference is the busy Mac.

## Results

In [`results`](results): `muoi-*.txt`, `keys-*.csv`, `ways-*.csv`, `live-*.csv`, `memory-*.csv`, `tools-*.csv`, `repeats-1m.txt`, `home-counts.txt`, and `contents-home.txt`, which is ripgrep 16.0.0 looking for a word that is nowhere, three times. The first read of a million files took 24.8 s once and 3.4 to 4.1 s in three later runs, and we did not find out why. `memory-1m.csv` is the second run: the first, `memory-1m-after-live.csv`, came right after `live` and was still busy. `CORPUS` stands for the folder of the made-up files.
