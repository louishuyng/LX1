# Publish an extension

The store of Muỗi is the folder [extensions](../extensions) of this repository. You send yours as a pull request. A person reads it, and a merge puts it in the store.

First read [Write an extension](extensions.md), which says what a program can show.

![The Extensions list shows three published examples: Blood Rush, Homebrew and Ports.](media/steps/extension-find.webp)

## From zero to accepted

1. Fork the repository, clone your fork, and install [Blood](https://blood-lang.org) with `make toolchain`. The check is written in it.
2. Run `make extension id=my-tool`. It copies `extensions/_template` to `extensions/my-tool`.
3. Write your program, and fill in `muoi.json`, `README.md` and `CHANGELOG.md`.
4. Run `make try id=my-tool`, open Muỗi and type the name. The folder is linked, so a change shows the next time you open it. Muỗi asks again after each change.
5. Draw `icon.png`.
6. Save one to three screens in `shots/`. See [Shots](#shots).
7. Run `make check-extension id=my-tool` until it says that the extension is ready. If GitHub has a copy of `main` newer than yours, update first.
8. Open a pull request that changes only your folder. Add `?expand=1&template=extension.md` to the address of the page, and answer the three questions: what it does, what it touches, and how you tried it.
9. Attach a short video to the pull request. Show one task and its result using made-up data. Include the extension ID, version and a sentence describing the action. Keep the video out of the extension folder and leave `muoi.json` unchanged for the video.

Every store entry needs a video as well as the screens in `shots/`. A maintainer checks the clip against the submitted version and adds it to the matching example guide in a separate site change. The store uses that guide’s clip, caption and posters for phones and larger screens. The screens remain below it even when the video cannot play.

A first answer usually takes up to two weeks, because one person reads them all.

## Files

![An example for shots/: a page with a process name and ID, using sample data.](media/steps/extension-page.webp)

```text
extensions/my-tool/
  muoi.json       name, version, command
  main.rb         your program
  icon.png        512 × 512
  README.md
  CHANGELOG.md
  shots/1.json    one made-up screen
```

```json
{
  "muoi": 1,
  "id": "my-tool",
  "title": "My Tool",
  "about": "Say in one plain sentence what this does for the person who opens it.",
  "run": ["/usr/bin/ruby", "main.rb"],
  "version": "1.0",
  "author": "your-github-name",
  "license": "MIT",
  "category": "more",
  "words": ["other", "names"],
  "uses": [],
  "from": "1.0"
}
```

## Rules

`make check-extension` checks all of these but `only`, and does not compare `id` and `version` with the store. GitHub checks them all. Each line it prints starts with the name of the rule.

| Rule | What it asks |
|---|---|
| `id` | 2 to 32 of `a-z`, `0-9` and `-`. The name of the folder. Not the id of somebody else's extension |
| `title` | 2 to 30 characters. Starts with a capital letter. Without “Muỗi” or “extension” |
| `about` | 40 to 120 characters on one line, with a period at the end |
| `version` | Like `1.2`. Higher than the one in the store when any file changed |
| `author` | Your GitHub name |
| `license` | `MIT` |
| `category` | One of `developer`, `system`, `writing`, `web`, `fun`, `more` |
| `words` | Up to 8 more words to find it by, 2 to 20 characters each |
| `uses` | What it touches: `network` when it goes online, `files` when it reads the user's files, `programs` when it runs other programs. `[]` when none |
| `from` | The oldest version of Muỗi it runs in. Not newer than the newest one |
| `run` | Starts with `/bin/sh`, `/bin/zsh`, `/usr/bin/ruby`, `/usr/bin/perl`, `/usr/bin/osascript` or `/usr/bin/python3` and then a script in the folder, or is a script in the folder itself, as `./my-tool` |
| `files` | Up to 100 files and 1 MB together. No links, hidden files, archives or compiled programs |
| `secrets` | Nothing that looks like a private key or a token |
| `icon` | `icon.png`, a PNG of 512 × 512, up to 200 KB. It has to be clear on a light and on a dark theme |
| `readme` | `README.md`, 200 to 5,000 characters |
| `changelog` | `CHANGELOG.md` with a heading `## <version>` for this version, and text under it |
| `shots` | 1 to 3 files, each one line that Muỗi can show |
| `starts` | The first screen comes within 5 seconds of `{"on":"open"}`. Not checked when `uses` has `programs` or `network` |
| `only` | The pull request changes one folder in `extensions/`, and nothing else |

`/usr/bin/python3` needs Apple's Command Line Tools. A Mac without them asks to install them, so your README has to name them. Ruby, Perl and the shells come with macOS.

What your program saves goes in the folder that `MUOI_DATA` names, never in its own folder.

### Shots

A shot is the line of JSON that your program would send. Muỗi draws it in the theme of the person who looks, so you make no picture. Use made-up data: a line copied from your Mac may hold your name, your folders or your work.

```json
{
  "show": "list",
  "title": "words",
  "items": [
    {
      "id": "hello",
      "title": "hello",
      "note": "What you say when you meet someone."
    }
  ],
  "actions": [{ "id": "read", "title": "read" }]
}
```

## What the reviewer looks at

![Check the command and folder shown at first run against the submitted files.](media/steps/extension-hello-trust.webp)

1. The code does what `about` says, and nothing more.
2. `uses` names everything it touches. Muỗi shows `uses` before the install but cannot enforce it.
3. It sends no statistics, reads no passwords, keychain or secret files, downloads no code to run, and hides nothing.
4. What deletes or stops something asks first, and its action ends in `…`.
5. The words follow [Words, rows and colours](interface.md). They are in English.
6. Nothing in the store does the same already. If something does, improve that one.
7. The icon is clear on the lightest and the darkest theme.

## After the merge

1. GitHub packs every extension and signs the list with the key of the store. It does not start your program.
2. The maintainer adds a new one to the list in [extensions/README.md](../extensions/README.md).
3. Muỗi shows the extension once it reads the new list, which can take a day.

**A new version** is the same steps: raise `version`, add its part to `CHANGELOG.md`, and open a pull request. When `run` changes or `uses` gets a new word, the update waits until each person asks for it.

**A problem with yours** gets an issue that names you. After 14 days without an answer, somebody else may fix it. You stay the author.

**A dangerous extension** is stopped at once: Muỗi no longer runs it, and says why.
