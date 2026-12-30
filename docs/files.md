# Find a file

Type part of a file or folder name in Muỗi, then select a result and press <kbd>↵</kbd>. If the main list does not show the one you want, press <kbd>⌘F</kbd> for the file results and their filters.

![File results for hop dong include hợp đồng.](media/steps/files-results.webp "A name can match without its accents.")

## Search by name

You do not need the accents: `hop dong` can find a name containing `hợp đồng`. Muỗi ranks matches by how closely the name fits and looks for similar names when an exact search falls short. It looks at names and modification dates, not the text inside files. Each result has the icon Finder gives that kind of file. In the main list, matching apps and links stay above matching files. Guesses for similar app or link names come below matching files.

Press <kbd>⌘F</kbd> again to enter the filters. Use the arrow keys to move, <kbd>↵</kbd> to tick a filter and <kbd>Esc</kbd> to return to the list. Narrow by modification date, file type, folder or *Starts a word*. Type and folder boxes can include or exclude matches. Use *Clear all* to start over.

![File filters with documents selected.](media/steps/files-filters.webp "⌘F moves into the filters.")

| On a file result | Default key |
|---|---|
| Open | <kbd>↵</kbd> |
| Show in Finder | <kbd>⌘↵</kbd> |
| Copy the path | <kbd>⇧⌘C</kbd> |
| See available actions | <kbd>⌘K</kbd> |

## Where Muỗi looks

On a new Mac, Muỗi does not search files until you answer *Where may Muỗi look for files?* It asks in the [intro](install.md#the-first-start). If you skipped it, the question waits at the top of the list.

In settings, under *Files*, choose home without Desktop, Documents and Downloads, all of home, folders you choose, or nowhere. macOS can ask separately about those three folders. Hidden directories, app bundles and bulky folders such as `node_modules` are skipped. The home scan skips `~/Library`; you can choose a folder there explicitly. The main list shows up to five file results by default. The files page shows up to 200 results.

- *Type one more letter*: file search needs at least two letters.
- *No file passes these filters*: clear or relax the filters.
- *No file has this name*: try a shorter name and check the folders in settings.
- *macOS said no*: the system did not let Muỗi read that folder.

You can change shortcuts in settings. See [Privacy](privacy.md) for what the index keeps.
