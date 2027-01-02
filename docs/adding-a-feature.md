# Add a feature

A feature is a part of LX1 that settings can turn off. After these steps it has a settings page, a shortcut, and a word after `/`.

1. In `src/panel/features.blood`, add a case to `Feature` and add it to `all_features()`. Run `blood check .`: the compiler lists every `match` that has to cover the new case.
2. Fill in those matches: its saved id, name, one-line description, shortcuts, options, and whether it starts on.
3. If it needs a shortcut, add a constant in `src/panel/keys.blood`, raise `ACTION_COUNT`, and give it a label, a saved id and a default.
4. If it has its own screen, add a case to `View`, return it from `feature_view`, and draw it in `draw_panel` in `src/panel/panel.blood`.
5. Drop what that screen loads when the user leaves it, in `leave_view` in `src/panel/leave.blood`. Hand its pictures to `loosen`. The compiler then asks for the screen in `held_in` and `fill` in `src/panel/leave_tests.blood`: say what it holds and how it gets there. [Memory](architecture.md#memory) says what may stay.
6. If it calls macOS, set a flag in the handler and act on it in the main loop. Declare the call in `src/system/mac.blood` and list its symbol in `package.blood`.
7. Draw lists with `selection()` from `src/look/flood.blood`, so that they move like every other list.
8. Take its words, row layout and colours from [Words, rows and colours](interface.md).
9. Add tests for its logic, then run `make check-feature id=…` with the name of its folder, and `make check-feature` once at the end.

[Monitor](../src/monitor/monitor.blood) is a complete example with a screen, in a namespace of its own. [The panel](../src/panel/door.blood) lends it what it needs and applies what it asks for. Add such a folder to `ISOLATED` in `tools/layers.blood`, count its bytes in `held`, and give it a limit in [limits.blood](../src/panel/limits.blood). One test fills it with the largest data that a person can bring and has to stay below that limit, as in [limits_tests.blood](../src/panel/limits_tests.blood). *Force quit* in `src/panel/menu.blood` is one without.

When the feature is off, it must do no work and hold no shortcut.
