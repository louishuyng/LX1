# Changelog

New features, improvements and fixes for Muỗi on Mac and the web.

## 1.5.1

- **Keys in one place:** Every question, result and empty page now has its keys in the footer, also in Storage and *Uninstall Application*. A click on a key there does the same as pressing it, and a key shows only while it works.

  ![The review in Storage with Back, Delete and Move to Trash in the footer.](docs/media/steps/storage-review.webp "Click a key or press it.")

- **Join a secured Wi-Fi network:** In *Wi-Fi networks*, press ↵ on a secured network, type its password and press ↵ again. Muỗi gives the password to macOS once and does not save it. For a network of work or school, ↵ opens the Wi-Fi settings of macOS.

  ![Muỗi asks for the password of the network Paper Garden.](docs/media/steps/system-controls-password.webp "The password shows as dots.")

- **Your mascot is the logo:** Choose a mascot in *Settings* → *Look*, and Muỗi wears its Mask as the logo in Finder, on a dark background. It stays after a restart and an update. An icon that you gave the app yourself stays as it is.

  ![The five logos of Muỗi: the Masks of Blood, Bone, Amber, Swamp and Vein, each on a dark tile.](docs/media/steps/release-1-5-1-logos.webp "The logo changes with your mascot.")

- **No more blank pages:** When there is nothing to show, or Muỗi waits for you or for macOS, your mascot comes up and says what is missing and what to do next.

  ![Eject disks has nothing to eject. The mascot says to plug in a drive, and the footer has Refresh.](docs/media/steps/release-1-5-1-empty.webp "It says what to do next.")

- **Storage review:** *Move to Trash* and *Delete* did nothing while Muỗi still checked your files, and nothing said so. The footer now says *Checking…* until they work. The check is faster too: for 58 folders on one Mac it took 25 seconds instead of 98. You can go back while it runs.

  ![The review says that Muỗi checks 12 items, and the footer says Checking.](docs/media/steps/release-1-5-1-checking.webp "The keys come when the check is done.")

- **Fixed:** The *Tab* key in the footer of *Improve Text* could not be clicked. In Storage and *Quick links* the footer offered *Open* when nothing was selected.

## 1.5.0

- **In the background:** A function goes on when you leave its page or close Muỗi. After one second a row above the footer of the main list says how it goes. Press ⌘B to open it again. The row also tells about a disk scan, a clean-up and *Keep awake*. The words *Running*, *Done* and *Failed* now have the colour of your theme.

  ![The row above the footer says that Backup Photos is running, with its last line and ⌘B.](docs/media/steps/release-1-5-0-background.webp "The row goes away as soon as you type.")

- **When it ends:** What failed or is done waits in the list until you look at it. If Muỗi is closed, a strip tells you for six seconds, and a click opens the result. If you miss it, a macOS notification takes over when the work failed or took ten seconds or more. macOS asks you once whether Muỗi may notify you, the first time work goes on with Muỗi closed.

  ![The Background list over the main list. Deploy Site failed, Sync Notes is done and Backup Photos is running.](docs/media/steps/release-1-5-0-background-list.webp "⌘B opens the list when there is more than one.")

- **System commands:** Type `/sys` and press ↵ to see all 22 commands. Type there to filter them, or find them in the main list. Each row shows the current value when macOS provides it. Change the volume, hide the Dock or menu bar automatically, open AirDrop in Finder or eject a disk. Muỗi asks before restarting, shutting down or logging out.

  ![The System commands page shows current values beside commands.](docs/media/steps/system-controls-page.webp "The value is at the right edge.")

- **Wi-Fi, Bluetooth and sound:** Choose an open network and confirm to join it. Secured networks you’re not connected to point to the Wi-Fi menu of macOS. Connect a paired Bluetooth Classic device or choose a speaker or microphone. macOS asks for access when you open the network or device list, not before. Muỗi never asks for a network password.

  ![Nearby networks with the current network marked.](docs/media/steps/system-controls-wifi.webp "The network you are on is marked.")

