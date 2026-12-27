# Security

This page is for people who found a security problem in Muỗi, and for people who want to know what protects them before they install it.

## Report a problem

Send a [private report on GitHub](https://github.com/louishuyng/muoi/security/advisories/new). Only you and the maintainer can read it. Please do not open a public issue for a security problem.

Say which version you use, what someone could do with the problem, and the steps that show it. Leave out real tokens, keys and clipboard content.

One person maintains Muỗi, so there is no promised time for an answer.

## Versions that get fixes

Only the [latest release](https://github.com/louishuyng/muoi/releases/latest) gets fixes. Muỗi installs a new version on its own unless you turned that off in settings.

## Blood is young

Muỗi is written in [Blood](https://blood-lang.org), which is pre-alpha. Its [security policy](https://github.com/anomalyco/blood/blob/dev/.github/SECURITY.md) says that its cryptography is not audited and that its memory checks have gaps. This is what Muỗi uses Blood's cryptography for, and what else stands behind it:

| What | What Blood checks | Does macOS check it too? |
|---|---|---|
| An update of Muỗi | The Ed25519 signature of the release file, and the SHA-256 of the download | Yes. `codesign` checks that Apple's Developer ID of the maker signed the app, and Gatekeeper has to accept it. Both happen again right before the new app takes its place |
| An extension from the store | The Ed25519 signature of the list, and the SHA-256 of the zip and of its files | No. Besides Blood there is only HTTPS to GitHub, through the `curl` of macOS |
| Your yes to an extension or a function | The SHA-256 of its files, taken again before each start | No |
| Signing in to ChatGPT | SHA-256 for the sign-in request, and comparing the answer with it | macOS checks the signature that says who signed in |

Tokens and API keys are in the macOS Keychain. HTTPS goes through the `curl` of macOS and not through Blood.

## What Muỗi trusts

- **The programs of macOS**, such as `curl`, `codesign` and `open`. Muỗi starts them by their full path and passes each argument on its own, never through a shell.
- **Extensions and functions you said yes to.** They run as you: they can read your files and go online. They do not get the permissions of Muỗi, such as Accessibility. A person reads each extension before it is in the store, and can miss something.
- **Itself, with your keys, if you say so.** With "fill in while you type" on, Muỗi receives every key you press outside password fields and the apps you exclude. It only listens and cannot hold a key back. The code that does this is one file, so that you can read it.
- **Your account on this Mac.** A program that already runs as you can read what Muỗi stores in files. The clipboard history is not encrypted.

[Privacy](docs/privacy.md) lists what Muỗi reads, sends and stores.
