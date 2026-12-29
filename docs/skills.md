# Let your AI agent help with Muỗi

[Muỗi](https://github.com/louishuyng/muoi) is a keyboard launcher for macOS. If you use Claude Code or Codex, you can give it three skills: one answers your questions about Muỗi, one writes functions, and one writes extensions. You need the app, not its source code.

A skill is a page of instructions that your agent follows with the rights you give it. Read these before you install them: [muoi-guide](../plugins/muoi/skills/muoi-guide/SKILL.md), [muoi-function](../plugins/muoi/skills/muoi-function/SKILL.md) and [muoi-extension](../plugins/muoi/skills/muoi-extension/SKILL.md). They contain no program.

![Example result: type Say Hello in Muỗi to find the function your agent helped you write.](media/steps/function-find.webp)

## Install

In Claude Code, run this in a terminal:

```sh
claude plugin marketplace add louishuyng/muoi
claude plugin install muoi@muoi
```

In Codex:

```sh
codex plugin marketplace add louishuyng/muoi
codex plugin add muoi@muoi
```

Each agent keeps a copy of Muỗi's repository, about 100 MB in Claude Code and 135 MB in Codex. For less than 1 MB, add `--sparse .claude-plugin plugins` to the first line in Claude Code, or `--sparse .claude-plugin --sparse plugins` in Codex.

Then start a new session. The skills work in every folder, and your agent picks the right one from what you ask.

## Use Muỗi

Ask how to do something, or why something does not work:

> How do I change the shortcut that opens Muỗi?

> Why does Muỗi not find a file on my desktop?

> What does Muỗi store on my Mac?

Your agent looks up which version you have and reads the docs of that version on GitHub. It tells you what to press. It does not change your settings.

## Make a function

A function is one script that you run from Muỗi by its name. It can ask you for up to three answers, and Muỗi shows what it prints. Say what it should do:

> Make me a Muỗi function that approves a pull request. Ask me for its number.

> I have this script for Raycast. Bring it to Muỗi.

Your agent writes it in `~/.config/muoi/functions`. It never tries the part that deletes, sends or approves: it only prints that command, and tells you so. Then you open Muỗi and type the name. Muỗi says which file it is and asks before it runs. Press <kbd>⌘E</kbd> there to read it in your text editor, then open it again and answer yourself.

Functions need Muỗi 1.1.0 or newer. Your agent checks which one you have and tells you. [Write a function](functions.md) has all the details.

## Make an extension

An extension shows your own list, page or form in Muỗi. Say what you want to find, and what <kbd>↵</kbd> should do:

> Make a Muỗi extension that lists my timers. ↵ stops the selected one.

Your agent writes it in `~/.config/muoi/extensions` and tries it with made-up data. Then you open Muỗi and type its name. Muỗi shows the command and asks before it runs. Read it, and answer yourself.

## Send it to the store

The [extension store](../extensions/README.md) is part of Muỗi's repository. An extension gets in as a pull request from your own GitHub account:

> Send my timers extension to the Muỗi store.

Your agent makes a copy of the repository on your account, moves the extension in, and runs the check of the store. It asks you before it makes that copy, before it pushes, and before it opens the pull request, because all three are public. When the reviewer asks for a change, tell your agent, and it helps you answer.

You need a GitHub account, and [Blood](https://blood-lang.org) for the check. Your agent asks before it installs Blood. You also draw the icon and try the extension yourself. [Publish an extension](publish-an-extension.md) has all the rules.

## Update

| | Run in a terminal |
|---|---|
| Claude Code | `claude plugin marketplace update muoi`, then `claude plugin update muoi@muoi` |
| Codex | `codex plugin marketplace upgrade muoi` |

## Remove

| | Run in a terminal |
|---|---|
| Claude Code | `claude plugin uninstall muoi@muoi`, then `claude plugin marketplace remove muoi` |
| Codex | `codex plugin remove muoi@muoi`, then `codex plugin marketplace remove muoi` |

What you made stays in `~/.config/muoi/functions` and `~/.config/muoi/extensions`.