- **Refresh in ⌘K:** *Scan again* looks for networks once more, and *Refresh* reads the devices or disks again. Both also work with ⌘R.

  ![The actions for an open network: Join and Scan again.](docs/media/steps/system-controls-menu.webp "Each shortcut also works without the menu.")

- **Keep awake:** Keep your Mac from going to sleep for 15 minutes to 2 hours, or until you stop it. The display can still sleep. Automatic updates wait until it ends.

  ![Keep awake duration choices.](docs/media/steps/system-controls-awake.webp "Choose when it ends.")

- **Your own set of commands:** In *Settings* → *Features*, open the *System commands* row to see every command below it. Turn off the ones you do not need, or give one a shortcut that works in any app. None has a shortcut until you set it.

  ![The System commands row is open in Features, with a switch and a shortcut on the row of each command.](docs/media/steps/system-controls-settings.webp "A command that is off releases its shortcut.")

- **Storage:** Type `/storage` to see your folders as a map of the disk. The larger the tile, the more it takes, and the tiles make room for each other while Muỗi counts. Caches, build output and logs that come back by themselves start ticked. The scan starts at once and does not ask where to look: it reads your home folder first and then the rest of the disk, never what is in a file. What macOS keeps from Muỗi shows as *Not read*. In our test on one Mac this took about 35 seconds.

  ![Storage shows the folders on the disk as a map with Code as the largest tile, and a list of what is safe to clear.](docs/media/steps/storage-map.webp "Open a tile with ↵ to look inside.")

- **Clear what you ticked:** Press ⌘⌫ to look at every item once more, then again to move them to the Trash. ⌥⌘⌫ deletes them for good after a second yes. An item that changed or is open in an app stays where it is.

  ![The review lists each item with its folder and its size.](docs/media/steps/storage-review.webp "Nothing goes before you have seen this list.")

- **A clean-up that was cut short:** If you quit Muỗi in the middle of a clean-up and the item it was at stayed in part, Muỗi says so the next time it starts, and where to look.

  ![Muỗi says that the last clean-up was cut short, and where the item may be.](docs/media/steps/release-1-5-0-cut-short.webp "You see this once.")

- **Uninstall without the Trash:** In the review of Uninstall Application, press ⌥⌘⌫ to delete the app and the files you chose for good. Muỗi asks once more, and there is no undo. An app that needs your password can still only go to the Trash.

  ![Muỗi asks before it deletes Fieldnote for good.](docs/media/steps/uninstall-delete.webp "The second question says what cannot come back.")

- **A bigger mascot:** The mascot of your theme sits over the corner of the launcher instead of in a small square beside the search. Its sign still says how a function, a scan or a clean-up goes, and a click on it opens the result.

  ![The mascot looks over the top left corner of the launcher, beside the search.](docs/media/steps/release-1-5-0-mask.webp "It takes no room from the list.")

- **Your mascot, your way:** Put it on the corner, whole inside the search bar, or hide it, and make it small, medium or large. Choose during setup or in *Settings* → *Look*, where the preview shows it at its real size. When it is hidden, its sign comes only when there is something to tell. It is the same on every screen: Ask, Uninstall Application and floating notes follow both settings, and the box of Improve Text shows it where you type.

  ![Look with Mascot set to In bar and Mascot size to Medium. The preview shows the mascot inside the search bar.](docs/media/steps/look-mascot.webp "The line below each row says what you get.")

- **Undo in notes:** If you closed a note by mistake, open it again and press ⌘Z. Muỗi keeps the last steps and the caret of 12 notes until you quit, in memory only.

- **Missing icons:** With a few hundred apps, icons at the end of the list could stay empty. They now load as you come near them. The tick or cross of a function no longer goes missing on its page either.

- **Permissions:** If a system command or Storage needs access that is off, Muỗi opens the right page of System Settings with a card under it. The card says what to turn on and follows the window. When access is on, you are back where you were. Muỗi never repeats a command by itself.

  ![The card for Storage asks you to drag Muỗi into the Full Disk Access list.](docs/media/steps/permission-full-disk.webp "The card for Storage. Drag the tile into the list above it.")

