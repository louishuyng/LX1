# Paste an earlier copy

Press <kbd>⌥V</kbd>, type part of the clip, select it and press <kbd>↵</kbd> to paste it where you were working. You can also type `/clipboard` to reach the history.

## Save and paste a clip

1. Clipboard history starts off. Press <kbd>↵</kbd> on *start saving* to turn it on or <kbd>Esc</kbd> to leave it off.

   ![Muỗi asks before saving clipboard history.](media/steps/clipboard-start.webp "Nothing is saved before you press ↵ here.")

2. Copy `tea at four`, then copy `Bring the good biscuits`.

   ![Clipboard history with Bring the good biscuits above tea at four.](media/steps/clipboard-list.webp "Both lines are under today, the newest first.")

3. Put the cursor where the first line belongs. Press <kbd>⌥V</kbd>, type `tea`, select the clip and press <kbd>↵</kbd>.

   ![Clipboard history filtered by tea, with tea at four selected.](media/steps/clipboard-search.webp "The bottom line says where ↵ pastes it.")

4. When Muỗi asks for Accessibility, open System Settings to allow automatic paste, or choose *not now*. With *not now*, Muỗi copies the item and you paste it with <kbd>⌘V</kbd>.

   ![Muỗi explains Accessibility and offers Open System Settings or not now.](media/steps/clipboard-access.webp "↵ opens System Settings. Esc is not now.")

## Find or remove a clip

Press <kbd>Tab</kbd> to cycle through all clips, text, links, colours and images. Pinned clips stay at the top and do not count against the recent-items limit.

![The images filter shows only the sunset image.](media/steps/clipboard-images.webp "Tab goes on to the next type.")

| Action | Default key |
|---|---|
| Paste, or copy when automatic paste is off | <kbd>↵</kbd> |
| Copy | <kbd>⇧⌘C</kbd> |
| Pin or unpin | <kbd>⌘P</kbd> |
| Delete one clip | <kbd>⌘⌫</kbd> |
| Delete everything | <kbd>⇧⌘⌫</kbd> |

If there are words in the search field, <kbd>⌘⌫</kbd> clears those words. To delete a matching clip, select it and use *delete* from <kbd>⌘K</kbd>. Confirm *delete everything…* only if you also want to remove pinned clips.

![The actions for tea at four, each with its shortcut.](media/steps/clipboard-menu.webp "⌘K shows every action with its key.")

## Limits and problems

The default is 300 recent clips apart from pinned ones. In clipboard settings, *save the last* offers 100, 300 or 1,000. The oldest clips that are not pinned go first. Text over 5 MiB and images over 30 MiB are skipped, as are items marked secret or temporary. The history is not encrypted, and Muỗi cannot recognize a plain-text password.

If <kbd>↵</kbd> copies instead of pasting, use <kbd>⌘V</kbd> to paste manually, or select a clip and choose *let ↵ paste…* from <kbd>⌘K</kbd>. If a clip is missing, clear the type filter, then check that history was on when you copied it.

You can change the shortcuts in settings. See [Privacy](privacy.md) for where clips are kept.
