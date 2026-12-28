# Motion

How Muỗi's blood moves, and the numbers and rules a change must keep. Lengths are points. The code has the full shapes: this page says what they are for.

## Rules for every motion

1. **The result comes first, the blood follows.** The chosen row is full in the first frame, and ↵ acts on it at once. No key waits for a motion.
2. **A new key changes only the goal.** A spring keeps its place and its speed. It never restarts and never queues.
3. **Reduce Motion ends every motion in one step.** `State.reduced` holds the macOS setting. Muỗi reads it each time the panel opens.
4. **Rest costs nothing.** A motion that has settled asks for no more frames.
5. **Blood has the theme's accent.** Never write a red into the drawing.
6. **The same blood each time.** Runs, drops and threads come from fixed seeds, so that two frames can be compared.

## The selected row

[`flood.blood`](../src/look/flood.blood) and [`drop.blood`](../src/look/drop.blood). Every list calls `selection()`, so a new list moves like the others.

One spring, `behind`, says how far the blood hangs back towards the row before. The peak, the bright edge, the drop and its thread all follow from it.

| Number | Value | Why |
|---|---|---|
| `PULL` | 0.26 s, no bounce | A bounce would make the row look undecided |
| `REACH` | 1.7 rows | With ↓ held, the blood stays short enough to read past |
| Rest | below 0.3 | From here the row is one plain rounded rectangle |
| Tint | 24% accent, 16% on a light theme | Muted words must stay readable on it |
| `ROW_RIM`, `ROW_BAND` on glass | 1.6 and 4 points from the edge | The page behind may be as dark as the row, so a line says which row it is. Both keep their width while the blood is pulled |

- `behind` is measured down the whole list, so scrolling alone pulls nothing.
- When something else has the keyboard, such as the ⌘K menu, the row behind it has half the tint, no drop and no motion. On glass it also has a thin line in ink.
- pkg/ui draws at most 256 strokes in one canvas. A test counts the columns, the edge and the drop for five widths.

## The tab in the search bar

[`tabs.blood`](../src/panel/tabs.blood). When the row of *google* or *ask* is selected, blood hangs from the line under its tab. It flows from one tab to the next.

| Number | Value | Why |
|---|---|---|
| `LEFT_EDGE`, `RIGHT_EDGE` | 0.2 s for the edge that goes first, 0.36 s for the edge that follows | The blood is pulled along, not moved as one piece |
| `FOLD` | 0.2 s, no bounce | A tab gives its room to the typed text before the two can touch |

## A function that runs

[`fn_page.blood`](../src/functions/fn_page.blood). While the page of a running function is open, blood goes along the line under the search bar. When the function ends, it fills the line once and is gone.

| Number | Value | Why |
|---|---|---|
| `BEAT_NS` | 2.6 s | Slow enough to read the output below it |
| `FULL_NS` | 0.42 s | Seen once, and nothing waits for it |

With Reduce Motion the line is red while the function runs, and nothing moves.

## A filter on the files page

`tick_mark` in [`controls.blood`](../src/look/controls.blood). A box fills with blood from below when it is ticked, and empties the same way, with the spring of the switches in settings. A round box means that only one of its group can be ticked. The list has changed before the box is full.

## The compact bar

[`gulp.blood`](../src/panel/gulp.blood), drawn with [`mesh.blood`](../src/look/mesh.blood). Typing the first character lets the list out of the compact bar. Clearing the field stops the effect immediately. An empty bar stays still, even when a shortcut opens a feature. Turn off *compact pour* in *look* → *motion* to show the results immediately without changing the selection effect.

| Number | Value | Why |
|---|---|---|
| `fall.stiff` | 23 out, damping 1 | The list opens without swinging past its goal |
| `STEP_S` | 1/240 s | The springs behave the same at 60 and 120 Hz |
| Longest turn | 0.05 s | After a pause the blood goes on. It does not jump |

- Words show only where the blood has passed (`bared`).
- The blood never leaves the panel: near the lower edge it spreads (`within`).
- A change of size puts everything where it belongs at once (`land`).

### Glass and the bar

The window shrinks to the compact bar without moving its top edge. Glass covers only the bar. While typing reveals the list, the panel stays solid until the blood has passed.

| Number | Value | Why |
|---|---|---|
| `GLASS_IN_NS` | 0.2 s | The background grows thin once the list is out. In one frame it would flash |
| Going | at once | No empty glass shows below the moving edge |

## A new theme or window size

[`pour.blood`](../src/panel/pour.blood). Blood falls over the panel, the look changes under it, and the blood runs off.

| Part | Time |
|---|---|
| Falls | 400 ms |
| Covers all | 60 ms |
| Runs off | 520 ms |

- `taste` is what the user chose and `worn` is what is on screen. `change_look` copies one to the other, and only while the panel is covered.
- The main loop then sets the clock of the blood again, so slow work under it skips no frames of the way out.
- Until the blood is gone, Muỗi loads only the first 12 app icons.
- A new choice while the blood still falls joins the same bath. After that, it starts a new one.
- The turn that ends it draws one more frame, or the last drops would stay on screen.
- A new view gets short drips instead, except when the compact search field is empty: 460 ms out and back, and nothing waits for them.

## The intro

[`start_cells.blood`](../src/start/start_cells.blood) moves the cells, and [`start_shapes.blood`](../src/start/start_shapes.blood) says what they form. One set of points moves between intro steps. At the end, one non-input overlay carries the last picture into the panel.

| Number | Value | Why |
|---|---|---|
| `CELL_PT`, `MOST_CELLS` | 4 points, 400 in a row | On a wider display the cells grow, so that the work for each picture has a limit |
| `WAVE_AT`, `WAVE_S` | 1.5 s, 1.45 s | Dust is there first, then a wave of blood gathers it into the word |
| `POINTS` | 18,000 | One for every cell of the largest shape. On a small display some of them show only in a shape, so there is no more dust |
| `STANDS_S` | 1 s | From then on the names of keys and folders stand on the cells |
| `REST_S` | 0.5 s | A cell that woke cannot wake again sooner, so nothing flickers |
| `RING_S`, `PUSH_S` | 1.5 s, 2.4 s | The ring of a click is seen that long, and pushes the points a little longer |
| `FLY_S`, `FADE_S` | 0.98 s, 0.52 s | The last picture travels from the intro to the panel, then fades |

- A move begins where the points are, so no key waits for one to end.
- The panel is open and has the keyboard before the cells close in over it. A key brings it out at once.
- A second thread draws the picture, and the main loop never waits for it. The two share `CellDesk`.
- The turn that opens the window only makes it black. The words come a turn later, because the first text of a window takes 2 ms.
- When the intro loses focus, its step stays put and the cells stop moving. Once the intro is over, the thread gives its memory back.
- The cells go from left to right on *Next* and the other way on *back*. Within one screen only the cells that change move.
- With Reduce Motion, or when the panel is on another display, the overlay fades in place over `CALM_S` (0.3 s). The panel keeps its saved position in both cases.

## After a change

Run `make check`, then look at the real window:

1. One ↓: exactly one row is tinted in the first new frame, and ↵ opens that row.
2. ↓ held, then ↑: no jump in place or speed.
3. The compact bar: type a letter, delete it halfway through, type again.
4. A new theme: no frame shows half of each look.
5. All of it again with Reduce Motion on. Close and open the panel after you change that setting.
