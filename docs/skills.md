# Let your AI agent help with LX1

[LX1](https://github.com/louishuyng/LX1) is a keyboard launcher for macOS. If you use Claude Code or Codex, you can give it three skills: one answers your questions about LX1, one writes functions, and one writes extensions. You need the app, not its source code.

A skill is a page of instructions that your agent follows with the rights you give it. Read these before you install them: [lx1-guide](../plugins/lx1/skills/lx1-guide/SKILL.md), [lx1-function](../plugins/lx1/skills/lx1-function/SKILL.md) and [lx1-extension](../plugins/lx1/skills/lx1-extension/SKILL.md). They contain no program.

![Example result: type Say Hello in LX1 to find the function your agent helped you write.](media/steps/function-find.webp)

## Install

In Claude Code, run this in a terminal:

```sh
claude plugin marketplace add louishuyng/LX1
claude plugin install lx1@lx1
```

In Codex:

```sh
codex plugin marketplace add louishuyng/LX1
codex plugin add lx1@lx1
```

Each agent keeps a copy of LX1's repository, about 100 MB in Claude Code and 135 MB in Codex. For less than 1 MB, add `--sparse .claude-plugin plugins` to the first line in Claude Code, or `--sparse .claude-plugin --sparse plugins` in Codex.

Then start a new session. The skills work in every folder, and your agent picks the right one from what you ask.

## Use LX1

Ask how to do something, or why something does not work:

> How do I change the shortcut that opens LX1?

> Why does LX1 not find a file on my desktop?

> What does LX1 store on my Mac?

Your agent looks up which version you have and reads the docs of that version on GitHub. It tells you what to press. It does not change your settings.

## Make a function

A function is one script that you run from LX1 by its name. It can ask you for up to three answers, and LX1 shows what it prints. Say what it should do:

> Make me an LX1 function that approves a pull request. Ask me for its number.

> I have this script for Raycast. Bring it to LX1.

Your agent writes it in `~/.config/lx1/functions`. It never tries the part that deletes, sends or approves: it only prints that command, and tells you so. Then you open LX1 and type the name. LX1 says which file it is and asks before it runs. Press <kbd>⌘E</kbd> there to read it in your text editor, then open it again and answer yourself.

[Write a function](functions.md) has all the details.

## Make an extension

An extension shows your own list, page or form in LX1. Say what you want to find, and what <kbd>↵</kbd> should do:

> Make an LX1 extension that lists my timers. ↵ stops the selected one.

Your agent writes it in `~/.config/lx1/extensions` and tries it with made-up data. Then you open LX1 and type its name. LX1 shows the command and asks before it runs. Read it, and answer yourself.

## Send it to the store

The [extension store](../extensions/README.md) is part of LX1's repository. An extension gets in as a pull request from your own GitHub account:

> Send my timers extension to the LX1 store.

Your agent makes a copy of the repository on your account, moves the extension in, and runs the check of the store. It asks you before it makes that copy, before it pushes, and before it opens the pull request, because all three are public. When the reviewer asks for a change, tell your agent, and it helps you answer.

You need a GitHub account, and [Blood](https://blood-lang.org) for the check. Your agent asks before it installs Blood. You also draw the icon and try the extension yourself. [Publish an extension](publish-an-extension.md) has all the rules.

## Update

| | Run in a terminal |
|---|---|
| Claude Code | `claude plugin marketplace update lx1`, then `claude plugin update lx1@lx1` |
| Codex | `codex plugin marketplace upgrade lx1` |

## Remove

| | Run in a terminal |
|---|---|
| Claude Code | `claude plugin uninstall lx1@lx1`, then `claude plugin marketplace remove lx1` |
| Codex | `codex plugin remove lx1@lx1`, then `codex plugin marketplace remove lx1` |

What you made stays in `~/.config/lx1/functions` and `~/.config/lx1/extensions`.