- **Questions from macOS:** The launcher stays open while macOS asks for a permission, such as whether Muỗi may control Finder. After your answer the same list has the keyboard again, with your selection and what you typed.

## 1.4.1

- **Monitor:** Uses far less of your processor and memory while it is open. The bars under the apps no longer slide after each reading, which made Muỗi redraw at the full rate of your display. It now updates every 5 seconds, as Activity Monitor does. Choose 1 or 2 seconds in Settings → Features → Monitor.

  ![Monitor lists apps with a sticker for the page and a bar for the CPU of each app.](docs/media/steps/monitor-list.webp "Monitor now rests between two readings.")

- **New icons:** Every feature and settings page has a colourful sticker of its own: a spray can for Improve Text, scissors for Snippets, an amp knob for General. The Features tab in Settings has one too.

  ![The Settings window with a sticker on each of its six tabs.](docs/media/steps/settings-index.webp "Each tab and feature has its own sticker.")

- **Functions:** The icon of a function goes down like a key when it starts and three lights run on it. It comes back up with a green tick when the function is done, or a red cross when it failed. The mascot beside the search wears the same sign on every page, and the strip shows it when Muỗi is closed.

  ![Three functions: one with running lights, one with a tick and one with a cross.](docs/media/steps/release-1-4-1-functions.webp "The word at the end of the row says the same as the icon.")

- **File icons:** Files and folders show the icons they have in Finder.

  ![Search results for lisbon tr with the macOS icons of a PDF, a table, a picture and a film.](docs/media/steps/release-1-4-1-files.webp "A PDF, a table, a picture and a film, each with its icon.")

- **Sizes:** One choice sets the window, icons and text together. Small is 600 × 480 pt with 24 pt icons and 13 pt text, medium 720 × 560 pt with 32 and 14 (the default), and large 860 × 680 pt with 40 and 16. Text size and icon size can still be changed on their own, and *Custom* still lets you drag the window. A window that was huge keeps its size as a custom one. If you chose a size, text size or icon size before, that choice stays, with the new measures for its name.

  ![The Size row in Look with Medium chosen.](docs/media/steps/look-size.webp "Choose once, or change text and icons on their own.")

- **Mosquito:** It no longer takes a row under your results. It comes up when a list is empty, with what is missing and what to do next. The *Mosquito* setting is gone, since nothing is in the way any more.

  ![A search without results. The mascot looks over the footer beside Nothing called zxqv.](docs/media/steps/release-1-4-1-empty.webp "Press Tab to send the same words to Google or Ask.")

- **A new version:** When one is ready, a row above the footer says so. Press ⌘U to install it.

  ![The main list with a row above the footer that offers version 1.4.2.](docs/media/steps/release-1-4-1-update.webp "The row goes away as soon as you type.")

- **Settings:** The search field is in the middle at the top, and the title of the window is gone. The row you are on is a flat colour in Settings, also when the launcher is glass.

  ![The Shortcuts page of Settings with the search field in the middle of the top bar.](docs/media/steps/settings-shortcuts.webp "Click the field or press ⌘F to search.")

- **Words:** Names, labels and buttons start with a capital. Titles, the page you are in and the selected row are bold. Descriptions and folders are italic.

- **Found letters:** Letters that stand next to each other share one mark instead of a box each. If you skip letters, the marks form as few pieces as they can. Words typed in another order than in the name are all marked, and accents in file names stay on their letters.

- **AI account:** ChatGPT and Claude have their own marks beside their names.

- **App icons:** They are in full colour unless you choose otherwise in Settings → Look.

- **Blurry pictures:** The mascots and icons are drawn at the exact size they have on screen, and a list no longer rests between two pixels. Safari’s icon no longer has the arrow of an alias.

- **Web and docs:** The guides, their films and the README show the new icons, sizes and words. This page shows a picture of what changed.

## 1.4.0

