# See what fills the disk and clear it

Type `/storage`, or search for *disk*, to see what takes the space on your Mac. LX1 draws your folders as a map: the larger the tile, the more it takes. Caches, build output and logs that come back by themselves start ticked. Nothing goes before you have seen the list and said yes.

![Storage shows the folders on the disk as a map with Code as the largest tile, and a list of what is safe to clear.](media/steps/storage-map.webp "The larger the tile, the more it takes.")

## What it reads

LX1 starts as soon as you open Storage. It reads your whole home folder first and then the rest of the disk: `/Applications`, `/Library`, `/opt`, `/usr/local`, `/private` and the shared folders in `/Users`. It reads names, sizes and dates, never what is in a file.

macOS asks once each for Desktop, Documents and Downloads. The scan goes on with everything else while you decide. A folder you decline counts as *Not read*, and you can change that later in System Settings → Privacy & Security → Files and Folders.

The map is full from the first moment, and its tiles make room for each other while LX1 counts. The percentages are of what it has found so far. In our test on one Mac the home folder and the rest of the disk took about 35 seconds. A slow disk takes longer. You can open, tick and clear each place as soon as it is counted, or close the panel and come back. Press <kbd>⌘.</kbd> to stop it.

What LX1 finds outside your home folder, and in `Library` beside caches, logs and developer files, is there to look at only. It cannot be ticked.

## Look inside

Move over the map with the arrow keys and press <kbd>↵</kbd> to open a tile. Go as deep as you like, down to single files. <kbd>⌫</kbd> goes back one step. Under the map you see the path of the tile you are on.

A tile that is too small for its name shows its picture and its share. Folders under about 2% share one tile, such as *414 small items*, and <kbd>↵</kbd> opens it too. A line in your accent colour at the lower edge says how much of a folder is ticked.

![The project shop-app opened in the map, with node_modules ticked.](media/steps/storage-inside.webp "Open a tile to see what is in it.")

| Key | What it does |
|---|---|
| <kbd>Tab</kbd> | Move between the map and the list under it |
| <kbd>Space</kbd> | Tick, or take a tick back |
| <kbd>⌘F</kbd> | Filter by kind, size, age and folder |
| Letters | Find a file by name in the place you have open |
| <kbd>⌘↵</kbd> | Show it in Finder |
| <kbd>⌘⌫</kbd> | Review what is ticked |
| <kbd>⇧⌘A</kbd> | Untick all |
| <kbd>⌘R</kbd> | Scan again |

Files too small to matter share one row, so that the list stays under 8 MB of memory. The row says how small they are.

## What LX1 suggests

| Group | Starts ticked | What it is |
|---|---|---|
| Caches | Yes | What apps keep in `Library/Caches`. They fill it again when they need to |
| Build output | Yes | `node_modules` beside a `package.json`, `target` beside a `Cargo.toml`, and what Xcode built |
| Package caches | Yes | Downloads of npm, Cargo and Homebrew |
| Logs | Yes | What apps write to `Library/Logs`. A log anywhere else may be yours, so it is not here |
| Large files | No | Over 4 GB each |
| Installers, old downloads | No | In Downloads. Old means not changed for 6 months |
| Old Xcode files | No | For iPhones and simulators you may still use |
| dist folders | No | `dist` beside a `package.json`. Check first that your project can build it again |

If you take the tick from one of these groups, the next scans leave it without one, until you tick it again or quit LX1.

A cache or a build that an app has open is not ticked, and its row names the app. LX1 shows some things and never clears them: the history of a project, such as `.git`, the libraries of Photos, Music and TV with their films and songs, also in a folder you moved or named yourself, apps, and the settings of your tools. For an app, use [Uninstall Application](list.md#uninstall-an-application), which finds its files too.

A folder that holds something kept only in iCloud does not go as a whole, because that part would go from iCloud too. You can still tick what is on this Mac in it. The same is true for a folder around the history of a project, also when that history is deep inside a `node_modules`.

## Clear what you ticked

1. Press <kbd>⌘⌫</kbd>. LX1 lists the items and looks at every file in them once more. Until that is done, the footer says *Checking…* and nothing can go. <kbd>Esc</kbd> stops it.
2. Untick what you want to keep.
3. Press <kbd>⌘⌫</kbd> again to move the rest to the Trash.

![The review lists each item with its folder and its size.](media/steps/storage-review.webp "Nothing goes before you have seen this list.")

Right before each item goes, LX1 checks that it is still what you reviewed. One that changed, or that an app has opened since, stays where it is, and the result says why. <kbd>⌘.</kbd> stops after the item it is at.

> [!NOTE]
> What is in the Trash still takes its space. Until you empty it, you can drag items back out. The result offers to empty the Trash as the last step, and LX1 then measures how much is free.

To skip the Trash, press <kbd>⌥⌘⌫</kbd> in the review, and once more to confirm. There is no undo. Each review starts with the Trash again.

If your Mac loses power in the middle of a clean-up, look next to the original for a folder called *LX1 Recovery*. The item is in it, whole or in part. If you quit LX1 during a clean-up, it first finishes the item it is at. When that item could not be cleared or put back, *The last clean-up was cut short* waits above the footer of the main list at the next start, until you open it.

## Leave it running

A scan and a clean-up go on when you leave Storage or close LX1. A small sign in the Storage header shows how its own work is going. When you leave, clear your search to see progress in the row above the footer, then press <kbd>⌘B</kbd> to go back. If one ends while LX1 is closed, you hear of it as with a function [in the background](functions.md#leave-it-in-the-background), with totals and never the name of a file.

What you ticked waits for you for 12 hours, and then LX1 forgets it. If you only looked and ticked nothing yourself, the map stays for 15 minutes after you leave, so that you can come back without a new scan. After a clean-up, LX1 measures only what it touched again. Press <kbd>⌘R</kbd> to scan everything.

If you remove a drive during a clean-up, it stops. What was not reached is not counted as cleared.

If you turn Storage off in Settings, a scan stops and LX1 forgets what it found. A clean-up ends after the item it is at and tells you what it did.

## The part that is not read

macOS keeps Mail, Messages, iPhone backups and the data of many apps closed. When the scan is over, the map shows what is left as *Not read*, a tile with stripes at the right. To see how large they are, open that tile and press <kbd>↵</kbd> on *Open System Settings*. Everything else works without it. LX1 clears nothing in there, because each app looks after its own.

System Settings opens at *Privacy & Security* → *Full Disk Access*, with a card under the window. Drag the LX1 tile from the card into the list, or click *+* and choose LX1. Turn on the switch. If macOS asks, choose *Quit & Reopen*. LX1 returns to Storage.

![The card for Storage has a tile of LX1 to drag into the Full Disk Access list.](media/steps/permission-full-disk.webp "Drag the tile into the list above it.")

The space that macOS shows can differ a little. Snapshots hold some space for a while after you delete something, and a file with several names counts once. Copies that share their space on the disk, as Finder’s *Duplicate* makes them, count in every folder, so the folders can add up to more than the disk holds.
