# Changelog

New features, improvements and fixes for LX1 on Mac and the web.

## 1.6.0

- **A new name and a new look:** The launcher is called LX1, and its logo is a one-eyed cat.

  <img src="docs/media/steps/release-1-6-0-look.webp" alt="LX1 with the cat beside a search for m." title="The launcher and its new icons." width="280">

- **Try LX1 on the web:** Visit [lx1.sh](https://lx1.sh/) to preview the launcher in Dark, Light or Glass. Choose *Try a search* to explore sample commands without installing the app.

  <!-- ![The LX1 home page with a launcher preview and a Try a search link.](docs/media/steps/release-1-6-0-web.webp "Try typing notes or storage.") -->

- **Ten themes, light and dark:** Start with Silver or pick Catppuccin, One Dark, Dracula, Tokyo Night, Gruvbox, Nord, Solarized, GitHub or Rosé Pine. Follow macOS or choose *Light* or *Dark* in *Settings* → *Look*.

  <!-- ![Catppuccin in the light appearance in Settings.](docs/media/steps/release-1-6-0-themes.webp "Follow macOS or choose light or dark.") -->

- **Charts in extensions:** The nine chart colours now follow your theme. The Canvas example pairs each line with its own marker, so you can tell the lines apart without colour. Colours set by the extension stay as the author chose them.

  <!-- ![Visits this week and last week, marked with a diamond and a square.](docs/media/steps/release-1-6-0-series.webp "The marker beside each week also starts its line.") -->

- **Make your own theme:** Select *Theme* and press ⌘K to add a theme or duplicate one you like. Preview both sets of colours before you save. Share the theme as a JSON file.

  <!-- ![The theme editor with a name, three colours for light and three for dark, and a preview of each.](docs/media/steps/release-1-6-0-theme-editor.webp "The contrast is measured while you type.") -->

- **A new start:** The cat opens its eye and the strap of its eyepatch becomes the search bar. Press ↵ to continue. With Reduce Motion on, setup goes straight to the last frame.

  <!-- ![Music appears as the result of a search in the opening scene.](docs/media/steps/release-1-6-0-opening.webp "Press Return to start setup.") -->

- **Start a note from a template:** Choose Meeting, Today, Checklist or Project in a blank note. Press ↓ and ↵ to use a template, or just start typing. Press ⌘Z to undo your choice.

  <!-- ![A blank note with the template list under its first line.](docs/media/steps/release-1-6-0-notes-templates.webp "Choose a template or start typing.") -->

- **Save your own templates:** Press ⇧⌘T to turn a note into a template. Press ⌘T to manage templates. Use `{date}`, `{time}`, `{datetime}` or `{day}` to fill in details and `{cursor}` to place the cursor.

  <!-- ![The Templates list with Standup and four built-in templates.](docs/media/steps/release-1-6-0-notes-templates-list.webp "Your templates come first.") -->

- **Pictures and videos in Notes:** Paste a picture up to 30 MB or a video up to 500 MB with ⌘V. Click a video’s first frame to play it. LX1 saves a local copy and keeps it while a note or template links to it.

  <img src="docs/media/steps/release-1-6-0-note-media.webp" alt="A video preview in the note Đà Lạt at dawn." title="Click the frame to play the video." width="280">

- **Note actions in every window:** Press ⌘K in the notes list, an open note or its floating window. Copy the note, export it as PDF or Markdown, save a template or move the note to the Trash.

  <!-- ![The actions menu for Trip to Đà Lạt.](docs/media/steps/release-1-6-0-notes-actions.webp "Press ⌘K to export the note.") -->

- **A store of its own:** Type `/store` to browse extensions in a separate window. Preview screens, read what each extension says it uses and see what changed before you install. Press ⌘K to see actions for the selected extension.

  <img src="docs/media/steps/store-window.webp" alt="The Store with the Blood Rush page beside the extension list." title="Review screens and declared access before you install." width="280">

- **Filter the Store:** Press ⌘F to filter by category, declared access or install status and choose a sort order. Swipe sideways or hold Shift as you scroll through pictures. Press ⌘[ or ⌘] to step through them. With an empty search, ← and → work too.

  <!-- ![The Store filters beside the extension list.](docs/media/steps/store-filters.webp "Press ⌘F to narrow the list.") -->

  <!-- ![The second Store picture with a scroll bar below the strip.](docs/media/steps/release-1-6-0-store-strip.webp "Swipe to see the next screen.") -->

- **Color Picker:** Pick a colour from your screen or enter a HEX value. Check text contrast on black and white, then copy HEX, RGB, HSL or OKLCH.

  <!-- ![Color Picker lists #336699 as a recent colour with an AA rating on white.](docs/media/steps/release-1-6-0-color-picker.webp "Choose a recent colour to reuse it.") -->

- **QR Code:** Turn a link or a short message into a code on your Mac. Check the text before you scan it with your phone.

  <!-- ![A QR code for example.org with its host and address.](docs/media/steps/release-1-6-0-qr-code.webp "Check the link before you scan.") -->

- **Case Converter:** Compare camelCase, PascalCase, snake_case and kebab-case. Pick a row to copy its spelling.

  <!-- ![Four spellings of httpServer24, including http_server_24 and http-server-24.](docs/media/steps/release-1-6-0-case-converter.webp "Choose a spelling to copy.") -->

- **JSON Tools:** Find syntax errors and repeated keys. Format or minify JSON without losing duplicate keys or changing how you wrote numbers. *Copy Code* copies the preview. Press ↵ to copy the full result.

  <!-- ![JSON Tools reports a repeated tag key on lines 7 and 8.](docs/media/steps/release-1-6-0-json-tools.webp "Formatting preserves both values.") -->

- **Unix Time:** Convert seconds, milliseconds or an ISO 8601 timestamp. Compare UTC with local time down to the millisecond.

  <!-- ![A timestamp in UTC, local time, seconds and milliseconds.](docs/media/steps/release-1-6-0-unix-time.webp "One instant in four formats.") -->

- **Time Zones:** Start with one of 17 cities or UTC. Compare the same moment across the remaining locations. Clock faces show day and night, and dates show when a meeting crosses midnight.

  <!-- ![Clock faces beside UTC, Ho Chi Minh City and Tokyo.](docs/media/steps/release-1-6-0-time-zones.webp "Check the date as well as the time.") -->

- **Git Worktrees:** Choose a Git checkout and search its worktrees by branch or path. See which ones are locked and copy a path without switching branches.

  <!-- ![The main worktree and a locked fix/login worktree.](docs/media/steps/release-1-6-0-git-worktrees.webp "Find a checkout without changing branches.") -->

- **Extension settings:** Choose a default city for Time Zones in *Settings* → *Extensions*. LX1 asks for required settings before an extension starts and saves secret settings in this Mac’s Keychain.

  <!-- ![Default source city in the Time Zones settings.](docs/media/steps/release-1-6-0-extension-settings.webp "Set the city you plan meetings from.") -->

- **Extension memory limit:** If an extension and its helpers use more than 1 GB in total, LX1 tries to stop them. It tells you if it can’t verify that they stopped. Choose *Try again* to repeat your search without repeating the last action.

  <!-- ![Memory limit exceeded, with draft in the search bar and Try again in the footer.](docs/media/steps/release-1-6-0-memory-limit.webp "Retry without repeating the last action.") -->

- **Build an extension:** [Components](https://lx1.sh/components/) shows what triggers each action, what the program sends back and what appears on screen. Try the Small Storage map. Click *Copy line* to copy a JSON example as one line.

  <!-- ![Small Storage shows a folder map above its JSON manifest.](docs/media/steps/release-1-6-0-components.webp "See how much space each folder takes.") -->

  <!-- ![Copy line beside the JSON for the List example.](docs/media/steps/release-1-6-0-components-copy.webp "Copy the JSON as a single line.") -->

- **Richer extension pages:** Extensions can search the words you type in their own list and add results as they arrive. Each page shows the extension’s name and icon. Authors can add row previews, charts, highlighted text and warnings beside code.

  <!-- ![The Ports page with its icon, name and details for port 3000.](docs/media/steps/release-1-6-0-extension-page.webp "See the process and its address.") -->

- **Copy a code block:** Click *Copy* on a code block or press ⌃⌘C. In Notes, the shortcut copies the block at the cursor. In Ask and on extension pages, it lets you choose when there’s more than one block.

  <!-- ![A TypeScript block in Ask with a Copy button.](docs/media/steps/release-1-6-0-code.webp "Copy the code without the language label or fences.") -->

- **Choose how LX1 tells you:** Choose how LX1 reports a finished function, disk scan or clean-up while the launcher is closed. Pick a strip with rounded corners, a macOS notification or no alert. The strip normally stays for six seconds. Try each option in setup or *Settings* → *General* → *Notifications*.

  <!-- ![Strip, macOS and Nothing under Notifications.](docs/media/steps/release-1-6-0-notify.webp "Pick one way to hear about a result.") -->

  <!-- ![Setup shows an example of a strip above the notification choices.](docs/media/steps/release-1-6-0-notify-step.webp "Preview the choices during setup.") -->

- **Logo size:** Show the cat in the search bar or hide it. Choose a small, medium or large logo independently of the size of the icons in your list.

  <!-- ![In bar and Medium selected for the logo in Look.](docs/media/steps/look-mascot.webp "Set the size of the logo separately.") -->

- **Icon sizes:** Choose 24, 32 or 40 pt icons. Rows grow with the icons. Turn on *Icon colour follows theme* to tint LX1’s feature icons with your theme’s accent.

  <!-- ![Large app icons in the Look preview.](docs/media/steps/look-large-icons.webp "Check the row height before leaving Settings.") -->

- **Google and Ask in the search bar:** On light themes, a deeper violet makes Ask easier to see. Show icons with shortcuts, icons alone or neither. In *Icon only*, hover over an icon to see its keys. Both shortcuts work even when you hide the icons.

  <!-- ![Google and Ask icons with their shortcuts beside the search.](docs/media/steps/release-1-6-0-tabs.webp "Choose whether to show the shortcuts.") -->

- **Clearer lists:** Headings, spacing and aligned text separate sections. Rows fade at the edges to keep text clear of the search bar and footer. With Increase Contrast, a line marks each edge. Rows and buttons no longer look pressed when you drag the pointer away.

  <!-- ![A partially visible row fades below the search field.](docs/media/steps/release-1-6-0-calm.webp "Text stays clear of the search bar.") -->

- **One layout everywhere:** Names, fields and titles start on the same lines on every screen. Small controls are easier to click, and empty tick boxes are easier to see in every theme.

  <!-- ![Files with Filters open. Documents is ticked and the other boxes are empty.](docs/media/steps/files-filters.webp "Boxes, names and titles each start on one line.") -->

- **Settings on cards:** Related settings share a card. In *Features* and *Extensions*, select a row to see its options. In a wide window, the options appear beside the list. *General* shows the app icon and version together. When you record a shortcut, you can see each key you hold down.

  <!-- ![General in Settings. The groups Call, Sound and macOS are on cards, and Leader key is selected.](docs/media/steps/release-1-6-0-cards.webp "The selected row stands out on its card.") -->

  <!-- ![Installed extension icons beside the list in Settings.](docs/media/steps/release-1-6-0-extensions-none.webp "Select an extension to see its settings.") -->

  <!-- ![The LX1 icon and version number above the update options.](docs/media/steps/release-1-6-0-version.webp "Check your version in General.") -->

- **Back to where you were:** Open Settings or the Store from the launcher, then close it with Esc, ⌘W or the red button. Your search and selected row are there when you return. Close the Store from Settings to return to the same tab.

  <!-- ![The launcher returns to the Notes search.](docs/media/steps/release-1-6-0-settings-return.webp "Close Settings to resume your search.") -->

- **Faster file search:** The search field responds faster as you type. Results for an earlier query no longer replace the matches for your latest one.

  <!-- ![A search for “hop dong” finds two PDF files with Vietnamese names.](docs/media/steps/files-results.webp "File matches update as you type.") -->

- **Long pages scroll:** Scroll through long forms, Quick Links, import previews and confirmations without losing the footer. On short screens, setup scrolls and the Settings footer stays in view. Drag the scroll bar in search results, Files or Emoji. Scroll sideways in wide extension layouts.

  <!-- ![The end of a long extension form with the footer fixed.](docs/media/steps/release-1-6-0-page-scroll.webp "Scroll down to the last fields.") -->

- **Text that fits:** LX1 measures letters in your chosen font before shortening a name or label. More of a name can fit beside its shortcut.

  <!-- ![A long address in the Quick Links editor at a larger text size.](docs/media/steps/release-1-6-0-link-scroll.webp "Scroll to read the full address.") -->

- **A picture for each situation:** A small illustration shows when a page needs an answer, has no results, is waiting or has hit a problem.

  <!-- ![The question before emptying the Trash, with a bin and a warning.](docs/media/steps/release-1-6-0-situation.webp "Review the question before you confirm.") -->

  <!-- ![An empty list with a picture and a suggestion.](docs/media/steps/release-1-6-0-situation-empty.webp "See what to try next.") -->

- **Restart confirmation:** A picture identifies the restart prompt. Cancel is selected first.

  <!-- ![A restart prompt with a display and a curved arrow.](docs/media/steps/release-1-6-0-restart.webp "Cancel is selected first.") -->

- **See what takes up space:** Before you remove an app, compare the sizes of its files in one bar and review each full path.

  <!-- ![A bar compares the sizes of three files before removal.](docs/media/steps/release-1-6-0-uninstall-sizes.webp "Review each path before you confirm.") -->

- **Try what’s new:** Select a row in *What’s New* to see a short demonstration. Press ↵ to try it.

  <!-- ![What’s New shows a note with a picture, a video and a checklist.](docs/media/steps/release-1-6-0-news.webp "Try the selected feature with Return.") -->

- **See how work goes:** Moving blue strokes show which task is running. A green tick means it finished and a red cross means it failed. In Storage, the box fills as the scan progresses.

  <!-- ![Backup Photos is running, Deploy Site finished and Sync Notes failed.](docs/media/steps/release-1-6-0-signs.webp "Each row shows its own progress.") -->

- **Updates say what to do next:** A symbol beside the version in *Settings* → *General* shows when LX1 checks for updates. If the check fails, the next line tells you what to try.

  <!-- ![The update status beside the version number and a prompt to check the network.](docs/media/steps/release-1-6-0-version-sign.webp "See how to retry a failed check.") -->

- **A sign while you wait:** In Ask, Translate, the Store and searches for files or Wi-Fi networks, two blue strokes appear after 0.4 seconds. The words stay in place.

  <!-- ![Two blue strokes follow “Looking for networks” in the Wi-Fi list.](docs/media/steps/release-1-6-0-waits.webp "Watch the message for progress.") -->

- **Progress on app icons:** A mark on the app icon shows when LX1 needs an answer, finishes or hits a problem. Once the app is in the Trash, only its outline remains. In the Store, an extension’s icon fills as it downloads.

  <!-- ![A green tick on the outline of the Fieldnote icon confirms the app is in the Trash.](docs/media/steps/release-1-6-0-uninstall.webp "The outline marks a removed app.") -->

- **Function results:** A running function highlights the latest line. If it fails, the error stands out. LX1 enlarges a short answer and tells you when a function prints nothing.

  <!-- ![A function reports “42 files moved” in large type.](docs/media/steps/release-1-6-0-result.webp "A short result fits on one line.") -->

- **Storage progress:** As files move to the Trash, marks beside the rows show which item is moving and which ones have finished. The progress bar shows one segment per item when space permits and groups them when space is tight.

  <!-- ![Storage shows completed items in green and the current item in blue.](docs/media/steps/release-1-6-0-cleanup.webp "Follow the move to the Trash.") -->

- **Time spent waiting for a rewrite:** Two strokes move beside your words while *Improve Text* waits for a reply. After ten seconds, the footer shows the elapsed time. VoiceOver announces when work starts, when it finishes and why it failed.

  <!-- ![Two strokes beside the first line in Improve Text and a wait of 12 seconds in the footer.](docs/media/steps/release-1-6-0-improve.webp "The timer appears after ten seconds.") -->

- **Find the edits:** A line follows the rewrite as it arrives. When it finishes, the line marks only the rows that changed. Use the scroll bar to review a long passage.

  <!-- ![A line marks two edited rows with the original words crossed out.](docs/media/steps/release-1-6-0-improve-changes.webp "Compare the edits in place.") -->

- **Read Monitor at a glance:** An icon shows the selected app’s activity. The CPU chart starts green, turns yellow at half your limit and turns red at the limit.

  <!-- ![Monitor shows Safari’s CPU activity with a line that changes colour as usage crosses the thresholds.](docs/media/steps/release-1-6-0-monitor.webp "Red means CPU use has reached your limit.") -->

- **Pictures in notes keep their place:** Notes reserves space for pictures and videos as they load so the text below stays put. A play button marks each video. A dashed frame names a missing file.

  <!-- ![A sunrise video with a play button above the dashed outline of a missing picture.](docs/media/steps/release-1-6-0-note-pictures.webp "A missing picture keeps its place.") -->

- **Clearer icons:** Icons distinguish text, links and pictures in Clipboard. You can use the keyboard while large pictures load. File placeholders, translation arrows and the leader key have new shapes too.

  <!-- ![Distinct icons beside copied text and links in Clipboard.](docs/media/steps/release-1-6-0-small-signs.webp "Spot a link before reading it.") -->

- **Bluetooth devices:** Icons distinguish keyboards, headphones, mice and speakers. A blue dot marks each connected device. LX1 reads device types only while the list is open and never saves them.

  <!-- ![Blue dots mark the connected keyboard and headphones above a mouse, speaker and gamepad.](docs/media/steps/release-1-6-0-devices.webp "See which devices are connected.") -->

- **Network and sound controls:** Wi-Fi uses one to three bars for signal strength and a lock for networks that need a password. Icons mark the active sound device and each duration in *Keep Awake*.

  <!-- ![Wi-Fi signal bars beside the network names and locks beside secured networks.](docs/media/steps/release-1-6-0-networks.webp "Compare signal strength before joining.") -->

- **Note and template icons:** Icons appear beside note titles in the list and floating search. Each built-in template has its own icon. Saved templates share one.

  <!-- ![A blank note offers five templates with an icon beside each name.](docs/media/steps/release-1-6-0-templates.webp "Choose a starting point for your note.") -->

- **Notification permission:** LX1 asks for permission only when you choose *macOS* notifications. If you decline, LX1 uses its own strip. The *Permission* row opens System Settings.

  <!-- ![The Permission row under the macOS notification choice.](docs/media/steps/release-1-6-0-notify-refused.webp "Open System Settings to allow alerts.") -->

- **New action sounds:** Short taps on wood signal actions. Moving through a list sounds quieter, especially when you hold a key. Choose *No sound* in *Settings* → *General* → *Sound* → *Actions* to mute them.

  <!-- ![The Actions setting in the Sound group in General.](docs/media/steps/release-1-6-0-sound.webp "Choose No sound to mute actions.") -->

- **See the direction of a translation:** Large letters identify the languages on each side. They shrink as you type. An outline on the empty target side means you need a download.

  <!-- ![Translate from Vietnamese to English with large letters behind both sides.](docs/media/steps/release-1-6-0-translate-letters.webp "Ăă to Aa.") -->

  <!-- ![The target language appears in outline until the download finishes.](docs/media/steps/release-1-6-0-translate-missing.webp "Download the language to translate.") -->

- **Faster typing in Notes:** Text appears faster as you type, even in very long notes.

- **Notes input sources:** Use your Mac’s input source shortcut in a note, in a floating note or during a Vim search. Launcher search and Vim commands use Latin keys.

  <!-- ![A note with Vietnamese text and accents.](docs/media/steps/release-1-6-0-notes-input.webp "Switch input sources while you type.") -->

- **Homebrew:** Start typing while Homebrew checks for updates. Search all installed packages, even if only the first 1,000 matches fit in the list. Compare versions side by side and copy an upgrade command without running it.

  <!-- ![Homebrew shows a package with an update beside its installed and available versions.](docs/media/steps/homebrew-list.webp "Check the versions before copying a command.") -->

- **Ports:** Spot services that listen only on this Mac. Before stopping a process, check its address. Ports asks for confirmation and checks the process again.

  <!-- ![Ports asks before stopping node on port 3000.](docs/media/steps/ports-confirm.webp "Check the process before you confirm.") -->

- **Blood Rush:** Compare your typing speed with your previous best for the same duration. A damaged score no longer stops the test.

  <!-- ![Blood Rush compares 85 words a minute with a previous best of 78.](docs/media/steps/blood-rush-result.webp "Compare tests of the same length.") -->

- **Extension pages on the web:** Browse screens and features in the [web Store](https://lx1.sh/store/). A scroll bar shows when more pictures are out of view. Authors can include three to five feature descriptions and up to six screens.

  <!-- ![Blood Rush and its typing test on the web Store page.](docs/media/steps/release-1-6-0-web-store.webp "Read about the extension on the web.") -->

- **Two new guides:** [Write a theme](https://lx1.sh/docs/themes/) explains how to choose colours for light and dark appearances. [Layout, space and type](https://lx1.sh/docs/reference/layout/) shows how LX1 fits text, icons and shortcuts into a row.

  <!-- ![The Write a theme guide shows how surface, ink and accent colours form the Night Shift theme.](docs/media/steps/release-1-6-0-docs.webp "Start with three colours.") -->

- **File dates in Storage:** If LX1 can’t tell when a file last changed, Storage shows no age and leaves it out of *Old Downloads*.

- **Clipboard recovery:** If you quit LX1 while *Improve Text* is copying or pasting, LX1 restores your previous clipboard contents before it closes.

- **Note titles:** Only the first line becomes the title. If you leave it blank, LX1 shows the filename instead of pulling in the second line.

  <!-- ![Tea time and Trip to Đà Lạt in the notes list.](docs/media/steps/release-1-6-0-note-title.webp "Titles stop at the end of the first line.") -->

- **Translate starts clean:** With *Use selected or copied text* on, Translate tries selected text first. If nothing is selected, it can use text you copied in the last 60 seconds, once per copy. It skips text you pasted into Translate or copied from a result.

  <!-- ![Translate opens with an empty editor and Vietnamese selected.](docs/media/steps/release-1-6-0-translate-empty.webp "Start a fresh translation.") -->

- **Status stays with its work:** A background task no longer puts its status on an unrelated search. Clear the search and press ⌘B to open a single task. If there’s more than one, you’ll see the Background list.

  <!-- ![A Notes search with no status from a background job.](docs/media/steps/release-1-6-0-search-badge.webp "The status belongs to the task.") -->

  <!-- ![A tick beside Backup Photos and its result in the footer.](docs/media/steps/release-1-6-0-function-badge.webp "Check the result on the task page.") -->

## 1.5.1

- **Keys in one place:** Every question, result and empty page now has its keys in the footer, also in Storage and *Uninstall Application*. A click on a key there does the same as pressing it, and a key shows only while it works.

  <!-- ![The review in Storage with Back, Delete and Move to Trash in the footer.](docs/media/steps/storage-review.webp "Click a key or press it.") -->

- **Join a secured Wi-Fi network:** In *Wi-Fi networks*, press ↵ on a secured network, type its password and press ↵ again. The launcher gives the password to macOS once and does not save it. For a network of work or school, ↵ opens the Wi-Fi settings of macOS.

  <img src="docs/media/steps/system-controls-password.webp" alt="The launcher asks for the password of the network Paper Garden." title="The password shows as dots." width="280">

- **The theme sets the Finder icon:** Choose a theme in *Settings* → *Look* to see its icon on a dark background in Finder. It stays after a restart and an update. An icon that you gave the app yourself stays as it is.

  <img src="docs/media/steps/release-1-5-1-logos.webp" alt="Five theme icons: Blood, Bone, Amber, Swamp and Vein, each on a dark tile." title="The logo changes with your theme." width="280">

- **No more blank pages:** When there is nothing to show, or the launcher waits for you or for macOS, an illustration and a message explain what is missing and what to do next.

  <!-- ![Eject disks has nothing to eject. The message says to plug in a drive, and the footer has Refresh.](docs/media/steps/release-1-5-1-empty.webp "It says what to do next.") -->

- **Storage review:** *Move to Trash* and *Delete* did nothing while the launcher still checked your files, and nothing said so. The footer now says *Checking…* until they work. The check is faster too: for 58 folders on one Mac it took 25 seconds instead of 98. You can go back while it runs.

  <!-- ![The review says that the launcher checks 12 items, and the footer says Checking.](docs/media/steps/release-1-5-1-checking.webp "The keys come when the check is done.") -->

- **Fixed:** The *Tab* key in the footer of *Improve Text* could not be clicked. In Storage and *Quick links* the footer offered *Open* when nothing was selected.

## 1.5.0

- **In the background:** A function goes on when you leave its page or close the launcher. After one second a row above the footer of the main list says how it goes. Press ⌘B to open it again. The row also tells about a disk scan, a clean-up and *Keep awake*. The words *Running*, *Done* and *Failed* now have the colour of your theme.

  <img src="docs/media/steps/release-1-5-0-background.webp" alt="The row above the footer says that Backup Photos is running, with its last line and ⌘B." title="The row goes away as soon as you type." width="280">

- **When it ends:** What failed or is done waits in the list until you look at it. If the launcher is closed, a strip tells you for six seconds, and a click opens the result. If you miss it, a macOS notification takes over when the work failed or took ten seconds or more. macOS asks you once whether the launcher may notify you, the first time work goes on with the launcher closed.

  <!-- ![The Background list over the main list. Deploy Site failed, Sync Notes is done and Backup Photos is running.](docs/media/steps/release-1-5-0-background-list.webp "⌘B opens the list when there is more than one.") -->

- **System commands:** Type `/sys` and press ↵ to see all 22 commands. Type there to filter them, or find them in the main list. Each row shows the current value when macOS provides it. Change the volume, hide the Dock or menu bar automatically, open AirDrop in Finder or eject a disk. The launcher asks before restarting, shutting down or logging out.

  <img src="docs/media/steps/system-controls-page.webp" alt="The System commands page shows current values beside commands." title="The value is at the right edge." width="280">

- **Wi-Fi, Bluetooth and sound:** Choose an open network and confirm to join it. Secured networks you’re not connected to point to the Wi-Fi menu of macOS. Connect a paired Bluetooth Classic device or choose a speaker or microphone. macOS asks for access when you open the network or device list, not before. The launcher never asks for a network password.

  <!-- ![Nearby networks with the current network marked.](docs/media/steps/system-controls-wifi.webp "The network you are on is marked.") -->

- **Refresh in ⌘K:** *Scan again* looks for networks once more, and *Refresh* reads the devices or disks again. Both also work with ⌘R.

  <!-- ![The actions for an open network: Join and Scan again.](docs/media/steps/system-controls-menu.webp "Each shortcut also works without the menu.") -->

- **Keep awake:** Keep your Mac from going to sleep for 15 minutes to 2 hours, or until you stop it. The display can still sleep. Automatic updates wait until it ends.

  <!-- ![Keep awake duration choices.](docs/media/steps/system-controls-awake.webp "Choose when it ends.") -->

- **Your own set of commands:** In *Settings* → *Features*, open the *System commands* row to see every command below it. Turn off the ones you do not need, or give one a shortcut that works in any app. None has a shortcut until you set it.

  <!-- ![The System commands row is open in Features, with a switch and a shortcut on the row of each command.](docs/media/steps/system-controls-settings.webp "A command that is off releases its shortcut.") -->

- **Storage:** Type `/storage` to see your folders as a map of the disk. The larger the tile, the more it takes, and the tiles resize while the launcher counts. Caches, build output and logs that come back by themselves start ticked. The scan starts at once and does not ask where to look: it reads your home folder first and then the rest of the disk, never what is in a file. What macOS keeps from the launcher shows as *Not read*. In our test on one Mac this took about 35 seconds.

  <img src="docs/media/steps/storage-map.webp" alt="Storage shows the folders on the disk as a map with Code as the largest tile, and a list of what is safe to clear." title="Open a tile with ↵ to look inside." width="280">

- **Clear what you ticked:** Press ⌘⌫ to look at every item once more, then again to move them to the Trash. ⌥⌘⌫ deletes them for good after a second yes. An item that changed or is open in an app stays where it is.

  <!-- ![The review lists each item with its folder and its size.](docs/media/steps/storage-review.webp "Nothing goes before you have seen this list.") -->

- **A clean-up that was cut short:** If you quit the launcher in the middle of a clean-up and the item it was at stayed in part, the launcher says so the next time it starts, and where to look.

  <!-- ![The launcher says that the last clean-up was cut short, and where the item may be.](docs/media/steps/release-1-5-0-cut-short.webp "You see this once.") -->

- **Uninstall without the Trash:** In the review of Uninstall Application, press ⌥⌘⌫ to delete the app and the files you chose for good. The launcher asks once more, and there is no undo. An app that needs your password can still only go to the Trash.

  <!-- ![The launcher asks before it deletes Fieldnote for good.](docs/media/steps/uninstall-delete.webp "The second question says what cannot come back.") -->

- **A larger logo:** The theme icon sits over the corner of the launcher instead of in a small square beside the search. Its sign still says how a function, a scan or a clean-up goes, and a click on it opens the result.

  <!-- ![The logo sits at the top left corner of the launcher, beside the search.](docs/media/steps/release-1-5-0-mask.webp "It takes no room from the list.") -->

- **Logo position and size:** Put it on the corner, whole inside the search bar, or hide it, and make it small, medium or large. Choose during setup or in *Settings* → *Look*, where the preview shows it at its real size. When it is hidden, its sign comes only when there is something to tell. It is the same on every screen: Ask, Uninstall Application and floating notes follow both settings, and the box of Improve Text shows it where you type.

  <!-- ![Look previews the medium logo inside the search bar.](docs/media/steps/look-mascot.webp "The line below each row says what you get.") -->

- **Undo in notes:** If you closed a note by mistake, open it again and press ⌘Z. The launcher keeps the last steps and the caret of 12 notes until you quit, in memory only.

- **Missing icons:** With a few hundred apps, icons at the end of the list could stay empty. They now load as you come near them. The tick or cross of a function no longer goes missing on its page either.

- **Permissions:** If a system command or Storage needs access that is off, the launcher opens the right page of System Settings with a card under it. The card says what to turn on and follows the window. When access is on, you are back where you were. The launcher never repeats a command by itself.

  <!-- ![The card for Storage asks you to drag the launcher into the Full Disk Access list.](docs/media/steps/permission-full-disk.webp "The card for Storage. Drag the tile into the list above it.") -->

- **Questions from macOS:** The launcher stays open while macOS asks for a permission, such as whether the launcher may control Finder. After your answer the same list has the keyboard again, with your selection and what you typed.

## 1.4.1

- **Monitor:** Uses far less of your processor and memory while it is open. The bars under the apps no longer slide after each reading, which made the launcher redraw at the full rate of your display. It now updates every 5 seconds, as Activity Monitor does. Choose 1 or 2 seconds in Settings → Features → Monitor.

  <!-- ![Monitor lists apps with a sticker for the page and a bar for the CPU of each app.](docs/media/steps/monitor-list.webp "Monitor now rests between two readings.") -->

- **New icons:** Every feature and settings page has a colourful sticker of its own: a spray can for Improve Text, scissors for Snippets, an amp knob for General. The Features tab in Settings has one too.

  <!-- ![The Settings window with a sticker on each of its six tabs.](docs/media/steps/settings-index.webp "Each tab and feature has its own sticker.") -->

- **Functions:** The icon of a function goes down like a key when it starts and three lights run on it. It comes back up with a green tick when the function is done, or a red cross when it failed. The logo beside the search wears the same sign on every page, and the strip shows it when the launcher is closed.

  <!-- ![Three functions: one with running lights, one with a tick and one with a cross.](docs/media/steps/release-1-4-1-functions.webp "The word at the end of the row says the same as the icon.") -->

- **File icons:** Files and folders show the icons they have in Finder.

  <!-- ![Search results for lisbon tr with the macOS icons of a PDF, a table, a picture and a film.](docs/media/steps/release-1-4-1-files.webp "A PDF, a table, a picture and a film, each with its icon.") -->

- **Sizes:** One choice sets the window, icons and text together. Small is 600 × 480 pt with 24 pt icons and 13 pt text, medium 720 × 560 pt with 32 and 14 (the default), and large 860 × 680 pt with 40 and 16. Text size and icon size can still be changed on their own, and *Custom* still lets you drag the window. A window that was huge keeps its size as a custom one. If you chose a size, text size or icon size before, that choice stays, with the new measures for its name.

  <!-- ![The Size row in Look with Medium chosen.](docs/media/steps/look-size.webp "Choose once, or change text and icons on their own.") -->

- **Search illustration:** It no longer takes a row under your results. It comes up when a list is empty, with what is missing and what to do next. The setting to hide it is gone, since nothing is in the way any more.

  <!-- ![A search without results. An illustration appears above the footer beside Nothing called zxqv.](docs/media/steps/release-1-4-1-empty.webp "Press Tab to send the same words to Google or Ask.") -->

- **A new version:** When one is ready, a row above the footer says so. Press ⌘U to install it.

  <!-- ![The main list with a row above the footer that offers version 1.4.2.](docs/media/steps/release-1-4-1-update.webp "The row goes away as soon as you type.") -->

- **Settings:** The search field is in the middle at the top, and the title of the window is gone. The row you are on is a flat colour in Settings, also when the launcher is glass.

  <!-- ![The Shortcuts page of Settings with the search field in the middle of the top bar.](docs/media/steps/settings-shortcuts.webp "Click the field or press ⌘F to search.") -->

- **Words:** Names, labels and buttons start with a capital. Titles, the page you are in and the selected row are bold. Descriptions and folders are italic.

- **Found letters:** Adjacent letters share one mark instead of a box each. If you skip letters, the marks form as few pieces as they can. Words typed in another order than in the name are all marked, and accents in file names stay on their letters.

- **AI account:** ChatGPT and Claude have their own marks beside their names.

- **App icons:** They are in full colour unless you choose otherwise in Settings → Look.

- **Blurry pictures:** The logos and icons are drawn at the exact size they have on screen, and a list no longer rests between two pixels. Safari’s icon no longer has the arrow of an alias.

- **Web and docs:** The guides, their films and the README show the new icons, sizes and words. This page shows a picture of what changed.

## 1.4.0

- **Settings:** Settings open in a window of their own, with tabs for general, look, features, shortcuts, extensions and your AI account. Features and extensions are tables with their switches and shortcuts. All shortcuts are on one page over a keyboard that shows which letters are taken. Press ⌘F to find a setting.

- **Translate:** Select or copy text in any app, then press ⌥T. If nothing is selected, the launcher uses what you copied last. Languages you have installed get ready ahead of time, so the first translation comes sooner. Password fields and copies marked as passwords are skipped. The translation lies on its own plate, each message appears on the side it is about, and the language the launcher finds is shown next to Detect.

- **Vim in notes:** A note opens ready to type. Press ⌘/ to turn Vim on or off. The bar under the note shows the shortcut and the mode. Select letters with `v` or whole lines with `V`, then delete, copy or replace them. Typing with Telex and VNI works in Insert mode.

- **Launch at login:** Choose it during setup or in Settings → General. It is on for new installations and stays off when you upgrade.

- **Long notes:** A note longer than its window shows a scrollbar, as Settings does.

- **The bar under a note:** It no longer shows where the file is. It still says when a note is not saved. To get the path, select the note in the list and press ⇧⌘C.

- **Shortcuts in the launcher:** The row of a feature, function or extension shows its shortcut in place of its description. Without a shortcut it still says what it is.

- **Icons and rows:** App icons are larger: small is 24 pt, medium 30 pt (the default) and large 36 pt. The built-in icons and the face beside the search now match them, rows have more space, and the numbers before the names are gone. ⌘1 to ⌘9 still open the first nine rows. Choose a size during setup or in Settings → Look.

- **Window size:** Each size is one step larger: small is 560 × 520 pt, medium 680 × 620 pt (the default), large 800 × 720 pt and huge 920 × 820 pt. A custom size stays as it is.

- **Selected row:** The row you are on is a rounded piece of Liquid Glass in every list, menu and form. On a solid background, in Settings → Look or in macOS, it is a flat colour. *Selection colour* is *simple* and neutral at first. Choose to match the row to your theme, during setup or in Settings → Look. It needs macOS 26 for the glass.

- **Glass:** Colours behind the launcher and floating notes shine through, as behind a macOS notification. They are blurred enough that text behind them no longer distracts from yours.

- **Scrolling:** Lists fill the window down to the footer and stop where you leave them. Before, they kept a row free at the end and jumped to the next whole row.

- **Open apps:** A dot under the icon marks an app that is open, as in the Dock. The word at the end of the row is gone. VoiceOver still says it.

- **Pinned:** What you keep at the top is now called pinned. Press ⌘P to pin or unpin. Everything you had in favorites is still there.

- **Emoji:** The grid opens with every emoji in place, and stays full while you scroll and search.

- **Desktops and full-screen apps:** The launcher stays open and keeps the keyboard when you switch desktops, also to one with a full-screen app. A click in a different app still closes it.

- **Accessibility:** The button in Settings → General opens System Settings with a card below it. Drag the launcher from the card into the list. If you turn the permission off later, the row says so.

- **Actions:** In ⌘K, Tab changes the shortcut of the row you selected and ⌘, opens its settings. Rows stay readable while you hold Ctrl to move with J and K.

- **Ask:** With only ChatGPT connected, Tab sends your follow-up. It no longer asks for a Claude key.

- **Extensions:** Checking for updates says that it is looking, then tells you when you have the newest version or why it could not check.

- **CPU and memory:** The launcher rests fully about ten seconds after you close a floating note. Reading large copied pictures takes far less memory. A screen you leave lets go of its pictures, lists and text, and closing the launcher clears what was open in it.

- **Uninstall Application:** You can now remove almost any app that is not running, including Google Chrome, apps from the App Store and renamed copies of an app. macOS asks for your password when an app needs it. The launcher keeps all related files when it cannot be sure whose they are. If the app is open, *Quit and Continue* quits it and goes on. Messages now stand in the middle of the window with the app’s icon, say what happened and offer the next step.

- **Web and docs:** The home page, the guides and the README show the new launcher and Settings. Every step in the guides has a new picture.

## 1.3.1

- **Keyboard focus:** If the launcher opens without keyboard focus, it tries once more. It stops if you close the launcher or switch to another window or app.

- **Colour styles:** Choose Graphite, Espresso or Carbon during setup or in Settings → Look. Graphite is the default. Switch styles without changing the logo. The launcher background is now free of dots.

- **Notes and actions:** Code blocks distinguish function calls, types, strings and numbers. Destructive confirmations use a warning colour independent of your theme.

- **Web:** The setup and Settings guides show how to preview a colour style. The README shows all five logos and their launchers.

- **Uninstall Application:** A missing Info.plist in an unrelated app no longer blocks removal of the selected app. The launcher keeps all related files when it cannot rule out another copy.

## 1.3.0

- **Five themes with matching icons:** Open Settings → Look and switch between Blood, Bone, Amber, Swamp and Vein. Each theme has its own punk sticker in the launcher and its own application icon while the launcher runs. Finder keeps the Blood icon.

- **Launcher:** Compact shows results as soon as you type. The selection moves without leaving a trail, and the divider stays still when you open Settings. Try the new Razor icons and sounds.

- **Monitor:** Compare CPU, memory or disk use by app. The busiest app gets the longest underline. The colour changes at half the threshold and again at the threshold.

- **Emoji:** Larger emoji have more space between them. Press Ctrl+H to move left or Ctrl+L to move right without changing your search.

- **Store:** Blood Rush, Homebrew and Ports have new icons in the Store and in search results.

- **Settings:** Step past the last choice to return to the first, or go left from the first to reach the last.

- **Uninstall Application:** Type `uninstall` and choose an app. Only the app is selected by default. Review related files one by one or select all reviewed files. Nothing moves to the Trash until you confirm.

- **Window size:** In Settings → Look, choose Custom to move and resize the launcher. Press ↵ to save both changes or <kbd>Esc</kbd> to undo them.

- **Scrolling:** Lists and notes follow wheel and trackpad input directly, including when you reverse direction. Keyboard navigation still glides.

- **Actions:** Open ⌘K, highlight a configurable action and press <kbd>Tab</kbd> to change its shortcut. Choose Settings to open preferences without running the action.

- **Translate:** The launcher remembers the languages you choose in Translate or Settings. Press ⌘1 to change the source or ⌘2 to change the target. Choosing the language on the opposite side swaps the pair and keeps your text. With text ready, translation starts as soon as you choose. Only the shortcut reads a selection. If the launcher needs Accessibility access, open System Settings or continue without the selection.
- **Notes:** Switch between basic typing and Vim mode. Add a language such as `python` to a Markdown code block for syntax highlighting. Move the cursor outside the block to see its language badge.
- **Floating notes:** Notes open in floating windows by default on new installations. Upgrading keeps your setting.
- **Functions:** Each run starts with empty text fields and the first option in each dropdown.

- **Website:** Try the launcher on the home page. Type a query, pick a result and switch between the five themes.

- **Docs and Extensions:** Find a guide in the Setlist sidebar without losing your place in the article. Choose **Key names** to read shortcuts in Docs, extension guides and this changelog. JSON examples are formatted for reading. **Copy line** keeps each protocol message on one line.

## 1.2.1

- **Translate:** Type in the left pane and press <kbd>Return</kbd> to copy the finished translation. Click either language name or press ⌘1 or ⌘2 to search the languages available on your Mac.
- **Offline languages:** Choose Download in Translate to get missing language packs through macOS. Once they’re ready, the launcher translates the text you already typed.
- **Actions:** If a translation finishes while the actions menu is open, the selected language action stays selected.
- **Memory:** The launcher releases cached text textures when its windows stay hidden, keeping them ready for quick reopens.
- **Docs:** On a phone, tap a heading in **On this page** to jump to that section.

## 1.2.0

- **Translate:** Translate Vietnamese and English on your Mac. Type in the panel or select text and use ⌥T if available. Choose a different shortcut in Settings.
- **Custom window size:** Choose Custom in Look and drag a corner or edge. The dimensions update as you drag. Press <kbd>Return</kbd> to save or <kbd>Esc</kbd> to cancel.
- **Shortcuts:** If registration fails, the launcher keeps your previous shortcut and shows a warning.
- **Settings:** With a Look control selected, Backspace resets it without deleting your search text.

- **Live preview:** In Settings → Look, the preview stays below the controls as you scroll. Try a change without closing Settings.
- **Glass:** The launcher no longer draws two white outlines around the window.
- **Glass Glow:** Turn on Glow in Settings → Look to light the window edges in your theme colour. Glow is off by default. Switching to Solid hides it without changing your preference.
- **Improve Text:** The text sits directly on the panel instead of in a black box. The illustration has its own space beside the text.
- **Search illustration:** Keep the animation, show a still engraving or hide it to fit more results.
- **Compact pour:** Turn off the falling blood in Look → Motion to reveal results immediately as you type.
- **App icons:** Choose grayscale, colour on selection or full colour in the launcher and Monitor. Pick small, medium or large icons (16, 18 or 22 pt).

Your existing settings stay the same. The defaults are an animated illustration and medium icons that show colour on selection.

## 1.1.4

- **Settings search:** Find settings by section, description or option. Search for “sound”, “volume” or “âm thanh” to see the sound setting in General. Press → to focus the result without changing it.
- **Safer clicks:** Clicking a label or the gap between options now selects the row without changing a setting. Click the control to make a change. The left and right arrows now step in the direction you click.
- **Clearer selections:** Full and Compact layouts and window sizes keep a brighter, thicker outline on Glass and Solid. Unselected themes and emoji skin tones are dimmer.
- **Fonts:** After a Settings search, the font arrows work through the font list. Closing the font picker keeps you on the Look page.

## 1.1.3

- **Reopening the launcher:** Fixed a pause of up to a second when you closed the panel and immediately opened it again.
- **Monitor:** The launcher now checks processes in small batches so you can keep using the panel while it collects a reading.
- **Settings:** A slim scrollbar shows when there's more to read. Long pages such as General and Shortcuts start at the top when you switch pages.
- **Compact mode:** Glass now covers the search bar. The drops stay hidden until you type and disappear when you clear the search.
- **Memory:** The launcher releases temporary strings after reading preferences and loading icons and images.

## 1.1.2

- **Updates:** The launcher checks for new versions every 15 minutes instead of once a day.
- **The intro:** If you haven't seen it yet, it appears the next time you open the launcher, even after an update. Search for *onboarding* to see it again.
- **What's new:** An update keeps the row at the top of the list if you haven't read it yet.

## 1.1.1

- Fixed a bug where *update now* put the old version back even though the new version worked.

## 1.1.0

- **A guided first start** on a new Mac: The launcher shows its name, you choose the shortcut that opens it and try it in the dark, and you say where it may look for files. Skip any of it with <kbd>⌘S</kbd>. Nothing is lost: what you skipped waits on top of the list.
- **Import from Raycast**: choose a quick links or snippets file, or a folder of scripts. Check the preview before pressing <kbd>↵</kbd>. Press <kbd>⌘Z</kbd> on the result to undo. The launcher links to scripts and leaves the originals in place.
- **Import on the quick links page**: a link whose name the launcher already has is now left out and counted. Before, a different address came in as a second link with that name.
- **Linked functions**: The launcher runs the script by its real path. It looks for relative folders and nearby files beside the script, not beside the link.
- **Snippets**: type `/snippets` to save text you use often or import a list from a file. Find a snippet by name or keyword and press <kbd>↵</kbd> to paste it.
- **Fill in while you type**: type a keyword such as `;ty` in any app, and the text of its snippet takes its place. It is off until you turn it on, because the launcher then hears the keys you press in every app. It never saves or sends them.
- **Calculator**: type `12*7`, `80 + 10%` or `5 km in miles`. The list shows the expression and its result. Press <kbd>↵</kbd> or use *copy result* in <kbd>⌘K</kbd> to copy what the row shows.
- **Emoji and symbols**: type `/emoji`, then search in English or Vietnamese, with or without accents. Press <kbd>↵</kbd> to paste or <kbd>⇧⌘C</kbd> to copy. The last 16 you pasted appear first. Choose a skin tone in settings.
- **System commands**: lock the screen, sleep or empty the Trash. The launcher asks before it empties anything.
- **Glass**: the screen behind the launcher glows through it, and words stay easy to read. Pick *glass* or *solid* in settings, under *look*. With Reduce Transparency or Increase Contrast on in macOS, the launcher is solid.
- **Links in notes**: a task box or an earlier bracket no longer turns the words before a link into part of it.
- **Quick links with VoiceOver**: in `/links`, each row says its name and whether it is selected.
- **Typing in notes**: pasting or pressing Space no longer drops the word you are composing with an input method such as Telex. Undo takes back a paste without taking back the words you typed.
- **Moving through notes**: after typing, composing or pasting, ↑ and ↓ start from the caret's new column.
- **Google and ask as tabs**: type anything, and both stand at the end of the search bar with their shortcuts. Press <kbd>⌘G</kbd> or <kbd>⌘J</kbd>, or click a tab, and your text goes there at once. After five uses of a shortcut its tab is only an icon; hold <kbd>⌘</kbd> to see the keys again.
- **Functions**: scripts of your own that you run by name. The launcher asks for what they need and shows what they print. The launcher also runs scripts made for Raycast's Script Commands. The first line must say what runs the file, and the launcher skips `icon` and `refreshTime`. Type `new function` to make one, or read [Write a function](docs/functions.md).
- **A key you hold counts once** where it would confirm, delete or force quit. Holding <kbd>⌘⌫</kbd> asked and said yes in one go, and deleted one clip after another.
- **Fewer files in the list**: the five best stay, and three when apps, links or notes fit too. Files inside a code project come after your own, unless you changed them this week, and so do folders, unless you type the name of one. Pick *few*, *usual* or *all* in settings, under *files*.
- **All files on one page**: press <kbd>⌘F</kbd>, then tick what you want by date, type or folder. Tick a folder or a type twice to leave it out.
- **You say where the launcher looks for files**: your home folder without Desktop, Documents and Downloads, all of it, only folders you choose, or nowhere. The launcher asks once. Until you answer, it goes on as before. A folder outside your home is compared with the disk each time you open the launcher.
- **Settings find a page by its name first**: type `notes`, and the page of notes stands above the pages that only mention it.

## 1.0.0

The first release. Open apps and stop the one using too much CPU.

- **Search** apps, settings, actions, quick links, extensions, note names and files in one list. Pick something once, and the same letters bring it to the top. It forgives a wrong letter, and finds Vietnamese with or without accents.
- **Monitor** what eats your CPU, memory and disk, and force quit it.
- **Clipboard** history for text, links, colours and images. Off until you say yes.
- **Improve** the text you selected in any app, with your own ChatGPT plan.
- **Ask** a question in the panel, with your ChatGPT plan or a Claude API key.
- **Notes** in Markdown, on a page or floating above apps, saved as files in a folder you own.
- **Extensions**: lists, pages and forms from a small program in any language, each with a shortcut and a page in settings.
- **Extension store**: extensions that a person has read, installed with one key and updated on their own.
- **Sound**: short sounds as you move, open, save and delete. Choose *no sound* in settings to turn them off.
- **Updates**: a new version installs itself while nobody uses the launcher, and shows what it brought the next time you open it.
- **Look**: five themes, two layouts, and any font on your Mac.

Open the `.dmg` and drag the launcher to Applications, or run `brew install --cask louishuyng/muoi/muoi`. You need Apple silicon and macOS 15 or later.

Not in it: snippets, a calculator, window management, sync, and search inside files.