- **Settings:** Settings open in a window of their own, with tabs for general, look, features, shortcuts, extensions and your AI account. Features and extensions are tables with their switches and shortcuts. All shortcuts are on one page over a keyboard that shows which letters are taken. Press ⌘F to find a setting.

- **Translate:** Select or copy text in any app, then press ⌥T. If nothing is selected, Muỗi uses what you copied last. Languages you have installed get ready ahead of time, so the first translation comes sooner. Password fields and copies marked as passwords are skipped. The translation lies on its own plate, each message appears on the side it is about, and the language Muỗi finds is shown next to Detect.

- **Vim in notes:** A note opens ready to type. Press ⌘/ to turn Vim on or off. The bar under the note shows the shortcut and the mode. Select letters with `v` or whole lines with `V`, then delete, copy or replace them. Typing with Telex and VNI works in Insert mode.

- **Launch at login:** Choose it during setup or in Settings → General. It is on for new installations and stays off when you upgrade.

- **Long notes:** A note longer than its window shows a scrollbar, as Settings does.

- **The bar under a note:** It no longer shows where the file is. It still says when a note is not saved. To get the path, select the note in the list and press ⇧⌘C.

- **Shortcuts in the launcher:** The row of a feature, function or extension shows its shortcut in place of its description. Without a shortcut it still says what it is.

- **Icons and rows:** App icons are larger: small is 24 pt, medium 30 pt (the default) and large 36 pt. Muỗi’s own icons and the face beside the search now match them, rows have more space, and the numbers before the names are gone. ⌘1 to ⌘9 still open the first nine rows. Choose a size during setup or in Settings → Look.

- **Window size:** Each size is one step larger: small is 560 × 520 pt, medium 680 × 620 pt (the default), large 800 × 720 pt and huge 920 × 820 pt. A custom size stays as it is.

- **Selected row:** The row you are on is a rounded piece of Liquid Glass in every list, menu and form. On a solid background, in Settings → Look or in macOS, it is a flat colour. *Selection colour* is *simple* and neutral at first. Choose *mascot* to give the row your mascot’s colour, during setup or in Settings → Look. It needs macOS 26 for the glass.

- **Glass:** Colours behind the launcher and floating notes shine through, as behind a macOS notification. They are blurred enough that text behind them no longer distracts from yours.

- **Scrolling:** Lists fill the window down to the footer and stop where you leave them. Before, they kept a row free at the end and jumped to the next whole row.

- **Open apps:** A dot under the icon marks an app that is open, as in the Dock. The word at the end of the row is gone. VoiceOver still says it.

- **Pinned:** What you keep at the top is now called pinned. Press ⌘P to pin or unpin. Everything you had in favorites is still there.

- **Emoji:** The grid opens with every emoji in place, and stays full while you scroll and search.

- **Desktops and full-screen apps:** The launcher stays open and keeps the keyboard when you switch desktops, also to one with a full-screen app. A click in a different app still closes it.

- **Accessibility:** The button in Settings → General opens System Settings with a card below it. Drag Muỗi from the card into the list. If you turn the permission off later, the row says so.

- **Actions:** In ⌘K, Tab changes the shortcut of the row you selected and ⌘, opens its settings. Rows stay readable while you hold Ctrl to move with J and K.

- **Ask:** With only ChatGPT connected, Tab sends your follow-up. It no longer asks for a Claude key.

- **Extensions:** Checking for updates says that it is looking, then tells you when you have the newest version or why it could not check.

- **CPU and memory:** Muỗi rests fully about ten seconds after you close a floating note. Reading large copied pictures takes far less memory. A screen you leave lets go of its pictures, lists and text, and closing the launcher clears what was open in it.

- **Uninstall Application:** You can now remove almost any app that is not running, including Google Chrome, apps from the App Store and renamed copies of an app. macOS asks for your password when an app needs it. Muỗi keeps all related files when it cannot be sure whose they are. If the app is open, *Quit and Continue* quits it and goes on. Messages now stand in the middle of the window with the app’s icon, say what happened and offer the next step.

- **Web and docs:** The home page, the guides and the README show the new launcher and Settings. Every step in the guides has a new picture.

