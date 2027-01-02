# 5. Let an extension build any screen, and give it what a launcher gives its own features

- **Status:** accepted on 2027-01-01 for the three levels, actions, typing and paging, settings including local Keychain storage and the warning at the secret field, the colour under the pointer and optional presentation on plain content. The rest is a plan.
- **Product:** LX1, which was called Muỗi up to version 1.5. `muoi.json` and the other saved names stay.
- **Scope:** what an extension can show, draw, hear and keep, the limits on it, and what an author starts from. The yes to the files, the thread of its own and the missing permissions of [ADR 1](0001-extensions-describe-screens.md) stay as they are.
- **Names:** every field that [the guide](../extensions.md) already documents stays. The new ones below can change until this is accepted, and never after 1.6.0 is out.

## Context

An extension can send a list, a page, a form and a text to type. Nobody could build *Storage* with that, and few could bring over what they wrote for Raycast.

We counted what the [4,012 extensions of Raycast](https://github.com/raycast/extensions/tree/64947474ad3a2a52ed94c2791e91f40e44e9d8b9) use, from their source on 2027-01-01. The number is how many could be written again for LX1 with all they do. It was not checked by running them. A person read 20 at random, and 19 agreed with the count.

| LX1 with | Extensions | Share |
|---|---|---|
| What 1.5.1 has | 15 | 0.4% |
| The second draft of this ADR | 143 | 3.6% |
| The three levels of screens below | 250 | 6.2% |
| and live search and paging | 432 | 10.8% |
| and settings | 646 | 16.1% |
| and several commands | 832 | 20.7% |
| and sign-in | 1,233 | 30.7% |
| and commands without a screen | 1,512 | 37.7% |
| and pickers and things macOS does | 1,804 | 45.0% |
| and arguments | 2,103 | 52.4% |
| and the selected text, the clipboard and the app in front | 2,608 | 65.0% |
| and AI | 2,829 | 70.5% |

Each row adds to the ones above it. Without sign-in, private text and AI, which need a decision of their own, it is 1,527, or 38%.

Two things follow. Layout is what makes an extension look like its author's, but it is not what stops people from bringing one over. And the second group changes `muoi.json`, so it is cheapest to settle now.

## Decision

`muoi` stays 1 and every addition is optional. The three extensions from 1.5 run unchanged, and an older LX1 skips a field that it does not know.

1. An author chooses between **three levels of screens** and may mix them.
2. **Actions** become a part of their own, with a promise: what ran once never runs twice on its own.
3. **Typing, paging and settings** are in 1.6.0 too, [in this order](#what-it-costs).
4. **Several commands, commands without a screen, arguments, pickers, `go`, sign-in, private text, AI, the menu bar and work in the background** are written down here and not built. No field of theirs is read or reserved in `muoi.json`: a format that nobody has run is not frozen. Each comes with a `from` of its own. Sign-in, private text and AI also need a yes of their own.
5. **The colour on the screen** is in 1.6.0, [picked by LX1](#the-colour-under-the-pointer).
6. One page, [Components](#the-components-page), teaches all of it, with something to try for each part.

## Three levels

| | 1. Ready screens | 2. Free layout | 3. Canvas |
|---|---|---|---|
| The author sends | `list`, `page`, `form`, `type` | a `page` with `parts` | `draw`, with shapes |
| It is made of | rows, grids, facts, text, states | rows, columns, text, icons, facts, bars, lists, scrolling areas | boxes, text, icons, ticks, lines, arcs, paths, pictures |
| Who places things | LX1 | the author, in points or shares | the author, to the point |
| Who moves things | LX1 | LX1 | LX1, 60 times a second, from the place a shape has to the place it gets |
| Good for | nine extensions in ten | a dashboard, a split view | a map, a chart, a game |

The header, the search, the footer, <kbd>⌘K</kbd> and <kbd>esc</kbd> stay on every level, so each extension is used the same way.

The canvas works because a shape has an `id`. The author says where a shape should be, and LX1 finds the way there. A program that speaks twice a second still moves smoothly, and a slow program never makes the launcher slow. A shape with a `name` is an item: the arrow keys, a click and VoiceOver find it.

A canvas part may carry its first `shapes` and the `box` they are measured in. So a whole picture fits in the one line that a [shot for the store](../publish-an-extension.md#shots) has to be. For a page with `parts`, the Store draws it with the same code, at any width, and runs nothing: `draw_still(s, screen, size, lk, mut v)` in `src/extensions/ext_still.blood`. It reads no open extension, sends no message, loads no file and shows a canvas where its shapes arrive. `draws_still(screen)` says whether it has a drawing for the screen: lists, grids and pages with `parts` do. `screen_signs(screen)` names the icons that the window has to load first. A `draw` line with `"ms": 0` is the same picture sent later.

### Optional presentation on plain content

Accepted on 2027-01-01. Keep `muoi:1` and the same source for search, Copy and speech. Older readers skip the extra fields. The launcher ignores an invalid decoration, not the response. The Store checker names it so the author can repair it. Invalid required data still fails as before.

- An item may split its exact `title` into 1 to 32 `titleRuns` at grapheme boundaries. Each has `text`, optional `bold` and a colour role. Search highlighting takes precedence.
- An item's `mark` replaces its icon with up to four columns of text or a static 32 × 32 canvas. Draw directly at the chosen icon size. No temporary file should reveal a meeting time. The `day` and `night` roles keep their distinct faces in either appearance. Give `text` hands at least 3:1 contrast on the face.
- An item's `page.parts` can illustrate its plain text above the same facts. Neither marks nor details take input or own an action. The row keeps focus. Use only colour roles and passive, inline data.
- Page `codeMarks` point from a matching warning paragraph to numbered lines of a fenced block. Both numbers start at one before wrapping. The margin never enters the source range for Copy Code.
- The header owns a single running sign. Wait 350 ms from the start of continuous work, including a busy response, to avoid flashing. Stop on completion, failure, cancellation or departure. Do not let the extension draw this sign.

Allow 256 KiB of decoration per screen including added rows, within the existing line limit. Keep the limits of 200 parts, eight levels, eight layout canvases and 1,000 shapes. Reserve up to eight shapes per visible canvas mark (24 marks, 1 KiB each). Allow at most 16 warnings and 64 marked lines. The pane owns the data and releases it on departure. These fields add no permissions, storage or events. See the [examples](https://lx1.sh/components/#title-runs).

### Why not a web view or pixels

| | Canvas of LX1 | Web view | Pixels from the program |
|---|---|---|---|
| Memory | about 0.1 KB a shape in a line, one process | 34 to 157 MiB of helper processes, and 13 MiB in LX1 | 4.5 MB a picture |
| First picture | with the first line | 348 to 417 ms | with the first picture |
| Smoothness | LX1 draws between two lines | Its own, and good | The program sends 60 pictures a second, 270 MB/s |
| Text | the user's font and size | the author's | the author draws each letter |
| Keys, VoiceOver | given | the author builds them | none |
| Theme, glass | given | the author copies them | the author copies them |
| Safety | LX1 reads numbers and words | a browser engine with a network and a script | LX1 reads bytes of a known size |

Measured on this Mac at 740 × 380 points with 28 moving boxes. The web view was WKWebView. The pixels came through a pipe from Ruby without any text. VoiceOver was not tried in any of them.

A web view would let an author bring a page over as it is. It costs a second and heavier look beside LX1's own. We take it up again if extensions need what only the web has, such as a map with tiles or a video.

## Actions

A key press goes this way: key → event → the author's function → answer → screen.

LX1 does some actions alone. They answer at once, work after the program has ended, and cannot fail in the author's code.

| `does` | What happens | Used in Raycast by |
|---|---|---|
| `copy` | The text is on the clipboard, and LX1 says so | part of the 3,568 with actions |
| `open` | A link or a file opens | not counted |
| `reveal` | Finder shows the file | 292 |

There is no `trash`. LX1 would move the file with its own access for a program that may not have it. An extension that deletes does it itself, after `sure`. `open` does no more than the line `{"do":"open"}` of 1.5, so it does not name an app either, as 106 extensions in Raycast do.

`{name}` in such an action stands for a value of the selected row. Everything else calls the program: `{"on":"pick","n":7,"screen":"all","id":"41","action":"stop"}`.

| Question | Answer |
|---|---|
| What does the function get? | `n`, `screen`, `part`, `id`, `action`, and the command and settings. A program that starts for this one line has all it needs |
| What shows that it works? | The footer says so after 200 ms, or the author sends a screen with `busy` |
| It worked | `say`, a changed row, or a new screen |
| It failed | `say` with `tone: "bad"`, or a page with `kind: "failed"`. Without an answer LX1 says why itself |
| Can it be taken back? | `undo` on `say` names an action. <kbd>⌘Z</kbd> sends its `pick` with the same `id` while the words stand there |
| What does a page know about its row? | `item` on a page comes back as `id`, so *Try again* knows which one |
| Which names are taken? | `open`, `pick`, `send`, `search`, `more`, `typed`, `size` and `back` are events. The helpers and the checker refuse an action with such an `id`, because both call a function by its name |
| Is it dangerous? | `style: "danger"` colours it. `sure` is the question. The `pick` after a yes carries `"sure":"yes"` |
| Which fit this row? | `actions` on the row, in that order. `always` marks one that fits the screen |
| The menu | `section` groups, `icon` stands before the name. A submenu is a `section`, or a list of its own |
| Keys | ↵ and ⌘↵ for the first two. `key` asks for one. LX1's own keys win, then the first action that asked. The checker names a clash |

### What ran once never runs twice

LX1 1.5 has this fault. When a program reads a `pick`, does the work and ends without an answer, it starts the program again and sends the same line. A test in `ext_run_tests.blood` runs it with a real program.

- **A second press** while the first one runs is refused, and the footer says what still runs.
- **A program that ended.** LX1 keeps its end of the pipe. A line that is still in there was never read, so it is sent again. A line that was read is not. LX1 asks: *Stop may have run already. Run it again?* A small trial with `sh` and Ruby told the two apart.
- **A late answer.** Each `pick`, `send`, `search` and `more` has a number, `n`. An answer that repeats it belongs to that press, and the helpers repeat it by themselves. One for an older press changes nothing on screen.
- **No answer.** After five seconds the footer says so, and the user waits or stops it. LX1 ends nothing by itself while work may be half done, and it never tries again. So a program that hangs when it starts stays until the user goes back.
- **The launcher closes.** An action that runs goes on for up to 60 seconds without a screen. Then the program ends. How it went stands in the footer the next time the launcher opens.
- Raycast promises none of this in its [documentation](https://developers.raycast.com/api-reference/user-interface/actions), so an author who comes from there has to read it here.

## What an extension gets besides screens

| Need | In Raycast | Now | 1.6.0 | The contract |
|---|---|---|---|---|
| Search by the program | 1,567 | no | **yes** | `"filter":"program"` on a list. 120 ms after the last letter: `{"on":"search","screen":"found","text":"tea","n":8}`. Only the newest counts. A `pick` in such a list has the `text` too |
| Paging | 327 | no | **yes** | `"more":true` on a list. Near its end: `{"on":"more","screen":"found","after":"40","n":9}`. The answer has `"add":true` and only the new rows |
| A changed row | not counted | whole screen | **yes** | The same `"add":true`. A row with a known `id` changes, a new one joins, `"gone":true` leaves |
| Settings | 2,561 | no | **yes** | `settings` in `muoi.json`. Each is a form field. LX1 shows them in *Settings* and sends their values |
| Several commands | 2,484 | no | later | `commands` in `muoi.json`. Each is in the search, with a shortcut of its own |
| A command without a screen | 1,323 | no | later | `"screen":false`. The launcher says that it runs, then its first `say` |
| Arguments | 786 | no | later | `arguments` on a command, up to three fields. Typing them in the search bar comes later and changes nothing for the author |
| Starting a command | 702 | no | later | `go`, after a key of the user. The started extension needs its own yes |
| Switches | 515 | as a choice | **yes** | `"kind":"switch"` on a field |
| Files, folders, dates, several choices | 346, 244, 227 | typed | later | `"kind"`: `file`, `folder`, `date`, `many`. An older LX1 shows a line of text |
| A short message, then close | 1,249 | two lines | **yes** | `{"do":"close","say":"Copied"}` |
| What it keeps | 1,520 | `MUOI_DATA` | same | A folder that only the user can open |
| Pictures from the web | 271 or more | no | **yes, by the extension** | See [below](#pictures) |
| A choice beside the search | not counted | no | later | An action opens a list today |
| A notification | not counted | no | later | It belongs to work in the background |
| Work in the background | 459 | no | later | It needs a place where the user sees and stops it |
| The menu bar | 467 | no | later | The same |
| Sign-in | 1,310 | no | **a question for Louis** | [Proposal](#sign-in) |
| The selected text, the clipboard, the app in front | 810 | no | **a question for Louis** | [Proposal](#private-text) |
| AI | 523 | no | **a question for Louis** | [Proposal](#ai) |
| The browser's tabs | 89 | no | never | LX1 would need a part inside the browser |
| React, npm | all | no | never | It needs a second engine and a package manager |

The numbers count extensions, and one extension can need several.

Three things keep this small. A setting, an argument and a form field are the same object, so there is one table to learn and one piece of code. Every line that LX1 sends carries `settings`, so a program can end after each answer. And `add` works on rows as `draw` works on shapes: the same `id` is the same thing.

Words that the user types in a list with `"filter":"program"` go to the extension. Today no typed letter does before the user sends a form. The settings stand in LX1's own defaults, in a list of their own, as [ADR 4](0004-keep-new-settings-separate.md) asks. One with `"kind":"secret"` stands in the Keychain instead, and the list has only its name. LX1 reads it on the thread of the program, so it is never in what the launcher shows or keeps. Both are new lines for [privacy](../privacy.md).

### What it costs

The hours are mine, an agent's. Writing is minutes. Nearly all of it is waiting for the build and the tests, which every thread on this Mac shares: one round took 15 minutes today. I count three or four rounds a piece. The bytes are an estimate, from about 170 bytes a line in the second draft.

| In this order | Hours | About | Risk |
|---|---|---|---|
| The three levels: lines, arcs, paths, the parts that are missing, `draw_still` | 2 | 50 KB, besides about 100 KB that the draft already has | Medium. Drawing many shapes under load is not proven yet |
| Actions: `does`, `n`, undo, a refused second press, the fix for running twice | 1.5 | 40 KB | **High.** It changes `ext_run.blood`, which every extension runs through |
| Typing, paging, `add` | 1 | 25 KB | Low. New events that no old extension asks for |
| Settings | 1 | 35 KB | Medium. It stores something new, so privacy changes |
| The colour under the pointer | 0.5 | 5 KB | Low. It is one call to macOS |

That is about 6 hours and 155 KB on top of the 100 KB of the draft. One pull request may add 2%, which is about 157 KB, so this is at least two of them. When many threads wait for the same lock, as today, the hours grow with the queue.

Changes to `ext_files.blood`, `ext_run.blood`, `docs/extensions.md` and `docs/privacy.md` belong to the code owner.

## Foundations

**Colour.** A name follows the active theme and appearance: `text`, `muted`, `accent`, `good`, `warning`, `bad`, `ground`, and `series1` to `series9` for the parts of a chart. Each is a role, never a hue, so a new look changes no extension. In Raycast, 1,800 extensions use names, led by green, red and grey, and 539 write a hex value somewhere. So an author may also write `"#0f766e"`, or `"#5eead4/#0f766e"` for dark and light. `"accent 24%"` is a share over what is behind. LX1 moves text towards the text colour until it has a contrast of 4.5 to 1, and preserves explicit shape colours. Chart roles use a soft theme tint, with distinct markers supplied by the author because colour alone cannot identify every series.

**Icons.** A name says what an icon means, such as `folder`, `warning` or `favorite`, and never how it is drawn. So the drawings can change and the names stay. Raycast has 417 names. Its first 76 cover 80% of all uses and 176 cover 95%. LX1 has 89, one for each meaning, which cover about 80% of all uses too. 34 stand for an icon of the app itself, and 55 are only for extensions. Those are line icons, each drawn for three sizes. They follow the ink of the theme, and `warning` and `hidden` have a colour of their own. A name can be added later but never taken back, so a test fails for one without a drawing in the style of the app. An author's own PNG or JPEG stands in the same place. A file that is missing shows the icon in `icon`.

**Type and space.** Text has the sizes `small`, `body`, `title` and `large`, or points, and grows with the user's text size. Space comes in steps of 4. LX1 never draws a line between parts, and there is no such component. Raycast's separator is in 952 extensions. Here it becomes space.

**Motion.** A move takes 230 ms and slows down at its end. An author sets another time, up to 5 seconds. With *Reduce motion* everything arrives at once, and no author has to think of it.

**States.** Selected, pressed, off, waiting, empty and failed are drawn by LX1 for every row, part and shape.

### Pictures

`image` names a file in the extension's folder or in `MUOI_DATA`. LX1 opens it with its own permissions, so it refuses an absolute path, `..`, a link that leads out and anything that is not a plain file.

LX1 never loads a picture from the web. The extension does, which it may do already, and LX1 makes no new request. In a list of 50 rows it goes like this:

1. The program sends the 50 rows at once, each with an `icon` and the name of a picture that is not there yet. The icon shows.
2. It loads the pictures, several at a time, at the size it needs. At 64 pixels a picture is about 5 KB, so 250 KB for all.
3. After every ten it sends those rows again with `"add":true`. LX1 loads the ones in sight.
4. The next time the files are there, and the list is complete at once.

The helper files have a function for this, `picture(url)`, which also deletes the oldest when there are more than 200.

| Limit | Value |
|---|---|
| File | 2 MB, PNG or JPEG |
| Side | 4,096 pixels |
| Whole picture | 4 million pixels, so at most 16 MB for a moment |
| One screen | 40 pictures and 24 MB, those in sight first |

LX1 reads the size from the header and refuses before it decodes. A thread decodes one picture at a time, at the size it is drawn. Leaving the extension lets all of them go. SVG comes later.

## Every limit an author meets

| Limit today | Decision | Why |
|---|---|---|
| The yes to the files, asked again after a change | stays | Nobody else checks what runs |
| None of LX1's permissions | stays | The user gave them to LX1, not to an extension |
| A turn of the main loop under 5 ms | stays | LX1 reads for at most 2 ms a turn and goes on in the next |
| Memory per running program, including its children | 1 GiB, approved 2027-01-02 | Check [physical footprint](https://developer.apple.com/videos/play/wwdc2024/10173/) once a second on the extension worker. Counting only the parent misses helpers, while adding RSS counts shared clean pages repeatedly. This is a sampled limit, not a sandbox or a CPU limit. |
| `/bin/sh`, Ruby, Python, Perl, `osascript` or a script; no compiled program, in the store | stays | A person has to be able to read it. JavaScript works through `osascript`, with nothing to install |
| 5,000 letters to type | stays | It is a minute of the fastest typist, ten times over |
| 1,000 rows | grows to 10,000, if the measurement allows | Paging takes the rest |
| 1 MB in a line | grows to 4 MB | For those rows |
| Nine actions | grows to 200 | 423 panels in Raycast have more than nine |
| 12 fields | grows to 100 | A long form scrolls |
| Five seconds for an answer | goes | The user decides, see [actions](#what-ran-once-never-runs-twice) |
| One command, no settings, no arguments | goes | See above |
| The look of a screen | goes | Levels 2 and 3 |
| The colours of LX1 | goes | Any hex value |
| The order of the keys | goes | `key` on an action |
| The program ends when the launcher closes | stays in 1.6.0, except for an action that runs | Work that nobody sees needs its own decision |
| 1,000 shapes on a screen, eight canvases, 200 parts, eight deep | new | [Measured](#proof): a frame has to fit in the 5 ms of a turn |
| Eight lines or 2 ms of them in a turn | stays | The rest waits in the pipe, and then the program waits. No answer is skipped |

## Sign-in

**Approved 2027-01-01: saved tokens and the warning under the input.** Local storage protects the value at rest, not what an extension does with it. Show the receiving extension by name and explain that it can send the token to its service before the user types.

1. **A token the user supplies.** A setting with `"kind":"secret"` lives in macOS Keychain under the extension and field ids. Explicitly set `kSecAttrSynchronizable` to false. Do not change the existing Keychain services, so 1.5.1 accounts still work. Defaults keep the field name only. LX1 passes the value in settings on standard input to the approved extension, not in the environment. On removal, forget the association immediately. Keep only the account name for a failed deletion and retry at launch. Run writes and retries on one worker so a successful replacement cancels a pending deletion before it can run again. If LX1 quits after a replacement is written but before the pending deletion is cleared, the next launch deletes that item and asks for the token again rather than risk passing on the old value.
2. **Later: signing in through the browser.** LX1 opens the page of the service, catches the answer and gives the code to the extension, which trades it for a token itself. So LX1 talks to no new server.

The Store requires `network` in `uses` and a `Token destination:` HTTPS host in the README. That checks the disclosure, not the network traffic. An extension installed directly from a folder gets the same warning without the Store checks.

## Private text

*A proposal. Nothing is built.* 810 extensions use it.

A command says what it wants: `"reads":["selection","clipboard","app"]`. LX1 takes it once, when the user starts that command, and hands it over in `open`. It stores nothing. It skips password fields and copies that an app marks as secret, as *Translate* does. The question before the first run names each one, and each has a switch in *Settings*.

Reading the selection uses the Accessibility permission of LX1. So this is the one place where an extension would get something through a permission it does not have. Writing into the app in front (276 extensions) is the same question. That is why it is a decision for Louis.

## AI

*A proposal. Nothing is built.* 523 extensions use it.

`{"do":"ask","text":"…"}` sends the text to the AI account that the user connected, and the answer comes back as an event. The user says yes to each extension once, sees what is sent, and can set how many questions a day it may ask. LX1 keeps neither text. It costs the user's own plan, so the recommendation is: after 1.6.0.

## The colour under the pointer

| | A. LX1 picks the colour | B. Hide and resume |
|---|---|---|
| The line | `{"do":"sample"}` | `{"do":"hide","seconds":30}` |
| What comes back | `{"on":"sampled","hex":"#336699"}`, empty after a cancel | `{"on":"shown"}` |
| What the extension gets | One colour that the user clicked | Time to run while nothing of LX1 is on screen |

Louis approved **A**. B lets any extension work out of sight, and leaves the picker of macOS to a program that may end in the middle. A [report to Apple about macOS 27.0](https://developer.apple.com/forums/thread/845184) says that the picker can keep every click after its app has quit. Apple has not answered.

`sample` works only as the answer to an action that the user pressed, one colour for each press. LX1 refuses it on opening, for a line that nobody waits for, and as the answer to a colour. The launcher goes out of the way and comes back on the same screen. A colour is sent as a line that waits for an answer, like a press. After <kbd>esc</kbd> `hex` is empty and nobody waits, so the extension may say nothing.

## The Components page

*Components* stands in the header of the site beside *Docs*, *Extensions* and *Changelog*. The docs link to it. Each part has something to try, its states, the line to copy, a table of fields, its keys, its limits and when to use it. The same tables feed the page, `make check-extension` and the tests, so they cannot drift apart. `make check-extension` names a field that it does not know, because the app skips it in silence.

Ruby, Python and JavaScript have a helper file each, of about 50 lines, which a new extension copies. `on("stop") { |event| … }` is all it takes to hear an action. The protocol stays the contract, so nobody needs the helper.

The page was tried on an agent that had never seen LX1. From the page alone it wrote an extension with a list, two-state actions, a question, undo, a form and a failure. It stumbled on 18 things, and most led to changes here: the taken names, `item`, `n` in the helpers and the same `id` for <kbd>⌘Z</kbd>.

An author's own component is a function that returns parts. People share it as a file. LX1 needs to know nothing about it.

## Proof

[`extensions/_storage`](../../extensions/_storage/main.rb) is a small *Storage* on the public lines only: a live map, in and out, selecting, ticking, a review and a question. It runs in the Ruby that comes with macOS. It moves nothing to the Trash.

The program answers all its steps correctly outside the app, and the same program runs in the browser on the page for this decision. 120 frames each in a release build, on a Mac with a load of 15, with an invented text measurer and no GPU:

| Shapes | Reading the line, on its own thread | Taking it, slowest | A frame while they stand: mean, slowest | A frame while all move: mean, slowest |
|---|---|---|---|---|
| 160 | 0.1 ms | 0.05 ms | 0.3, 0.7 ms | 0.4, 1.3 ms |
| 500 | 0.5 ms | 0.2 ms | 0.6, 1.4 ms | 0.9, 3.2 ms |
| 1,000 | 0.9 ms | 0.4 ms | 1.5, 3.4 ms | 1.6, 3.0 ms |
| 1,500 | 0.9 ms | 0.4 ms | 2.3, 4.4 ms | 1.9, 2.6 ms |
| 2,000 | 1.2 ms | 0.3 ms | 2.3, 4.2 ms | 4.6, 21.5 ms |

Standing and moving cost the same within the noise, because placing the shapes costs more than drawing them. So there is one limit: **1,000 shapes on a screen**, on all its canvases together. An author who sends more reads *it drew 1001 shapes, and a screen has at most 1000*, and nothing of that line is drawn.

**What these numbers leave out:** the width of each text came from a stand-in, and no GPU drew anything. Before the candidate closes, one run has to show real text in a real window on a quiet Mac, once with plain shapes and once with a screen of many labels. If that goes over 5 ms, the limit goes down. The film of the real app and its memory are not done either.

## Size

The second draft made the program 82,656 bytes larger, from 7,863,841 to 7,946,497, which is 1.05%. The draft of today has more in it and has not been built for size.

## Left out

| What | Why |
|---|---|
| HTML, a browser engine | See [above](#why-not-a-web-view-or-pixels) |
| A package manager, React | Raycast extensions have to be written again. The page shows one before and after |
| Ready charts | Three patterns on the canvas show how. We add one when several extensions copy it |
| Lines between parts | Space and titles group better |

## Consequences

- A field can never change its meaning once 1.6.0 is out.
- LX1 1.5 skips `sure` and does the action at once. So an extension that uses it needs `"from":"1.6.0"`, and deletes only when the `pick` says `"sure":"yes"`.
- Authors can now make an ugly screen. The defaults have to be good enough that few need to leave them.
- A program that reads `n` and repeats it is safer, but one that does not still works.
