# Blood Rush

A typing test. It shows common English words, and you type as many as you can before the blood along the top runs out.

## Use it

1. Open Muỗi, type `blood rush` and press <kbd>↵</kbd>.
2. Type the words. The clock starts at your first key. A wrong letter turns red, and <kbd>⌫</kbd> takes it back.
3. When the time is up, you see your speed, your exactness and your best result.

| Key | What it does |
|---|---|
| <kbd>Tab</kbd> | New words, and a new start |
| <kbd>⌘↵</kbd> | Choose 15, 30 or 60 seconds. It remembers the last one |
| <kbd>esc</kbd> | Back |

## How it counts

- **Speed** is words a minute. Five right letters make a word, and a space is a letter too.
- **Exactness** is how many of the keys you pressed were right. A mistake that you took back still counts.
- A result is your best when its speed is higher than the one before, for the same length.

## What it touches

- It keeps your best results and the last length in `results.json`, in the folder that Muỗi gives it: `~/.config/muoi/extension-data/blood-rush`. Delete the file to start over.
- It reads no other file of yours, never goes online and starts no other program.
- It learns only the counts of a test, not which keys you pressed.

It runs on the Ruby that comes with macOS. The words are in `words.txt`, 400 of them, written for this extension. They need only plain letters, so any Latin keyboard works.
