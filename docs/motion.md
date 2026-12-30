# Motion

## Selection and scrolling

Show the result of a key press in the first frame. Return acts on the new selection immediately. Never queue an animation between views.

- [List selection](../src/look/flood.blood) draws one highlight at the selected row. On glass, [a glass of macOS](../app/RowGlass.m) lies under it and moves in the same frame as the words. When the Actions menu takes focus, the row behind it turns a faint grey.
- [Scrolling](../src/look/scroll.blood) follows the wheel or trackpad directly and rests where it is left. Keyboard scrolling uses a short glide (90 ms, no bounce) to keep the row in view. The highlight stays with the row.
- The [emoji grid](../src/emoji/emoji_motion.blood) and [search tabs](../src/panel/tabs.blood) mark the current choice without a trail. Switching views replaces the contents directly.
- In [compact layout](look-and-sound.md#use-the-compact-bar), typing shows results immediately. Clearing the search collapses the list. Keep the top edge fixed.

Use the theme’s accent. Stop requesting frames when motion settles. Check macOS Reduce Motion when the panel opens and skip the glide when it’s on.

## Feedback

[Running functions](../src/functions/fn_face.blood) show it on their icon. It goes down like a key for a third of a second when a run starts or ends. In between, one of its three lights is lit and moves on every 330 ms. After the end it holds still. The strip on a closed panel shows the same icon. [File filters](../src/look/controls.blood) show the new selection immediately.

[Notes](../src/notes/note_view.blood) display the text immediately, including in floating windows. A fixed line marks the editing position. Saving changes the status without moving the text.

## An empty list

The [mosquito](../src/panel/stage.blood) comes up once from under the list, after the list has been empty for 150 ms, in 200 ms. It does not move after that. Letters that find something take it away in the same frame.

## A new theme or window size

The [theme picker](../src/settings/appearance.blood) moves its outline to the chosen face. The faces stay still. The [main loop](../src/main.blood) applies the new palette and dimensions directly.

## The intro

[Setup](../src/start/setup.blood) owns its window's textures. The opening scene never blocks Next or Skip. Reduce Motion shows the final frame. Later steps preview the current choice and hand off directly to the launcher.

## After a change

Run `make check`, then look at the real window:

1. One ↓: exactly one row is tinted in the first new frame, and ↵ opens that row.
2. ↓ held, then ↑: the highlight stays with the selected row, and its glass never trails the words. Repeat in Emoji and switch search tabs. Check for trails or a flash between views.
3. The compact bar: type a letter, delete it immediately, type again.
4. A new theme: no frame shows half of each look.
5. All of it again with Reduce Motion on. Close and open the panel after you change that setting.
