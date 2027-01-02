# Publish an extension

The store of LX1 is the folder [extensions](../extensions) of this repository. You send yours as a pull request. A person reads it, and a merge puts it in the store.

First read [Write an extension](extensions.md), which says what a program can show.

![The Extensions list shows three published examples: Blood Rush, Homebrew and Ports.](media/steps/extension-find.webp)

## From zero to accepted

1. Fork the repository, clone your fork, and install [Blood](https://blood-lang.org) with `make toolchain`. The check is written in it.
2. Run `make extension id=my-tool`. It copies `extensions/_template` to `extensions/my-tool`.
3. Write your program, and fill in `lx1.json`, `README.md` and `CHANGELOG.md`.
4. Run `make try id=my-tool`, open LX1 and type the name. The folder is linked, so a change shows the next time you open it. LX1 asks again after each change.
5. Draw `icon.png`.
6. Save your screens in `shots/`, and say in `features` what people get. See [A good listing](#a-good-listing).
7. Run `make check-extension id=my-tool` until it says that the extension is ready. If GitHub has a copy of `main` newer than yours, update first.
8. Open a pull request that changes only your folder. Add `?expand=1&template=extension.md` to the address of the page, and answer the three questions: what it does, what it touches, and how you tried it.
9. Attach a short video to the pull request. Show one task and its result using made-up data. Include the extension ID, version and a sentence describing the action. Keep the video out of the extension folder and leave `lx1.json` unchanged for the video.

Every store entry needs a video as well as the screens in `shots/`. A maintainer checks the clip against the submitted version and adds it in a separate site change: to the example guide of the extension if there is one, otherwise under its ID. The store then shows it with its caption and with posters for phones and larger screens. The screens remain below it even when the video cannot play.

A first answer usually takes up to two weeks, because one person reads them all.

## Files

![An example for shots/: a page with a process name and ID, using sample data.](media/steps/extension-page.webp)

```text
extensions/my-tool/
  lx1.json       name, version, command
  main.rb         your program
  icon.png        512 × 512
  README.md
  CHANGELOG.md
  shots/1.json    a made-up screen, up to 6 of them
```

```json
{
  "lx1": 1,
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
  "from": "1.6.0",
  "features": [
    "Find a word by its first letters.",
    "Read what it means, with an example.",
    "Copy it without leaving the keyboard."
  ]
}
```

Everything else is asked for. `features` may be left out.

## Rules

`make check-extension` checks all of these but `only`, and does not compare `id` and `version` with the store. GitHub checks them all. Each line it prints starts with the name of the rule.

| Rule | What it asks |
|---|---|
| `id` | 2 to 32 of `a-z`, `0-9` and `-`. The name of the folder. Not the id of somebody else's extension |
| `title` | 2 to 30 characters. Starts with a capital letter. Without “LX1” or “extension” |
| `about` | 40 to 120 characters on one line, with a period at the end |
| `version` | Like `1.2`. Higher than the one in the store when any file changed |
| `author` | Your GitHub name |
| `license` | `MIT` |
| `category` | One of `developer`, `system`, `writing`, `web`, `fun`, `more` |
| `words` | Up to 8 more words to find it by, 2 to 20 characters each |
| `uses` | What it touches: `network` when it goes online, `files` when it reads the user's files, `programs` when it runs other programs. `[]` when none |
| `from` | The oldest version of LX1 it runs in, `1.6.0` or later. Not newer than the newest one |
| `features` | Nothing, or 3 to 5 lines of 10 to 80 characters, each with a period at the end |
| `run` | Starts with `/bin/sh`, `/bin/zsh`, `/usr/bin/ruby`, `/usr/bin/perl`, `/usr/bin/osascript` or `/usr/bin/python3` and then a script in the folder, or is a script in the folder itself, as `./my-tool` |
| `files` | Up to 100 files and 1 MB together. No links, hidden files, archives or compiled programs |
| `secrets` | Nothing that looks like a private key or a token |
| `icon` | `icon.png`, a PNG of 512 × 512, up to 200 KB. It has to be clear on a light and on a dark theme |
| `readme` | `README.md`, 200 to 5,000 characters |
| `changelog` | `CHANGELOG.md` with a heading `## <version>` for this version, and text under it |
| `shots` | 1 to 6 files, each one line that LX1 can show. Send at least 3 when your extension has that many screens |
| `starts` | The first screen comes within 5 seconds of `{"on":"open"}`. Not checked when `uses` has `programs` or `network` |
| `only` | The pull request changes one folder in `extensions/`, and nothing else |

If a setting has `"kind":"secret"`, declare `"network"` in `uses`. Put `Token destination: https://api.example.com` on a separate README line with the actual receiving HTTPS host, without a path, credentials, port or query. This disclosure is not a network restriction. Leave secret values, defaults and options out of the manifest and all shots.

`/usr/bin/python3` needs Apple's Command Line Tools. A Mac without them asks to install them, so your README has to name them. Ruby, Perl and the shells come with macOS.

What your program saves goes in the folder that `LX1_DATA` names, never in its own folder.

### A good listing

People decide from one page in the store, in LX1 and on the web. From the top it shows your icon, `title`, `about`, the shots, `features`, the actions in your shots, what is new, `uses` and your README. Without `features`, that part is not there at all.

1. **Say what people get.** Each line of `features` is one thing they can do, and starts with a verb: *Stop a program by its port.* Leave out how it works, which language it is in, and words such as *fast* or *simple*.
2. **Do not say a thing twice.** `about` says what the extension is for. `features` say what it does. The README says how to use it, what it needs and what it leaves out.
3. **Show at least three screens,** in the order that people meet them: the first screen, one item open, and what came of it. Call them `1.json`, `2.json` and `3.json`. The first one is the picture that everybody sees.
4. **Fill them.** A list has five rows or more, with notes as long as real ones. A page has its text and its facts. An empty screen, a question or an error is no picture of your extension.
5. **Give each screen its own title.** The store writes it under the picture. Two screens called *results* tell nobody which is which.
6. **Name the actions.** The store lists them from your shots as *Commands and actions*. *Copy the address* says more than *Copy*.
7. **Write `words` that people type,** such as the name of the tool, and not what `title` says already. The store finds your extension by them, and shows it beside those that share one.

### Shots

A shot is the line of JSON that your program would send. LX1 draws it in the theme of the person who looks, so you make no picture. Use made-up data: a line copied from your Mac may hold your name, your folders or your work.

Keep the plain title, icon, text and facts in the shot. Put [marks and row details](extensions.md#a-list) inline, without files or later `draw` messages. For [code warnings](extensions.md#a-page), put the exact label, one space and the detail immediately before the block. LX1 can show the plain version when a field is invalid, but `make check-extension` reports the field. Fix it and check the shot again.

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
2. `uses` names everything it touches. LX1 shows `uses` before the install but cannot enforce it.
3. It sends no statistics, reads no passwords, keychain or secret files, downloads no code to run, and hides nothing.
4. What deletes or stops something asks first, and its action ends in `…`.
5. The words follow [Words, rows and colours](interface.md). They are in English.
6. Nothing in the store does the same already. If something does, improve that one.
7. The icon is clear on the lightest and the darkest theme.
8. The page in the store follows [A good listing](#a-good-listing).

## After the merge

1. GitHub packs every extension and signs the list with the key of the store. It does not start your program.
2. The maintainer adds a new one to the list in [extensions/README.md](../extensions/README.md).
3. LX1 shows the extension once it reads the new list, which can take a day.

**A new version** is the same steps: raise `version`, add its part to `CHANGELOG.md`, and open a pull request. When `run` changes or `uses` gets a new word, the update waits until each person asks for it.

**A problem with yours** gets an issue that names you. After 14 days without an answer, somebody else may fix it. You stay the author.

**A dangerous extension** is stopped at once: LX1 no longer runs it, and says why.
