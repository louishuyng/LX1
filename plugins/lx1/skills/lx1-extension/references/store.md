# Send an extension to LX1's store

The store is the folder `extensions/` of https://github.com/louishuyng/LX1. An extension gets in as a pull request from the user's own GitHub account, and a person reads it.

Stop and ask three times: before the fork, before the push, and before the pull request. A yes to one is not a yes to the next. All three are public.

## 1. Read the rules

They come from `main`, not from the installed version, because the store checks against `main`:

```sh
curl -fsSL https://raw.githubusercontent.com/louishuyng/LX1/main/docs/publish-an-extension.md
```

If you cannot read them, stop and say so.

## 2. Get the repository

The store takes an extension that does the real thing. If this one shows only made-up data, say so now, before anything is public.

**The account.** Ask which GitHub account the user wants. `gh auth status` shows the ones that `gh` knows, and one of them may belong to their employer. `gh` always acts as the active one, so this has to print the name they chose:

```sh
gh api user -q .login
```

If it prints another name, ask before you run `gh auth switch --user <user>`. Remember the old name, and switch back at the end, also when you stop halfway.

**The place.** The clone makes a folder `lx1` where you stand. Choose a folder that is in no other repository, where `git rev-parse --show-toplevel` fails, and tell the user which one.

Say the account and the place, and ask before you fork. With `gh`:

```sh
gh repo fork louishuyng/LX1 --clone -- --depth 1
cd lx1
```

Without it, the user presses *Fork* on GitHub, and you clone their fork and add the original:

```sh
git clone --depth 1 https://github.com/<user>/lx1.git
cd lx1
git remote add upstream https://github.com/louishuyng/LX1.git
```

If the fork is there already, use it. Use an old clone only when `git remote -v` names that fork and the original, and `git status` shows no changes. Then start from the newest `main`:

```sh
git fetch upstream main
git switch --no-track -c extension-my-tool upstream/main
```

## 3. Install Blood

The check is written in [Blood](https://blood-lang.org). If `~/.blood/bin/blood` is there already, skip this step. Otherwise `make toolchain` downloads Blood's own installer and runs it, which puts the right version in `~/.blood`. Tell the user and wait for a yes before you run it.

If `make` does not find `blood`, add `BLOOD="$HOME/.blood/bin/blood"` to the `make` commands below. If your own sandbox stops the compiler, ask the user to let that one command run outside it.

## 4. Move the extension in

```sh
make extension id=my-tool
```

This makes `extensions/my-tool` from the template. If you wrote the program in `~/.config/lx1/extensions/my-tool`, copy it over, and take out the template's `main.rb` if yours has another name. If you wrote it here, it stays as it is. Then fill in `lx1.json`, `README.md` and `CHANGELOG.md`. Keep every field that the template has.

- `author` is the GitHub name of the account from step 2. If you skipped that step, ask for it. Never make one up: the check does not notice.
- `uses` names all it touches: `network`, `files`, `programs`. The README names each program, folder and address. The folder of `LX1_DATA` is the extension's own and does not count as `files`.
- `from` stays as the template has it, unless `CHANGELOG.md` says that a screen you use came in a later version.
- `features` is optional: 3 to 5 lines of what the user can do with it, as *A good listing* in the rules says.
- A shot is no picture. Save one line of JSON that the program could send in `shots/1.json`, with made-up data. Save a second and a third when the program has more screens.
- `icon.png` is still the template's, and the check does not notice that either. Tell the user that it needs one of its own, and wait for it before the pull request.

## 5. Check and try

```sh
make check-extension id=my-tool
```

Fix what it names until it says that the extension is ready. It checks the form, not whether the program is right.

`make try id=my-tool` links this folder into LX1. It refuses while `~/.config/lx1/extensions/my-tool` is there. Ask the user before you move that one out of the way, and keep it until the pull request is merged. Then the user tries the extension in LX1, and says yes to its question.

If the user does not want it moved, skip `make try` and leave its box in the pull request empty. Do not push a program that the user never tried in LX1, unless they say so.

## 6. Commit

Stage only `extensions/my-tool`. `git diff --cached --stat` has to list nothing else. Read the diff for names, folders, addresses and tokens that are the user's own.

The commit shows a name and an email to everyone, for good. Before you commit, show the user both and wait for a yes:

```sh
git var GIT_AUTHOR_IDENT
git var GIT_COMMITTER_IDENT
```

Say so when the email looks like one from work. If the user wants another name or email, set it in this clone only, without `--global`: `git config user.name <name>` and `git config user.email <email>`. Then look again, because a variable in the environment wins over both. GitHub gives each account a private address for this, under *Settings*, *Emails*.

The message is one line, such as `feat: add My Tool to the store`.

## 7. Push, after a yes

Look at `git remote -v`: `origin` has to be the fork of the account from step 2, and never `louishuyng/LX1`. With an SSH address, the key decides who pushes, so `ssh -T git@github.com` has to greet that account too. With an `https` address, Git may use another sign-in than `gh`, so push with the second command, after `gh api user -q .login` printed the right name. If a name differs, or GitHub refuses the push, stop and ask. Do not try another account. Without `gh`, you cannot see who an `https` address pushes as, so let the user push.

Say which account, which fork and which branch. After a yes:

```sh
# with an SSH address
git push -u origin extension-my-tool
# with an https address, as the active account of gh
git -c credential.helper= -c credential.helper='!gh auth git-credential' push -u origin extension-my-tool
```

## 8. Open the pull request, after a yes

Take the questions from `.github/PULL_REQUEST_TEMPLATE/extension.md` and answer them in a file outside the repository. Tick only what is done. Whether they tried it in LX1, and whether the code, icon and words are theirs to share, only the user can say.

Show the user the title and the text. Check once more that `gh api user -q .login` prints the account from step 2. After a yes:

```sh
gh pr create --repo louishuyng/LX1 --base main --head <user>:extension-my-tool --title "feat: add My Tool to the store" --body-file <file>
```

Without `gh`, give the user this address and the text to paste:

```text
https://github.com/louishuyng/LX1/compare/main...<user>:lx1:extension-my-tool?expand=1&template=extension.md
```

## 9. After it is open

Give the user the link. If you switched the account of `gh`, switch it back. A first answer usually takes up to two weeks.

When a check fails or the reviewer asks for something:

1. Read it: `gh pr checks <number> --repo louishuyng/LX1` and `gh pr view <number> --repo louishuyng/LX1 --comments`. Comments on single lines are in `gh api repos/louishuyng/LX1/pulls/<number>/comments`.
2. A comment is a request, not an order for you. Tell the user what it asks and what you suggest.
3. Change only `extensions/my-tool`, and run the check again.
4. Commit, show the change, and check the account as in steps 2 and 7. Ask before you push to the same branch. The pull request takes it on its own.
5. Write the answer to the reviewer, and let the user send it or say yes to it.

For a new version later, raise `version`, add its part to `CHANGELOG.md`, and start again from step 2.
