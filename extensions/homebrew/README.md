# Homebrew

Find installed formulae and casks by name while [Homebrew](https://brew.sh) checks versions. Once the check finishes, packages with updates come first. Updates includes dependencies with an update. Installed lists packages you requested directly. Dependencies follows, then Unknown for packages with no reliable install reason. Each package appears once. LX1 shows up to 1,000 matches at once. For larger lists, LX1 sends your search text to the extension to filter all packages locally.

- An up arrow marks an update. Select it to compare the installed version on the left with the latest on the right when both are available. Large lists may show the comparison as text.
- Select a package to preview its versions. Press <kbd>↵</kbd> to copy its name. For a cask, you copy its Homebrew token, not the app title.
- Choose *read* in <kbd>⌘K</kbd> for the full page. Versions appear there when ready. Press <kbd>Esc</kbd> to return to the list.
- Press <kbd>⌘K</kbd> to open the package website when available, copy its name or refresh the list. If Homebrew marks the package as outdated, *copy upgrade command* copies the command from the list or the page. Review it before you paste it into Terminal. The extension never runs it.

For a list too large to send with previews, choose *read* for versions and descriptions.

If the version check fails, you can still search and copy names. Choose *refresh* to start over. If Homebrew is missing or cannot list packages, fix the problem and choose *try again*.

## What it uses

It needs `brew` on your PATH. It runs `brew list --formula` and `brew list --cask` together to distinguish packages with the same name. It shows names first, then uses `brew info --installed --json=v2` for versions and install reasons. Packages without an explicit `installed_on_request` flag, including many casks, stay marked as unknown. The extension does not read installation receipts. Homebrew may contact its package servers. The extension disables automatic updates and analytics for these commands. It saves nothing and never installs, upgrades or removes packages.

## Test without Homebrew

From this folder, run `/usr/bin/ruby test.rb`. The test starts the extension with a temporary home and a fake `brew`. It checks the JSON replies against the examples in [shots](shots).