## 1.3.1

- **Keyboard focus:** If the launcher opens without keyboard focus, Muỗi tries once more. It stops if you close the launcher or switch to another window or app.

- **Colour styles:** Choose Graphite, Espresso or Carbon during setup or in Settings → Look. Graphite is the default. Keep your mascot when you switch styles. The launcher background is now free of dots.

- **Notes and actions:** Code blocks distinguish function calls, types, strings and numbers. Destructive confirmations use a warning colour independent of your mascot.

- **Web:** The setup and Settings guides show how to preview a colour style. The README shows all five mascots and their launchers.

- **Uninstall Application:** A missing Info.plist in an unrelated app no longer blocks removal of the selected app. Muỗi keeps all related files when it cannot rule out another copy.

## 1.3.0

- **Five themes, five mascots:** Open Settings → Look and switch between Blood, Bone, Amber, Swamp and Vein. Each theme has its own punk sticker in the launcher and its own application icon while Muỗi runs. Finder keeps the Blood icon.

- **Launcher:** Compact shows results as soon as you type. The selection moves without leaving a trail, and the divider stays still when you open Settings. Try the new Razor icons and sounds.

- **Monitor:** Compare CPU, memory or disk use by app. The busiest app gets the longest underline. The colour changes at half the threshold and again at the threshold.

- **Emoji:** Larger emoji have more space between them. Press Ctrl+H to move left or Ctrl+L to move right without changing your search.

- **Store:** Blood Rush, Homebrew and Ports have new icons in the Store and in search results.

- **Settings:** Step past the last choice to return to the first, or go left from the first to reach the last.

- **Uninstall Application:** Type `uninstall` and choose an app. Only the app is selected by default. Review related files one by one or select all reviewed files. Nothing moves to the Trash until you confirm.

- **Window size:** In Settings → Look, choose Custom to move and resize the launcher. Press ↵ to save both changes or <kbd>Esc</kbd> to undo them.

- **Scrolling:** Lists and notes follow wheel and trackpad input directly, including when you reverse direction. Keyboard navigation still glides.

- **Actions:** Open ⌘K, highlight a configurable action and press <kbd>Tab</kbd> to change its shortcut. Choose Settings to open preferences without running the action.

- **Translate:** Muỗi remembers the languages you choose in Translate or Settings. Press ⌘1 to change the source or ⌘2 to change the target. Choosing the language on the opposite side swaps the pair and keeps your text. With text ready, translation starts as soon as you choose. Only the shortcut reads a selection. If Muỗi needs Accessibility access, open System Settings or continue without the selection.
- **Notes:** Switch between basic typing and Vim mode. Add a language such as `python` to a Markdown code block for syntax highlighting. Move the cursor outside the block to see its language badge.
- **Floating notes:** Notes open in floating windows by default on new installations. Upgrading keeps your setting.
- **Functions:** Each run starts with empty text fields and the first option in each dropdown.

- **Website:** Try the launcher on the home page. Type a query, pick a result and switch between the five themes.

- **Docs and Extensions:** Find a guide in the Setlist sidebar without losing your place in the article. Choose **Key names** to read shortcuts in Docs, extension guides and this changelog. JSON examples are formatted for reading. **Copy line** keeps each protocol message on one line.

## 1.2.1

- **Translate:** Type in the left pane and press <kbd>Return</kbd> to copy the finished translation. Click either language name or press ⌘1 or ⌘2 to search the languages available on your Mac.
- **Offline languages:** Choose Download in Translate to get missing language packs through macOS. Once they’re ready, Muỗi translates the text you already typed.
- **Actions:** If a translation finishes while the actions menu is open, the selected language action stays selected.
- **Memory:** Muỗi releases cached text textures when its windows stay hidden, keeping them ready for quick reopens.
- **Docs:** On a phone, tap a heading in **On this page** to jump to that section.

## 1.2.0

