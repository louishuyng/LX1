# Snippets

A snippet is a text you use again and again, such as an address, a signature or a reply. Find it by name or keyword and press <kbd>↵</kbd> to paste it where you were working. Type `/snippets` to see them all.

## Save a snippet

1. In `/snippets`, press <kbd>⌘N</kbd>.
2. Under *name*, type what you will search for.
3. Under *keyword*, type a short word that starts with a sign, such as `;ty`. This is optional.
4. Under *text*, write or paste the text. The preview below shows an example of what it pastes.
5. Press <kbd>⌘↵</kbd> to save.

Move between the fields with <kbd>Tab</kbd>. In *text*, <kbd>↵</kbd> starts a new line. Muỗi keeps the text exactly as you write it. If you press <kbd>esc</kbd> with changes in the form, Muỗi asks you to press it again before it drops them.

## Use a snippet

Type its name or its keyword in the main list, then press <kbd>↵</kbd>. The keyword works in Muỗi’s search bar only. Typing it in a different app does nothing.

The first time you paste, Muỗi asks for the Accessibility permission. If you choose *not now*, <kbd>↵</kbd> copies the snippet until you quit Muỗi, and you paste it with <kbd>⌘V</kbd>. The text of a snippet that you pasted stays on the clipboard.

## Fill in parts of the text

Write a part in braces, and Muỗi fills it in when you use the snippet.

| Part | What Muỗi puts there |
|---|---|
| `{argument name="order"}` | What you type for it |
| `{date}`, `{time}`, `{datetime}`, `{day}` | The date or the time of that moment |
| `{clipboard}` | The text you copied last |
| `{selection}` | The text selected in the app you came from |
| `{uuid}` | A new random ID |
| `{snippet name="Signature"}` | The text of the snippet with that name |

For example, save *Order shipped* with the keyword `;os` and this text:

```
Hi {argument name="customer"},
your order {argument name="order"} left today, {date}.
```

Type `;os Mai 1042` and press <kbd>↵</kbd>. If you leave out an answer, Muỗi asks for it in the search bar. Put quotes around an answer with spaces when more answers follow it. The last answer takes the rest of the line.

The parts work as they do in [quick links](quick-links.md#fill-in-part-of-a-link), with default answers, choices and changes such as `{selection | trim}`. A snippet inside a snippet can go one level deep.

## Manage snippets

Select a snippet and press <kbd>⌘K</kbd> to see its actions.

| Action | Default key | What it does |
|---|---|---|
| *new snippet* | <kbd>⌘N</kbd> | Starts an empty form. |
| *edit* | <kbd>⌘E</kbd> | Reopens the form. |
| *add to favorites* or *remove from favorites* | <kbd>⌘P</kbd> | Moves the snippet into or out of *favorites*. The main list shows favorites before you type. |
| *duplicate* | <kbd>⌘D</kbd> | Starts a new snippet with the same text and no keyword. |
| *import from Raycast…* | <kbd>⇧⌘I</kbd> | Reads a file of snippets that Raycast or Muỗi exported. |
| *export to a file…* | <kbd>⇧⌘E</kbd> | Saves names, texts and keywords in a file that Raycast reads too. |
| *delete…* | <kbd>⌘⌫</kbd> | Asks you to confirm. There is no undo. |

After an import, Muỗi says how many snippets it added, how many lost their keyword, and how many it left out. It drops a keyword that breaks the rules below and keeps the snippet. It leaves out a snippet whose name is already there, or that has a part Muỗi cannot fill in.

## Limits

- **A keyword** has 2 to 32 characters, starts with a sign and has no spaces. No keyword may be the beginning of another one, such as `;a` and `;ab`. If Muỗi says that Telex or VNI may change a keyword, you can still keep it.
- **A text** holds up to 64 KB, and up to 1 MB once it is filled in. All snippets together hold up to 8 MB.
- **You can save** up to 1,000 snippets.
- **One snippet** asks for up to three answers, and looks up at most 20 different copies, dates and IDs.
- **Not filled in:** `{browser-tab}` and `{calculator}`. Muỗi refuses to save a snippet that has one. It accepts `{cursor}` and leaves it out: after a paste, the caret stands at the end of the text.

If a snippet uses `{selection}` and a different app comes to the front before Muỗi has read it, Muỗi pastes nothing and says so.

If Muỗi says *could not read your snippets, so none are saved now*, it leaves the file alone, so nothing in it is lost. If the file is damaged, Muỗi puts it aside as `unread.json` in the same folder and starts with an empty list.

Muỗi keeps your snippets on this Mac, with how often and when you used each. It does not save what you fill in. The file is not encrypted, so keep passwords out of it. You can change the shortcuts in settings. See [Privacy](privacy.md) for where the file is.
