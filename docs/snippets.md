# Snippets

A snippet is a text you use again and again, such as an address, a signature or a reply. Find it by name or keyword and press <kbd>↵</kbd> to paste it where you were working. Type `/snippets` to see them all.

## Save a snippet

1. In `/snippets`, press <kbd>⌘N</kbd>.
2. Under *name*, type what you will search for.
3. Under *keyword*, type a short word that starts with a sign, such as `;ty`. This is optional.
4. Under *text*, write or paste the text. The preview below shows an example of what it pastes.

   ![An unsaved Thanks snippet has the keyword ;ty and a Thank you! preview.](media/steps/snippets-form.webp "An unsaved snippet named Thanks uses the keyword ;ty and previews ‘Thank you!’")

5. Press <kbd>⌘↵</kbd> to save.

Move between the fields with <kbd>Tab</kbd>. In *text*, <kbd>↵</kbd> starts a new line. Muỗi keeps the text exactly as you write it. If you press <kbd>esc</kbd> with changes in the form, Muỗi asks you to press it again before it drops them.

## Use a snippet

Type its name or its keyword in the main list, then press <kbd>↵</kbd>. To use the keyword in the app you are writing in, turn on [*fill in while you type*](#fill-in-while-you-type). It is off at first.

![The main list shows Thanks selected for the keyword ;ty.](media/steps/snippets-find.webp "In this example, searching for ;ty shows Thanks as the selected match.")

The first time you paste, Muỗi asks for the Accessibility permission. If you choose *not now*, <kbd>↵</kbd> copies the snippet until you quit Muỗi, and you paste it with <kbd>⌘V</kbd>. The text of a snippet that you pasted with <kbd>↵</kbd> stays on the clipboard.

## Fill in while you type

Type a keyword such as `;ty` in any app, and the text of its snippet takes its place. This is off until you turn it on, because Muỗi then hears the keys you press in every app.

Muỗi asks once, when you save your first snippet with a keyword. Press <kbd>↵</kbd> for *turn on* or <kbd>esc</kbd> for *not now*. To change your answer, open settings, go to *snippets* and use the switch *fill in while you type*. If Muỗi does not have the Accessibility permission yet, macOS asks for it then.

- **The text comes at once,** when you type the last letter of the keyword. There is no key to press after it.
- **A keyword inside a word stays** as you typed it.
- **If the snippet asks for something,** Muỗi takes the keyword away and opens the panel, where you type the answer.
- **Your clipboard comes back.** Muỗi pastes the text through the clipboard, then puts back what was there.
- **If Muỗi is not sure** what stands before the caret, it changes nothing. This can happen when an input method such as Telex changes the keyword.

### Where Muỗi does not listen

Muỗi hears nothing in password fields. It also stops listening in 1Password, Passwords, Keychain Access and Bitwarden. An app that does not mark a field as a password gives Muỗi no way to know, so add that app yourself: in settings, under *snippets*, choose *add an app…*. To take one of the four password apps out of the list, press <kbd>↵</kbd> on it twice.

Muỗi compares the last letters you typed, 32 at most, with your keywords. They stay in memory until the next space, click or change of app, and are never saved or sent.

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
| *import from Raycast…* | <kbd>⇧⌘I</kbd> | Reads a file of snippets that Raycast or Muỗi exported, and takes them at once. To choose among them first, see [Import from Raycast](import.md). |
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

If Muỗi says *could not read your snippets, they are in unread.json*, it moved the original to `unread.json` in the same folder and starts with an empty list. If it says *could not read your snippets, so none are saved now*, it leaves the original alone and does not save snippets.

Muỗi keeps your snippets on this Mac, with how often and when you used each. It does not save what you fill in. The file is not encrypted, so keep passwords out of it. You can change the shortcuts in settings. See [Privacy](privacy.md) for where the file is.
