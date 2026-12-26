---
name: muoi-guide
description: Answer questions about using Muỗi (Muoi), the keyboard launcher for macOS, from the docs of the version that is installed. Use when someone asks how to do something in Muỗi, which key or setting to use, why something does not show or work, what Muỗi reads, stores or sends, or what a version brought. Not for writing a function or an extension.
license: MIT
---

# Help someone use Muỗi

Answer from Muỗi's own docs, never from memory. Muỗi is young and changes often.

## 1. Find the version

```sh
for app in /Applications/Muoi.app "$HOME/Applications/Muoi.app"; do
  [ -d "$app" ] && defaults read "$app/Contents/Info" CFBundleShortVersionString
done
```

Nothing printed means that Muỗi is somewhere else or not installed. Ask which. Two different versions: ask which one they open. The README says how to install it.

## 2. Read the docs of that version

Each release is a tag, so its docs match the app. For version `1.0.0`:

```sh
curl -fsSL https://raw.githubusercontent.com/louishuyng/muoi/v1.0.0/README.md
```

Read the file itself, because a summary of the page drops keys and limits. If the tag is not there, read `main` and say that it may describe a newer version.

If your sandbox has no network, ask the user to allow this one `curl`. If you still cannot read the docs, stop and say so. Do not answer from memory.

| The question is about | Read |
|---|---|
| What Muỗi can do, its keys, the first start, a comparison with Raycast | `README.md`, then `docs/privacy.md`, which names more of the settings |
| What it reads, stores or sends, which files it finds, permissions, how to delete everything | `docs/privacy.md` |
| What a version brought | `CHANGELOG.md` |
| What an extension may do, its limits, why Muỗi asks again | `docs/extensions.md` |
| What a function is, its results and keys, why one does not run | `docs/functions.md`. A version without this page has no functions |
| What is planned | `docs/roadmap.md` on `main` |
| Which other pages there are | `docs/README.md` |

## 3. Answer

- Give the keys to press, in order, with the words that stand on screen. Keep it short.
- Name the page your answer comes from.
- When the docs do not say it, or do not name the setting, tell the user so. You may look in `src/` at the same tag, where `docs/architecture.md` says which file does what. Then say that the answer comes from the code.
- When only a newer version can do it, check `CHANGELOG.md` on `main`, name that version, and say how to update.
- When it looks like a bug, offer to write an issue for https://github.com/louishuyng/muoi/issues. The user sends it.

## Never

- Change anything for the user: no `defaults write`, no edits in `~/.config/muoi`, no keys pressed in the app. The page on privacy has commands that delete. Show them, and let the user run them.
- Read the user's clipboard history, notes, quick links, Keychain or Muỗi's saved settings to find an answer. Ask what they see instead.
