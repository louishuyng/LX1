# Import from Raycast

Bring your quick links, snippets and scripts from Raycast to LX1. You see what comes over before anything is taken, and Raycast stays as it is.

Type `import from Raycast` in the main list, or open settings and choose *General* → *Import from Raycast*.

![After importing a script, type its title to check that LX1 can find it. This example finds Say Hello.](media/steps/function-find.webp)

## Get the files ready

| To bring over | In Raycast | In LX1, choose |
|---|---|---|
| Quick links | Run **Export Quicklinks** | The file it saves, up to 2 MB |
| Snippets | Run **Export Snippets** | The file it saves, up to 50 MB |
| Scripts | Nothing | The folder your script commands are in |

LX1 reads only the file or folder you choose. It does not open a `.rayconfig` file, because that one is locked and holds far more than these lists.

## Bring them over

1. Select *Quick links*, *Snippets* or *Scripts* and press <kbd>↵</kbd>. Choose the file or folder.

   ![The import screen offers quick links and snippets.](media/steps/import-kind.webp "Choose what to bring over.")

2. Look through the list. Rows under *Comes over* are ticked. Rows under *Does not come over* say why. Scroll over a long preview, or press <kbd>Page Down</kbd> or <kbd>Page Up</kbd>, without changing the selected item.

   ![The import preview shows Greeting and Thanks ticked.](media/steps/import-review.webp "Review what will come over before you continue.")

3. Press <kbd>Space</kbd> to untick a row you do not want, or <kbd>⌘A</kbd> to untick or tick all.
4. Press <kbd>↵</kbd> to bring over what is ticked.

To undo, press <kbd>⌘Z</kbd> on the result, before you leave that page. LX1 takes back only what has not changed since.

## What happens to each

- **A quick link** keeps its name, its address and the app it opens with. The first time you open one that leads to a file or an app, LX1 shows where it goes and waits for a second <kbd>↵</kbd>.
- **A snippet** keeps its name, text and keyword. A keyword that starts with a letter is left out, because in LX1 a keyword starts with a sign, such as `;sig`. You can add one later.
- **A script** becomes a [function](functions.md). LX1 makes a link to it and leaves the file where it is, so a change to the file counts in both apps. LX1 asks you before its first run. If you move or delete the file, the function stops working.

Shortcuts, aliases, clipboard history and extensions stay in Raycast.

## When something does not come over

| LX1 says | Why, and what to do |
|---|---|
| *It is in LX1 already* | You brought it over before. Nothing comes twice |
| *The name is taken* | LX1 has one with this name. Rename one of the two, then choose the file again |
| *A snippet would go online* | The link puts the text of a snippet into a web address. LX1 does not take such links |
| *It runs code* | The link starts with `javascript:`. LX1 opens none of these |
| *Comes without its keyword* | The snippet comes over, and the row says what is wrong with the keyword |
| *It may not run yet* | The script has no permission to run. Press <kbd>⇧⌘C</kbd> to copy the line for Terminal, then choose the folder again |
| *It has no title* | The script needs a line such as `# @raycast.title Notes` |
| *Its blanks are empty* | It is a template. Fill in its values and save it under a name without `.template.` |

LX1 does not look into folders inside the one you choose. Choose each of them in turn. A script that Raycast runs again on a timer runs in LX1 only when you run it.

LX1 holds up to 500 quick links, 1,000 snippets and 200 functions. See [Compared with Raycast](raycast.md) for what each app does, and [Privacy](privacy.md) for what LX1 reads.
