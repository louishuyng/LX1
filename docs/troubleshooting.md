# When something fails

Match what you see to the symptom below, then try the fix before changing unrelated settings.

![Only documents are selected. Clear the filters to include more file types.](media/steps/files-filters.webp)

| Symptom or message | What it means | What to do |
|---|---|---|
| Muỗi does not appear | You skipped the shortcut in the intro, or a different app uses the same keys. | Launch Muỗi from Applications and [record a shortcut](install.md#give-muỗi-a-shortcut). |
| *macOS said no* | Muỗi cannot read the folder. | Check [where Muỗi can look](files.md) and the folder’s macOS permission. |
| *No file passes these filters* | The search found matches, but the filters excluded them. | Choose *Clear all* and tick only the filters you need. |
| Clipboard footer says *Copy* | Automatic paste is off. | Paste with <kbd>⌘V</kbd>, or choose *Let ↵ paste…* in [Clipboard](clipboard.md). |
| A keyword stays as you typed it | *Fill in while you type* is off, or Muỗi does not listen in this app. | Check the switch and the list of apps in settings, under *Snippets*. See [Snippets](snippets.md#fill-in-while-you-type). |
| *Kept both, yours is …* | A note changed outside Muỗi while you edited it. | Open the named copy and reconcile the two [notes](notes.md). |
| *Could not write to the folder* | Muỗi could not save your note. | Restore access to the folder. Muỗi keeps the edit in memory and retries. |
| *Anthropic did not accept this key* | Claude rejected the key. | If a question failed, press <kbd>↵</kbd> to open the key page. On the key page, enter a different key and press <kbd>↵</kbd> to submit it. See [Ask](ask.md). |
| No notification when work ends | Muỗi may not notify you, a Focus is on, or the run went well in under ten seconds. | Open *General* → *macOS* → *Notifications* in settings and turn Muỗi on. The [strip](functions.md#leave-it-in-the-background) works without it. |
| *macOS did not accept the new version* | The update did not pass verification. | Keep the installed copy and see [Updates](updates.md). |

For scripts that do not appear or fail to run, see [When it does not work](functions.md#when-it-does-not-work).
