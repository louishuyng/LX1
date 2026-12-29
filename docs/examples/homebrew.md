# How Homebrew is made

The Homebrew extension sends one list item per package it shows. Install Homebrew from Muỗi’s store: type `/store`, press <kbd>↵</kbd>, then select Homebrew and press <kbd>↵</kbd> to install it. Or copy the [extension folder](../../extensions/homebrew/) to `~/.config/muoi/extensions`. Then type `homebrew`, select Homebrew and press <kbd>↵</kbd> to see the packages and any available updates.

![Example package list with jq and ripgrep first, both marked update.](../media/steps/homebrew-list.webp "Packages with updates appear first.")

1. On `{"on":"open"}`, the [Ruby program](../../extensions/homebrew/homebrew.rb) shows *Reading what is installed…*, then runs `brew info --installed --json=v2`. It keeps formulae installed on request and all installed casks. Packages with updates appear first.
2. It turns the packages into rows and uses the same screen ID as the reading page to replace it.

   ```ruby
   def show_list(packages)
     items = packages.values.map { |p| { id: p[:id], title: p[:name], note: p[:about], tag: p[:outdated] ? "update" : "" } }
     tell(show: "list", id: "packages", title: "homebrew", items: items, actions: ACTIONS)
   end
   ```

3. Selecting a row and choosing *read* sends a line like this. The program looks up the package by ID and sends a page with installed and latest versions.

   ```json
   { "on": "pick", "screen": "packages", "id": "formula tree", "action": "read" }
   ```

The *copy the update command* action sends `{"do":"copy","text":"brew upgrade --formula tree"}`. It does not run that command. See [A list](../extensions.md#a-list) for the screen format.
