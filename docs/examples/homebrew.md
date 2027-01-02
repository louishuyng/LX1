# How Homebrew is made

Install the Homebrew extension from the LX1 Store, or copy its [extension folder](../../extensions/homebrew/) to `~/.config/lx1/extensions`. Type `homebrew` in LX1, select Homebrew and press <kbd>↵</kbd>.

![Example package list with lark first under Updates, above the installed packages and their dependencies.](../media/steps/homebrew-list.webp "Packages with updates appear first.")

1. On `{"on":"open"}`, the [Ruby program](../../extensions/homebrew/homebrew.rb) runs `brew list --formula` and `brew list --cask` in parallel. It sends the names in a list with ID `packages` and `busy: true`. You can select a package while the versions load.
2. The program runs `brew info --installed --json=v2`. It puts **Updates** first, even for dependencies, then **Installed**, **Dependencies** and **Unknown**. Unknown means Homebrew did not say why the package was installed. An arrow in the preview compares the installed and available versions. If the check fails, the list of names still works.
3. Selecting **Read** sends a message like this:

   ```json
   { "on": "pick", "screen": "packages", "id": "formula tree", "action": "read" }
   ```

   The extension looks up the ID and shows the package page. If the version check finishes now, the extension updates that page instead of returning to the list.

4. **Copy upgrade command** appears only for a package with an update. For this formula the reply is `{"do":"copy","text":"brew upgrade --formula tree"}`. LX1 copies the command without running it.

For more than 1,000 packages, the extension filters the full inventory as you type. Replies carry the request number `n` so a delayed search cannot replace a newer result. See [A list](../extensions.md#a-list).
