# How Homebrew is made

The Homebrew extension turns each selected package from `brew info --installed` into an item on a `list` screen.

The [Ruby program](../../extensions/homebrew/homebrew.rb) keeps the package data so it can send a detail page when the user chooses a row. It can copy an upgrade command but does not run it.
