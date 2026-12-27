# Quick links

Quick links open a website, a file or a place in an app by a name you choose. Type `/links` and press <kbd>↵</kbd> to browse them, or type a saved link’s name in the main list to use it.

## Make a link

1. In `/links`, press <kbd>⌘N</kbd> for *new link*. To start from a built-in example, select one under *ready to add* and press <kbd>↵</kbd>.
2. Under *name*, type what you want to search for, such as `Harbor Map`. Under *link*, enter `https://example.com/harbor-map` for this example. You can also enter a full file path starting with `/` or an app’s own link.

   ![New quick link form with Harbor Map as the name and example.com/harbor-map as the address.](media/steps/quick-links-form.webp "⌘↵ saves Harbor Map to My Links.")

3. Leave *opens with* empty to use the default app, or type an installed app’s name. Under *shortcut*, press <kbd>↵</kbd> and record the keys. The shortcut is optional and works even when Muỗi is hidden.
4. Add an optional one-word *alias* to find the link first. Enter comma-separated *tags*, such as `work, maps`.
5. Move between fields with <kbd>Tab</kbd> or the Up and Down arrow keys. Press <kbd>⌘↵</kbd> to save, or <kbd>↵</kbd> on *tags*. Muỗi shows *saved Harbor Map* for the example.

   ![Harbor Map is selected under My Links.](media/steps/quick-links-saved.webp "The saved name is now in your quick links list.")

To use a saved link, select it and press <kbd>↵</kbd>. Replace the example address with the address you want to open.

## Fill in part of a link

Name a link `Wiki` and save `https://en.wikipedia.org/w/index.php?search={query}` as its address. Type `wiki lunar eclipse` and select the link. Muỗi puts `lunar eclipse` in place of `{query}`. If you select it without an answer, Muỗi says *type query*.

A link can ask for up to three answers. Type answers in order, and put quotes around an answer with spaces if more answers follow it. The last answer takes the rest of the line. Repeating a named field, such as `{org}`, reuses its answer. You can set a default with `{argument name="repo" default="all"}` or offer choices with `{argument name="tone" options="plain, formal"}`.

Muỗi can also fill in `{clipboard}`, `{selection}`, `{date}`, `{time}`, `{datetime}`, `{day}` and `{uuid}` without asking you to type. For example, `{selection | trim}` removes the spaces at the ends of the selected text. The supported changes are `uppercase`, `lowercase`, `trim`, `percent-encode`, `json-stringify` and `raw`. Use clipboard or selection fields only with a destination you trust.

## Find and manage links

Type to narrow `/links`. Press <kbd>Tab</kbd> to cycle through your tags and back to the full list. Favorites have their own section. Select a row and press <kbd>⌘K</kbd> to see its actions. Built-in and ready-to-add rows have fewer actions than saved links.

| Action | Default key | What it does |
|---|---|---|
| *edit* | <kbd>⌘E</kbd> | Reopens the form. To clear a link’s shortcut, select *shortcut* and press <kbd>⌫</kbd>. |
| *add to favorites* or *remove from favorites* | <kbd>⌘P</kbd> | Moves the link into or out of *favorites*. |
| *copy link* | <kbd>⇧⌘C</kbd> | Copies the saved address, including any unfilled fields. |
| *duplicate* | <kbd>⌘D</kbd> | Starts a new link with the same address, app and tags. |
| *hide from search* or *show in search* | <kbd>⇧⌘H</kbd> | Changes whether the link appears in the main list. A hidden link stays in `/links`. |
| *show under every search* or *hide under searches* | <kbd>⇧⌘U</kbd> | Changes whether a link that asks for text appears below the main search results. |
| *new link* | <kbd>⌘N</kbd> | Starts a blank form. |
| *import from Raycast…* | <kbd>⇧⌘I</kbd> | Reads the file exported by Raycast. |
| *export to a file…* | <kbd>⇧⌘E</kbd> | Saves your links in Raycast’s format. The file does not carry Muỗi’s shortcuts, aliases, tags or favorites. |
| *delete…* | <kbd>⌘⌫</kbd> | Asks you to confirm. If search words are present, use the menu instead. The shortcut clears the words. |

You can change the action shortcuts in settings. Under *quick links*, *use selected text* is on by default. When a link’s own shortcut runs a link that asks for one answer, Muỗi can use the selected text as that answer. If it cannot read the selection and needs an answer, it opens the search bar and asks for it.

## Import links from Raycast

To look at the links first and choose among them, use [Import from Raycast](import.md). To take a whole file at once:

1. Export your quick links from Raycast.
2. In Muỗi, go to `/links`, press <kbd>⌘K</kbd> and pick *import from Raycast…*.
3. Select the exported file. Muỗi reports how many links it added, how many are *known* because Muỗi already has a link with the same name and address, and how many it could not use.
4. On the first use of an imported file or app link, read the destination before pressing <kbd>↵</kbd> again. A web link does not need this second press.

## When a link does not work

- *no app with that name*: type the name of an installed app or clear *opens with*.
- *an alias is one word*: remove spaces and do not start the alias with a slash. If Muỗi says *used by* and names a link, choose a different alias.
- *use the path, starting with /*: replace a `file:` URL with an absolute path.
- *that file holds no quick links*: select the quick-link export, not a different Raycast file. Muỗi reads import files up to 2 MB.
- *this link is too long* or *500 links is the most*: shorten the address to at most 2,000 bytes or delete a saved link before adding one.
- *Muỗi cannot fill in* followed by a field: replace the unsupported field. Use `{query}` if you want Muỗi to ask for text.

See [Privacy](privacy.md) for what Muỗi stores about links, or [Google](google.md) to search the web without making a link.
