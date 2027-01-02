# Quick links

Quick links open a website, a file or a place in an app by a name you choose. Type `/links` and press <kbd>↵</kbd> to browse them, or type a saved link’s name in the main list to use it.

## Make a link

1. In `/links`, press <kbd>⌘N</kbd> for *New link*. To start from a built-in example, select one under *Ready to add* and press <kbd>↵</kbd>.
2. Under *Name*, type what you want to search for, such as `Harbor Map`. Under *Link*, enter `https://example.com/harbor-map` for this example. You can also enter a full file path starting with `/` or an app’s own link.

   ![New quick link form with Harbor Map as the name and example.com/harbor-map as the address.](media/steps/quick-links-form.webp "⌘↵ saves Harbor Map to My Links.")

3. Leave *Opens with* empty to use the default app, or type an installed app’s name. Under *Shortcut*, press <kbd>↵</kbd> and record the keys. The shortcut is optional and works even when LX1 is hidden.
4. Add an optional one-word *Alias* to find the link first. Enter comma-separated *Tags*, such as `work, maps`.
5. Move between fields with <kbd>Tab</kbd> or the Up and Down arrow keys. Press <kbd>⌘↵</kbd> to save, or <kbd>↵</kbd> on *Tags*. LX1 shows *Saved Harbor Map* for the example.

   ![Harbor Map is selected under My Links.](media/steps/quick-links-saved.webp "The saved name is now in your quick links list.")

To use a saved link, select it and press <kbd>↵</kbd>. Replace the example address with the address you want to open.

If the preview is below the window, scroll or press <kbd>Page Down</kbd> to see it. <kbd>Page Up</kbd> takes you back without changing the selected field.

## Fill in part of a link

Name a link `Wiki` and save `https://en.wikipedia.org/w/index.php?search={query}` as its address. Type `wiki lunar eclipse` and select the link. LX1 puts `lunar eclipse` in place of `{query}`. If you select it without an answer, LX1 says *Type query*.

A link can ask for up to three answers. Type answers in order, and put quotes around an answer with spaces if more answers follow it. The last answer takes the rest of the line. Repeating a named field, such as `{org}`, reuses its answer. You can set a default with `{argument name="repo" default="all"}` or offer choices with `{argument name="tone" options="plain, formal"}`.

LX1 can also fill in `{clipboard}`, `{selection}`, `{date}`, `{time}`, `{datetime}`, `{day}` and `{uuid}` without asking you to type. For example, `{selection | trim}` removes the spaces at the ends of the selected text. The supported changes are `uppercase`, `lowercase`, `trim`, `percent-encode`, `json-stringify` and `raw`. Use clipboard or selection fields only with a destination you trust.

## Find and manage links

Type to narrow `/links`. Press <kbd>Tab</kbd> to cycle through your tags and back to the full list. Pinned links have their own section. Select a row and press <kbd>⌘K</kbd> to see its actions. Built-in and ready-to-add rows have fewer actions than saved links.

| Action | Default key | What it does |
|---|---|---|
| *Edit* | <kbd>⌘E</kbd> | Reopens the form. To clear a link’s shortcut, select *Shortcut* and press <kbd>⌫</kbd>. |
| *Pin* or *Unpin* | <kbd>⌘P</kbd> | Moves the link into or out of *Pinned*. |
| *Copy link* | <kbd>⇧⌘C</kbd> | Copies the saved address, including any unfilled fields. |
| *Duplicate* | <kbd>⌘D</kbd> | Starts a new link with the same address, app and tags. |
| *Hide from search* or *Show in search* | <kbd>⇧⌘H</kbd> | Changes whether the link appears in the main list. A hidden link stays in `/links`. |
| *Show under every search* or *Hide under searches* | <kbd>⇧⌘U</kbd> | Changes whether a link that asks for text appears below the main search results. |
| *New link* | <kbd>⌘N</kbd> | Starts a blank form. |
| *Import from Raycast…* | <kbd>⇧⌘I</kbd> | Reads the file exported by Raycast. |
| *Export to a file…* | <kbd>⇧⌘E</kbd> | Saves your links in Raycast’s format. The file does not carry LX1’s shortcuts, aliases, tags or pins. |
| *Delete…* | <kbd>⌘⌫</kbd> | Asks you to confirm. If search words are present, use the menu instead. The shortcut clears the words. |

You can change the action shortcuts in settings. Under *Quick links*, *Use selected text* is on by default. When a link’s own shortcut runs a link that asks for one answer, LX1 can use the selected text as that answer. If it cannot read the selection and needs an answer, it opens the search bar and asks for it.

## Import links from Raycast

To look at the links first and choose among them, use [Import from Raycast](import.md). To take a whole file at once:

1. Export your quick links from Raycast.
2. In LX1, go to `/links`, press <kbd>⌘K</kbd> and pick *Import from Raycast…*.
3. Select the exported file. LX1 reports how many links it added, how many are *known* because LX1 already has a link with the same name and address, and how many it could not use.
4. On the first use of an imported file or app link, read the destination before pressing <kbd>↵</kbd> again. A web link does not need this second press.

## When a link does not work

- *No app with that name*: type the name of an installed app or clear *Opens with*.
- *An alias is one word*: remove spaces and do not start the alias with a slash. If LX1 says *used by* and names a link, choose a different alias.
- *Use the path, starting with /*: replace a `file:` URL with an absolute path.
- *That file holds no quick links*: select the quick-link export, not a different Raycast file. LX1 reads import files up to 2 MB.
- *This link is too long* or *500 links is the most*: shorten the address to at most 2,000 bytes or delete a saved link before adding one.
- *LX1 cannot fill in* followed by a field: replace the unsupported field. Use `{query}` if you want LX1 to ask for text.

See [Privacy](privacy.md) for what LX1 stores about links, or [Google](google.md) to search the web without making a link.
