# Motion

## Selection and scrolling

Show the result of a key press in the first frame. Return acts on the new selection immediately. Never queue an animation between views.

- [List selection](../src/look/flood.blood) draws one highlight at the selected row. On glass, [a glass of macOS](../app/RowGlass.m) lies under it and moves in the same frame as the words. When the Actions menu takes focus, the row behind it turns a faint grey.
- [Scrolling](../src/look/scroll.blood) follows the wheel or trackpad directly and rests where it is left. Keyboard scrolling uses a short glide (90 ms, no bounce) to keep the row in view. The highlight stays with the row. A row that the edge cuts is faint, at rest too, and its strength follows how much of it shows, so it never blinks.
- The [emoji grid](../src/emoji/emoji_motion.blood) and [search tabs](../src/panel/tabs.blood) mark the current choice without a trail. Switching views replaces the contents directly.
- In [compact layout](look-and-sound.md#use-the-compact-bar), typing shows results immediately. Clearing the search collapses the list. Keep the top edge fixed.

- The [map of Storage](../src/storage/disk_map.blood) is the one place where opening something moves. The tile goes down like a key (70 ms), grows to fill the map (230 ms), and what is in it appears from small to large (190 ms each). Going back takes 220 ms. The next key acts at once, also in the middle of it. While a scan counts, the tiles get new sizes at most every 400 ms and move there in one calm step. Two change places only when one is over 10% larger, and a new division of the map has to be worth each tile that travels for it. The map has no gap in any frame, because the new one lies under the tiles on their way. Reduce Motion skips all of this, and the map is as full.

Use the theme’s accent. Stop requesting frames when motion settles. Check macOS Reduce Motion when the panel opens and skip the glide when it’s on.

## Feedback

The [sign of work](../src/look/work_sign.blood) is two blue strokes that go from left to right, each in 3 s, the second half a round behind. They fade in at the left and out at the right, and both are always whole: never clip them. When the work ends, a tick or a cross is drawn in 200 ms, and after that nothing is drawn again.

[One clock](../src/panel/signs.blood) moves the sign every 33 ms. It only paints the two strokes in their new place, without drawing the window again. In each window one sign moves at most. If several things run, the selected one moves, or else the first, and the strokes of the others stand still. Nothing moves while the launcher is closed.

A page that waits has the sign where the eye already is: after the words that say what it waits for, at the end of the search bar, in a row, or in the corner of an app’s icon. It comes 400 ms after the wait began, so a short wait never shows it. [`seat_in`](../src/panel/waits.blood) names the place for each window. That place is free from the first frame, so no word moves when the sign comes, and words with a sign lose their “…”. While a page has the sign, the one beside the logo stands still.

The corner of an icon is cut away around a [mark](../src/look/corner_mark.blood), and the cut stays the same for the whole loop, so only the strokes move.

In the box of *improve text*, the sign stands [beside the row](../src/ai/improve_lane.blood) that is being written. With the first words its nearest stroke stands up and becomes a line in 160 ms, which then grows with the text. If the answer pauses for 600 ms, the foot of the line turns back into the strokes. From the tenth second the footer counts, in columns that are free from the start, so nothing beside the number moves.

The [chart of Monitor](../src/monitor/usage_chart.blood) glides one step in 200 ms when a reading comes, and its dot swells once until 300 ms. Then it rests until the next reading.

The two arrows of *Swap* in Translate slide in from both sides in 160 ms after a swap.

With Reduce Motion the strokes keep their place and fade in turn, and a result is whole at once. The [strip](../src/panel/strip.blood) on a closed panel draws its tick or cross once. A notification of macOS is a still picture.

[File filters](../src/look/controls.blood) show the new selection immediately.

[Notes](../src/notes/note_view.blood) display the text immediately, including in floating windows. A fixed line marks the editing position. Saving changes the status without moving the text.

## A page that waits or asks

The [situation picture](../src/panel/stage.blood) shows at once on a page, and on a list after it has been empty for 150 ms. One part of it moves 3 to 7 pt into its place in 200 ms, and then it holds still. The picture of a page that works stands still from its first frame. With Reduce Motion it is in its place from the start. Letters that find something take it away in the same frame.

## A new theme or window size

The [main loop](../src/main.blood) applies the new palette and dimensions directly.

## The intro

[Setup](../src/start/setup.blood) owns its window's textures. The opening scene never blocks Next or Skip. Reduce Motion shows the final frame. Later steps preview the current choice and hand off directly to the launcher.

## After a change

Run `make check-feature`, then look at the real window:

1. One ↓: exactly one row is tinted in the first new frame, and ↵ opens that row.
2. ↓ held, then ↑: the highlight stays with the selected row, and its glass never trails the words. Repeat in Emoji and switch search tabs. Check for trails or a flash between views.
3. The compact bar: type a letter, delete it immediately, type again.
4. A new theme: no frame shows half of each look.
5. All of it again with Reduce Motion on. Close and open the panel after you change that setting.
