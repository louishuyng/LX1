# When something fails

Match what you see to the symptom below, then try the fix before changing unrelated settings.

![Only documents are selected. Clear the filters to include more file types.](media/steps/files-filters.webp)

| Symptom or message | What it means | What to do |
|---|---|---|
| LX1 does not appear | You skipped the shortcut in the intro, or a different app uses the same keys. | Launch LX1 from Applications and [record a shortcut](install.md#give-lx1-a-shortcut). |
| *macOS said no* | LX1 cannot read the folder. | Check [where LX1 can look](files.md) and the folder’s macOS permission. |
| *No file passes these filters* | The search found matches, but the filters excluded them. | Choose *Clear all* and tick only the filters you need. |
| Clipboard footer says *Copy* | Automatic paste is off. | Paste with <kbd>⌘V</kbd>, or choose *Let ↵ paste…* in [Clipboard](clipboard.md). |
| A keyword stays as you typed it | *Fill in while you type* is off, or LX1 does not listen in this app. | Check the switch and the list of apps in settings, under *Snippets*. See [Snippets](snippets.md#fill-in-while-you-type). |
| *Kept both, yours is …* | A note changed outside LX1 while you edited it. | Open the named copy and reconcile the two [notes](notes.md). |
| *Could not write to the folder* | LX1 could not save your note. | Restore access to the folder. LX1 keeps the edit in memory and retries. |
| *Anthropic did not accept this key* | Claude rejected the key. | If a question failed, press <kbd>↵</kbd> to open the key page. On the key page, enter a different key and press <kbd>↵</kbd> to submit it. See [Ask](ask.md). |
| Nothing tells you that work ended | *When work ends* is set to *Nothing*, or to *macOS* while a Focus is on. | [Choose a different way](settings.md#choose-how-lx1-tells-you) in *General* → *Notifications*. What you missed is in the [Background list](functions.md#leave-it-in-the-background). |
| A strip comes although you chose *macOS* | macOS does not let LX1 notify you. | Press *Open System Settings* under *When work ends* and turn on LX1. |
| *macOS did not accept* a version | The update did not pass verification. | Keep the installed copy and see [Updates](updates.md). |

For scripts that do not appear or fail to run, see [When it does not work](functions.md#when-it-does-not-work).