- **Translate:** Translate Vietnamese and English on your Mac. Type in the panel or select text and use ⌥T if available. Choose a different shortcut in Settings.
- **Custom window size:** Choose Custom in Look and drag a corner or edge. The dimensions update as you drag. Press <kbd>Return</kbd> to save or <kbd>Esc</kbd> to cancel.
- **Shortcuts:** If registration fails, Muỗi keeps your previous shortcut and shows a warning.
- **Settings:** With a Look control selected, Backspace resets it without deleting your search text.

- **Live preview:** In Settings → Look, the preview stays below the controls as you scroll. Try a change without closing Settings.
- **Glass:** Muỗi no longer draws two white outlines around the window.
- **Glass Glow:** Turn on Glow in Settings → Look to light the window edges in your theme colour. Glow is off by default. Switching to Solid hides it without changing your preference.
- **Improve Text:** The text sits directly on the panel instead of in a black box. The mosquito has its own space beside the text.
- **Mosquito:** Keep the animation, show a still engraving or hide it to fit more results.
- **Compact pour:** Turn off the falling blood in Look → Motion to reveal results immediately as you type.
- **App icons:** Choose grayscale, colour on selection or full colour in the launcher and Monitor. Pick small, medium or large icons (16, 18 or 22 pt).

Your existing settings stay the same. The defaults are an animated mosquito and medium icons that show colour on selection.

## 1.1.4

- **Settings search:** Find settings by section, description or option. Search for “sound”, “volume” or “âm thanh” to see the sound setting in General. Press → to focus the result without changing it.
- **Safer clicks:** Clicking a label or the gap between options now selects the row without changing a setting. Click the control to make a change. The left and right arrows now step in the direction you click.
- **Clearer selections:** Full and Compact layouts and window sizes keep a brighter, thicker outline on Glass and Solid. Unselected themes and emoji skin tones are dimmer.
- **Fonts:** After a Settings search, the font arrows work through the font list. Closing the font picker keeps you on the Look page.

## 1.1.3

- **Reopening Muỗi:** Fixed a pause of up to a second when you closed the panel and immediately opened it again.
- **Monitor:** Muỗi now checks processes in small batches so you can keep using the panel while it collects a reading.
- **Settings:** A slim scrollbar shows when there's more to read. Long pages such as General and Shortcuts start at the top when you switch pages.
- **Compact mode:** Glass now covers the search bar. The drops stay hidden until you type and disappear when you clear the search.
- **Memory:** Muỗi releases temporary strings after reading preferences and loading icons and images.

## 1.1.2

- **Updates:** Muỗi checks for new versions every 15 minutes instead of once a day.
- **The intro:** If you haven't seen it yet, it appears the next time you open Muỗi, even after an update. Search for *onboarding* to see it again.
- **What's new:** An update keeps the row at the top of the list if you haven't read it yet.

## 1.1.1

- Fixed a bug where *update now* put the old version back even though the new version worked.

## 1.1.0

