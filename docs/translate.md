# Translate on This Mac

Open LX1, type `/translate` and press <kbd>↵</kbd>. Type or paste on the left. In a narrow window, the result appears below your text instead of beside it. Press <kbd>⇧↵</kbd> to start a new line. LX1 starts translating a quarter of a second after you stop typing.

Try `Hẹn gặp bạn vào thứ Sáu.` Choose Vietnamese on the left and English on the right. Read the translation on the right.

![Sample translation: Xin chào. on the left and Hello. on the right. This example uses a fixture, not a live translation.](../site/clips/translate.webp)

Click a language name or press <kbd>⌘1</kbd> for the source and <kbd>⌘2</kbd> for the target. Type to filter the list, then click a language or use <kbd>↑</kbd> and <kbd>↓</kbd> and press <kbd>↵</kbd>. Press <kbd>Esc</kbd> to close the list without changing the language.

Choose automatic detection on the left, or pick a language if detection guesses wrong. Once LX1 knows the language, its name appears next to **Detect**. If you pick the language on the opposite side, LX1 swaps the pair and keeps your text. For example, choosing Vietnamese as the source for English → Vietnamese changes the pair to Vietnamese → English.

To use the translated result as your new text instead, press <kbd>⌘⇧S</kbd>.

The translation lies on its own plate. A message about your text appears under your text, and one about the translation appears on the plate.

Press ↵ to copy the result. Press ⌘K to find actions by name. Leaving the page forgets the text.

## Set Your Default Languages

Open *Settings → Translate*. **Source** starts on automatic detection and **Target** starts on Vietnamese. LX1 remembers the last valid pair you choose in Translate or Settings, even after you quit. To change just the target, press <kbd>⌘2</kbd> and choose another language. Automatic reversal does not change your defaults.

With automatic detection, if the text is already in your target language, LX1 translates it back into your last different source language. For example, after translating Japanese into Vietnamese, select Vietnamese text to translate it into Japanese. Before the first translation, LX1 uses English for the reverse direction, or Vietnamese if your target is English.

## Start With a Selection

LX1 tries ⌥T only when *Translate* is on and you have never configured *Translate selected text*. It keeps shortcuts already saved for commands, links, functions and extensions. Changing the leader does not move ⌥T. If you remove the shortcut, it stays off.

If macOS refuses the shortcut, use `/translate` or [record a different shortcut](settings.md#change-a-shortcut) under *Shortcuts* → *Translate*. macOS cannot tell LX1 about every shortcut that works inside an app.

Select a sentence in an app, then use the shortcut. The translation starts at once.

If nothing is selected, LX1 uses text you copied in the last 60 seconds, once per copy. Opening `/translate` from the launcher does the same. The copied text arrives selected, so you can type to replace it. If LX1 did not see when the clipboard changed, or if the copy is old or already used, the editor opens empty.

Text you paste into Translate or copy from its result does not fill the editor the next time you open it. Time the Mac spends asleep counts toward the 60 seconds.

While **Translate** and **Use selected or copied text** are both on, LX1 checks the clipboard’s change count, even while idle. It keeps only that number and a time in memory, and clears them when either option is off. It reads no clipboard contents for this check.

Some apps don’t say what is selected. There LX1 presses <kbd>⌘C</kbd> for you, reads the text and puts your clipboard back. It skips password fields and anything an app marks as a password.

If **Use selected or copied text** is on and LX1 lacks Accessibility access, press <kbd>↵</kbd> for *Open System Settings* and allow LX1. Return to Translate without restarting the app. To type or paste instead, press <kbd>Esc</kbd> for *Go on without it*. Turn off **Use selected or copied text** in *Settings → Translate* to skip this prompt on future opens.

Press ↵ to copy the translation. Switch back to your app, check where you want the text to go and press ⌘V. LX1 never replaces the original selection.

## Offline Languages

If the language list doesn’t load, click **Retry** or press ⌘2. You keep your text. Once the list loads, press ⌘2 again to change the target.

Translate needs macOS 15 or later. The list includes languages you haven’t installed yet.

1. Choose the source and target languages. If automatic detection can’t identify the source, pick it yourself.
2. If the translation pane shows **Download**, click it, press <kbd>⌘D</kbd> or choose *Download Languages* from <kbd>⌘K</kbd>. Confirm when macOS asks.
3. Leave Translate open. When the languages are ready, LX1 translates your text without asking you to type it again.

If you decline or the download fails, your text stays in the open editor. Check your connection and try again. If Apple doesn’t support the pair, choose a different language.

Downloading a language pack needs an internet connection. Once the packs are installed, translation runs on your Mac. See [privacy](privacy.md).
