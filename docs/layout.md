# Layout, space and type

Use these numbers when you draw or change a screen of LX1. They say where things stand, how large they are and what happens when there is no room. [Words, rows and colours](interface.md) says what a screen holds and which colours it uses.

The website follows the same standard, and its rules and tests are in `site/README.md` under *Layout*.

All numbers are points. `k` is the text size divided by 13, so at the default text size of 14 it is 1.08. Each number comes from the app as it is, and the [sources](#sources) confirm it or set its limit. Take a size from the named constant in the code, not from this page.

`layout_tests.blood` lays out every screen in 16 sets of sizes and stops when one of the [checked rules](#what-the-test-checks) is broken. Run it with `blood test . -k "docs/layout.md"`, and the one for colours with `blood test . -k "can be read in every theme"`. Each takes about a minute, most of it to compile.

## Whole points

1. Round the height of a row, a card and a key cap to a whole point after the product with `k`, so that each is as high as the next. What is centred may then stand on half a point: LX1 puts both sides of every box and picture on a whole pixel when it draws, by `SharpSides.h`. Without that rule such a side is a grey, soft line.
2. Draw logos and icons from vector at their size in points times the scale of the screen. Never stretch a picture.
3. A corner inside a corner is smaller by the space between them: outer radius less the gap, and at least 0. A card of 12 with a padding of 4 holds rows with a corner of 8. A key cap of 4 with a line of 1 has a face of 3.

## Space

| Where | Points |
|---|---|
| Between things | 4, 8, 12, 16 or 24 |
| Inside a row, a card or a key cap | also 2, 6, 10, 14 and 18 |
| Edge of a window to its content, footer and cards | 16 |
| Edge of the page of an extension in the store | 24 |
| Edge of a selected row to its words | 10 |
| Edge of a card to its rows | 4 |
| Edge of a card to its words, and to the title over it | 18 |
| Edge of a card to a control at the right | 16 |
| A card to the next title | 18 |
| A list to its detail | 24 |

Space and a title part two groups. A line never does.

## The left edge

Everything in one column starts on one line. What starts 1 to 11 points beside it looks like a mistake, so move it onto the line or at least 12 points away.

| In the launcher | From the edge of the window |
|---|---|
| Selected row, search bar and footer | 16 |
| Words of a row without an icon, and the title over them | 26 |
| Title over rows with app icons | 28, because the picture of an app leaves air at its side |
| Name after an app icon | 26 + icon + 6: 56, 64 or 72 for *Small*, *Medium* or *Large* |
| Name without an icon in a list where some rows have one | the same as the other names |
| Name after a drawn icon or a tick box in a list of tall rows | 56 |
| Name after a tick box and an icon | 56 + icon + 12 |
| Situation picture | the line of what stands over it: 26 under rows or the words of the search bar, 16 under the logo |

In a list where some rows have an icon, the words of a row without one start where the other names start. *Cancel* beside *Restart* is such a row.

In a window of its own, words on a card and the title over the card start 34 from the edge: 16 to the card and 18 inside it.

Eight things are meant and do not break the rule:

- A card or a selected row starts 10 before the words on it and over it. Any shorter step is a mistake.
- Two cards under each other share their left edge, whatever is in them.
- A block of code starts where the text starts, and its words 10 further in.
- A drawing has places of its own: the keyboard in *Shortcuts*, the tiles of Storage and of Emoji.
- The small launcher in *Look* stands 12 inside the cards, so that Glow has room. The one in setup is a drawing too.
- The hint of an empty search field stands 2 after the caret, and the caret stands on the edge.
- The ring of Storage starts at the edge of the page, as the bar and the tiles under it do.
- The keys at the foot of a window are an area of their own.

## The right edge

The value, the size, the state or the keys of a row end 10 before its edge (`ROW_END`). A sum or a size that stands over a list ends on the same line, such as the size of an app over its related files. A line under a value, as in Monitor, ends where the value ends.

What belongs to something wider ends where that ends: the free space in Storage with the bar, *After clean-up* with the tiles, and the keys of the header and the footer with the window.

## Rows

| Row | Height |
|---|---|
| Main list | icon + 12: 36, 44 or 52, and at least 30 × `k` |
| List beside a detail | 36 × `k` |
| Title over rows in the launcher | 26 × `k` |
| Line of *Information* | 26 × `k` |
| Title over a card | 29 × `k` |
| Row in Settings | 46 × `k` |
| Row in *Shortcuts* | 40 × `k` |
| Result of the search in Settings | 34 × `k` |
| Row in the store | 48 × `k` |
| A row with a second line | 15 × `k` more than the row of that list |

An icon stands in the middle of the height of its row. Icons side by side look equally large, so compare what is drawn and not the boxes. Leave 6 after an app icon, which has air of its own, and 12 after a drawn icon.

## Header, footer and keys

- **Search bar:** its row ends at text + 37, and at 60 or lower with the large logo.
- **Logo:** 34, 43 or 52.
- **Footer:** text + 15 in the launcher, and 20 + 22 × `k` in a window of its own.
- **Hints:** 16 between two hints, 6 from the words to the key and 3 between two keys.
- **Key cap:** 22 × `k` high, one cap for each key.
- **Button:** 26 × `k` high, only where [the rules for rows](interface.md#rows) allow one.

Words give way before keys. When the footer is too narrow, shorten the words, then drop a hint that <kbd>⌘K</kbd> has too.

## Text

| Text | Size | Line |
|---|---|---|
| Everything unless named here | 11 to 18, default 14 | the height of its row |
| What is typed in the search | text + 2 | |
| Title of a setup step | 26 | 32 |
| The one thing a page is about | 22 × `k` | 26 × `k` |
| Text that is the work itself | 17 × `k` | 22 × `k` |
| Title of a page | 16 × `k` | 20 × `k` |
| Small line under a name | 11/13 of the text, at least 10 | 15 × `k` |
| Text to read, such as an answer or a note | text | text + 9 |

The three largest sizes are closed lists:

- **26 (`SETUP_PT`):** the title of every setup step, and nothing else. Setup does not follow the text size.
- **22 × `k` (`GREAT_PT`):** the answer of a sum, the total of Storage, the speed on a Blood Rush result, the time in a Unix Time detail, and the name on the page of an extension and in the store.
- **17 × `k` (`WORK_PT`):** the text in Translate, and nothing else. It is read from a distance.

Three places have sizes of their own. A heading in a note is 1.5, 1.25 or 1.1 times its text. The words of setup under its title are 11 to 18. The names on the tiles of Storage and everything in the intro are drawings.

Use one family, with bold and italic for what [the table of styles](interface.md#rows) names.

## When there is no room

1. A name of one line is cut at its end with `…`, and a path at its start. Cut only when the row has no free space left. Never cut after a fixed number of letters.
2. Measure the words in the face they are drawn in. Do not count letters or bytes: `ế` takes three bytes, and `W` is wider than `i` in every face but a fixed-width one.
3. The name gives way first, down to a third of its row. The value, state, tag or key at the right edge stays whole.
4. Content that is longer or wider than its box scrolls in that direction and shows a scroll bar in that direction. The bar stands beside the rows, never on one. A list with a bar keeps 10 points free for it at its right side (`GRIP_W`). Never cut a picture, a table or a line of code where nobody can reach the rest.
5. Nothing lies on anything else, except a menu, a question or a tip over the page.
6. A row that is cut by the end of a list fades, as [the rules for areas](interface.md#no-lines-between-areas) say.

## Forms and Information

- **Form:** the names take 36% of the width and at most 180 × `k`, from `form_names_w`. All fields start on one line after them.
- **Settings:** the name and what it does stand at the left, and the control ends 16 before the edge of the card. At least 12 stay between them, and the words break only where that space ends.
- **Information:** the name is at the left and the value at the right, both 10 from the edge. At least two letters of space stay between them. The words over it in a detail start on the same line as the names.

## Narrow windows

| Window | Smallest | What changes |
|---|---|---|
| Launcher | 480 × 440 | At a width of 34 × text + 20 or less, the list stands without its detail |
| Settings | 820 × `k` by 560 × `k`, or the display less 40 | Narrower than 820 × `k`, a page shows the table or the options, not both |
| Store | 560 × `k` by 440 × `k` | Narrower than 692 × `k`, it shows the list or the page |
| Floating note | 220 × 170 | The header and footer get smaller first, never under 13/18 of their size and never under 10 points. The footer keeps the keys that answer |
| Setup | the display less 32, at most 900 × 600 | The page scrolls under its title, and the footer stays |

Keys, order and steps are the same in every size.

## Contrast, clicks and appearance

- **Words:** 4.5 : 1 against what lies under them, in every state and on glass. The sample *Aa* in Color Picker is meant to show how a word reads on the colour of the user, so it keeps the contrast it has.
- **Switch, caret, tick and ring:** 3 : 1.
- **Click area:** 28 × 28, and never under 20 × 20. Below 24 × 24, keep free space around it. The whole row and the whole height of the footer count. A word in a text that is read, such as a link or *Copy* in a block of code, and a key of the drawn keyboard have at least 20.
- **Beside something else that answers:** a click area ends in the middle between the two and has at least 24 × 24. It never takes a click that belongs to the other.
- **Light and dark:** the same places and sizes. Only colours change.
- **Motion:** one thing moves at a time. [Motion](motion.md) has the durations.

## What the test checks

| Rule | The test stops when |
|---|---|
| Nothing lies on anything else | two texts, or a text and an icon or a key, overlap by more than 1 point, or words lie across the edge of a box |
| Everything is inside its window | a text, an icon or a button passes an edge where nothing scrolls |
| Cut only without room | a text ends in `…` beside free space for two more letters, and in the system font for 7% more, which a name needs when it turns bold. For words at the right edge the free space in front of them counts |
| One left edge | two things under each other start 1 to 11 points apart, except what [the left edge](#the-left-edge) names |
| One right edge | a value, a size, a key or a sum over a list ends elsewhere than 10 before the edge of the rows |
| Corner inside a corner | the inner radius is not the outer one less the gap |
| Scroll bar | content goes on at the side or below and no bar shows it |
| A list fills its area | its bar says that more rows follow, and a whole row under the last one is free. It was measured with rows of another height than it draws |
| Scroll bar stands clear | a scroll bar lies on words, an icon, a button or a selected row |
| Sizes of text | a text has a size that [the table](#text) does not name, or stands on a screen outside its closed list |
| Click areas | one is smaller than 24 × 24, or smaller than 28 × 28 with free space around it |
| A click stays where it was | a small click area lies on the words, the icon or the click area of something else |
| Rows | the names of a list start on more than one line or in a place that [the left edge](#the-left-edge) does not name, a row has a height that [the table](#rows) does not name, or its icon is not in the middle |
| Footer | its height, a key cap or the space between hints, words and keys differs from [the list](#header-footer-and-keys) |
| Edge of a window | words, an icon or a box stand nearer than 16 |
| Space between things | a gap is none of [the steps](#space), as written or times `k` |
| *Information* | a line has not 10 at both sides, or less than two letters between name and value |
| Contrast | words have less than 4.5 : 1, or a tick box or a switch less than 3 : 1, in the light or the dark side of a theme, on a solid window |
| Light and dark | anything moves or changes its size between two themes |

Faults that were there before the test are in `KNOWN_FAULTS`, each with the screen, the sets of sizes and who mends it. The list only gets shorter: a new fault stops the test, and so does an entry that is mended but still listed. LX1 is not released while the list has entries.

A page in `STATE_PAGES` is tested without any further step. For a new screen of the launcher, add its name to `PAGES` and one line to `screen_named` that opens it with long words in it.

Sharp sides have a test of their own, `test-sharp-sides.m`, as part of `make check-system`. `blood test` uses the renderer without the rule, so its own pictures still show grey sides.

What an extension draws in a layout of its own is its content, so the test checks only the frame around it. Contrast on glass has tests of its own in `glass.blood`, for the lightest and the darkest desktop, and those of the caret and the other marks are in `palette.blood`. The test does not see what the system draws, such as the buttons of a window, and it cannot tell how a click feels. Motion has tests of its own in `layout_motion_tests.blood`: each place that waits draws two different frames, also with Reduce Motion, and a screen where nothing goes on has nothing that moves.

## Sources

| Source | What it gives |
|---|---|
| Apple, [Layout](https://developer.apple.com/design/human-interface-guidelines/layout) | Align things so that they are easy to scan, group with space, and let rows grow with the text so that nothing is cropped or overlaps |
| Apple, [Typography](https://developer.apple.com/design/human-interface-guidelines/typography) | On a Mac, 13 pt by default and 10 pt at least. Body text of 13 has a line of 16, *Large Title* of 26 one of 32, *Title 1* of 22 one of 26 and *Title 2* of 17 one of 22 |
| Apple, [Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility) | On a Mac, controls of 28 × 28, at least 20 × 20. Contrast of 4.5 : 1 for text up to 17 pt |
| Apple, [Scroll views](https://developer.apple.com/design/human-interface-guidelines/scroll-views) | Make it plain that content goes on |
| Apple, [Lists and tables](https://developer.apple.com/design/human-interface-guidelines/lists-and-tables) | Short names, and a cut that leaves them recognisable |
| Apple, [Settings](https://developer.apple.com/design/human-interface-guidelines/settings) | Panes in a toolbar that always shows which one is open |
| Apple, [Materials](https://developer.apple.com/design/human-interface-guidelines/materials) | Glass for few, important parts, and words that stay legible on it |
| Apple, [Windows](https://developer.apple.com/design/human-interface-guidelines/windows) | A window adapts to every size |
| W3C, [Contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) and [Target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) | 4.5 : 1 for text. Targets of 24 × 24, or smaller with free space around them |
| Google, [Grids and units](https://developer.android.com/design/ui/mobile/guides/layout-and-content/grids-and-units) | Steps of 8, and of 4 for small things |
| Google, [list measurements of Material 3](https://github.com/material-components/material-web/blob/main/tokens/versions/v0_192/_md-comp-list.scss) | 16 at both sides of a row. Its rows of 56 are made for fingers, so LX1 does not use them |

LX1 differs from Apple in two places, by choice. Apple advises against important controls at the bottom of a window, and LX1 keeps its keys there because every launcher page has the same footer. Apple keeps Liquid Glass out of content, and LX1 uses it for one thing there, the selected row.

Airbnb’s [Building a Visual Language](https://airbnb.design/building-a-visual-language/) did not open on 1 January 2027, so nothing on this page rests on it. The numbers of Google come from the two pages in the table, and none from [the spacing page of Material 3](https://m3.material.io/foundations/layout/understanding-layout/spacing).
