# Monitor and force quit

Press <kbd>⌥M</kbd> from any app, or type `/monitor`, to see which running apps are using CPU, memory or disk. Type the app’s name to find it.

![Monitor lists apps by CPU use, with Safari selected.](media/steps/monitor-list.webp "Select an app to see its CPU use.")

## Read the list

CPU shows how much processor time the app is using. Memory shows how much memory it holds. Disk shows the rate of reads and writes, not the space the app occupies. A CPU value of *…* means Muỗi needs another reading.

> [!TIP]
> CPU is the initial sort. Press <kbd>⌃S</kbd> to cycle through CPU, memory and disk. Press <kbd>Tab</kbd> to cycle through *all apps*, *high cpu*, *high memory*, *using disk* and *idle*. Muỗi does not reorder the list while the action menu is open.

The underline shows the resource you sort by. The busiest app sets the longest line. Teal means below half the threshold, amber means at least half, and coral means at or above it. CPU and memory use your Monitor settings. Disk uses 100 KB/s. The outline marks the selected app.

## Compare with Activity Monitor

Select an app and check *processes* in its details. Muỗi adds up CPU time and physical memory footprints for the processes macOS attributes to that app. A row for one process in Activity Monitor can therefore show less. Muỗi skips processes it cannot read or match to a listed app.

For CPU, compare the same group of processes over the same interval. Muỗi updates every second by default. Activity Monitor defaults to five seconds. Choose **View → Update Frequency** in Activity Monitor to [change the interval](https://support.apple.com/en-ae/guide/activity-monitor/actmntr2224/mac). Short spikes can still fall into different samples.

## Stop an app

Save your work first if the app still responds. Select it and press <kbd>⌘K</kbd> to see its available actions.

| Action | Default key |
|---|---|
| Add to or remove from favorites | <kbd>⌘P</kbd> |
| Show in Finder | <kbd>⌘↵</kbd> |
| Copy path | <kbd>⇧⌘C</kbd> |
| Quit normally | <kbd>⌃Q</kbd> |
| Force quit | <kbd>⌃⇧Q</kbd> |

> [!WARNING]
> If normal quit fails, press <kbd>⌃⇧Q</kbd> once. When Muỗi says *again, unsaved work is lost*, check the app name before pressing it again. The second press is confirmation. If *force quit* is missing, check that the selected app is still running and that *force quit* is enabled.

![Monitor’s action menu warns that unsaved work is lost.](media/steps/monitor-confirm.webp "Check the app name before confirming.")

Monitor’s defaults are 20% for *high cpu from*, 1 GB for *high memory from* and 1 second for *update every*. You can change these and the shortcuts in settings.