- **A guided first start** on a new Mac: Muỗi shows its name, you choose the shortcut that opens it and try it in the dark, and you say where it may look for files. Skip any of it with <kbd>⌘S</kbd>. Nothing is lost: what you skipped waits on top of the list.
- **Import from Raycast**: choose a quick links or snippets file, or a folder of scripts. Check the preview before pressing <kbd>↵</kbd>. Press <kbd>⌘Z</kbd> on the result to undo. Muỗi links to scripts and leaves the originals in place.
- **Import on the quick links page**: a link whose name Muỗi already has is now left out and counted. Before, a different address came in as a second link with that name.
- **Linked functions**: Muỗi runs the script by its real path. It looks for relative folders and nearby files beside the script, not beside the link.
- **Snippets**: type `/snippets` to save text you use often or import a list from a file. Find a snippet by name or keyword and press <kbd>↵</kbd> to paste it.
- **Fill in while you type**: type a keyword such as `;ty` in any app, and the text of its snippet takes its place. It is off until you turn it on, because Muỗi then hears the keys you press in every app. It never saves or sends them.
- **Calculator**: type `12*7`, `80 + 10%` or `5 km in miles`. The list shows the expression and its result. Press <kbd>↵</kbd> or use *copy result* in <kbd>⌘K</kbd> to copy what the row shows.
- **Emoji and symbols**: type `/emoji`, then search in English or Vietnamese, with or without accents. Press <kbd>↵</kbd> to paste or <kbd>⇧⌘C</kbd> to copy. The last 16 you pasted appear first. Choose a skin tone in settings.
- **System commands**: lock the screen, sleep or empty the Trash. Muỗi asks before it empties anything.
- **Glass**: the screen behind Muỗi glows through it, and words stay easy to read. Pick *glass* or *solid* in settings, under *look*. With Reduce Transparency or Increase Contrast on in macOS, Muỗi is solid.
- **Links in notes**: a task box or an earlier bracket no longer turns the words before a link into part of it.
- **Quick links with VoiceOver**: in `/links`, each row says its name and whether it is selected.
- **Typing in notes**: pasting or pressing Space no longer drops the word you are composing with an input method such as Telex. Undo takes back a paste without taking back the words you typed.
- **Moving through notes**: after typing, composing or pasting, ↑ and ↓ start from the caret's new column.
- **Google and ask as tabs**: type anything, and both stand at the end of the search bar with their shortcuts. Press <kbd>⌘G</kbd> or <kbd>⌘J</kbd>, or click a tab, and your text goes there at once. After five uses of a shortcut its tab is only an icon; hold <kbd>⌘</kbd> to see the keys again.
- **Functions**: scripts of your own that you run by name. Muỗi asks for what they need and shows what they print. Muỗi also runs scripts made for Raycast's Script Commands. The first line must say what runs the file, and Muỗi skips `icon` and `refreshTime`. Type `new function` to make one, or read [Write a function](docs/functions.md).
- **A key you hold counts once** where it would confirm, delete or force quit. Holding <kbd>⌘⌫</kbd> asked and said yes in one go, and deleted one clip after another.
- **Fewer files in the list**: the five best stay, and three when apps, links or notes fit too. Files inside a code project come after your own, unless you changed them this week, and so do folders, unless you type the name of one. Pick *few*, *usual* or *all* in settings, under *files*.
- **All files on one page**: press <kbd>⌘F</kbd>, then tick what you want by date, type or folder. Tick a folder or a type twice to leave it out.
- **You say where Muỗi looks for files**: your home folder without Desktop, Documents and Downloads, all of it, only folders you choose, or nowhere. Muỗi asks once. Until you answer, it goes on as before. A folder outside your home is compared with the disk each time you open Muỗi.
- **Settings find a page by its name first**: type `notes`, and the page of notes stands above the pages that only mention it.

## 1.0.0

The first release. Muỗi is Vietnamese for mosquito: it opens your apps, and kills the one eating your CPU.

- **Search** apps, settings, actions, quick links, extensions, note names and files in one list. Pick something once, and the same letters bring it to the top. It forgives a wrong letter, and finds Vietnamese with or without accents.
- **Monitor** what eats your CPU, memory and disk, and force quit it.
- **Clipboard** history for text, links, colours and images. Off until you say yes.
- **Improve** the text you selected in any app, with your own ChatGPT plan.
- **Ask** a question in the panel, with your ChatGPT plan or a Claude API key.
- **Notes** in Markdown, on a page or floating over other apps, saved as files in a folder you own.
- **Extensions**: lists, pages and forms from a small program in any language, each with a shortcut and a page in settings.
- **Extension store**: extensions that a person has read, installed with one key and updated on their own.
- **Sound**: short sounds as you move, open, save and delete. Choose *no sound* in settings to turn them off.
- **Updates**: a new version installs itself while nobody uses Muỗi, and shows what it brought the next time you open it.
- **Look**: five themes, two layouts, and any font on your Mac.

Open the `.dmg` and drag Muỗi to Applications, or run `brew install --cask louishuyng/muoi/muoi`. You need Apple silicon and macOS 15 or later.

Not in it: snippets, a calculator, window management, sync, and search inside files.
