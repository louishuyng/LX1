# Function or extension?

Write a function to run a script by name, or write an extension if the program needs to show a list, page, form or typing test.

A script that prints the next train time is a function. A list of departures you can select is an extension. Only extensions go in the store.

## Run a script

1. Type `new function` and press <kbd>↵</kbd>.

   ![Muỗi’s new function form with the empty name field selected.](media/steps/make-your-own-choose.webp "Enter the name you’ll search for later.")

2. Enter `Say Hello` under *name* and `name` under *asks for*. Press <kbd>↵</kbd> to move between fields. Leave *shows* set to *all of it*.
3. Press <kbd>⌘↵</kbd> to create the script. On the next page, press <kbd>⌘↵</kbd> to open the input or <kbd>↵</kbd> to edit the script.
4. Enter `Fern` and press <kbd>↵</kbd>. The result reads `name: Fern`. Muỗi runs a script it created without asking for approval until the file changes.

See [Write a function](functions.md) for script headers, inputs and results.

## Build a screen

1. Open settings with <kbd>⌘,</kbd>, select *extensions*, press <kbd>→</kbd> for its options, then press <kbd>↵</kbd> on *folder*.
2. Follow [Start with one file](extensions.md#start-with-one-file) to make an extension that displays a page.
3. Type `hello`, select *Hello* and press <kbd>↵</kbd>. Check that Muỗi shows `/usr/bin/python3 hello.py`, then press <kbd>↵</kbd> to run the example you wrote. The page says *Hello* and *From Python.* If the example cannot start, check that Apple’s Command Line Tools are installed.

Use the [skills](skills.md) if you want an agent to help. To share an extension in the store, follow [Publish an extension](publish-an-extension.md).

Functions and extensions run as you and can read files or go online. Review code you did not write before you run it. See [Privacy](privacy.md) for what Muỗi shares with a program.
