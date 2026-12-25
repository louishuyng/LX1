# 2. A screen to type on, before three extensions need it

- **Status:** accepted by Louis Huy Nguyen on 2026-12-26. [A text to type](../extensions.md#a-text-to-type) describes the result.
- **Scope:** one more kind of screen, `type`. The rest of [ADR 1](0001-extensions-describe-screens.md) stands.

## Context

ADR 1 gives an extension lists, pages and forms, and says to look again when three real extensions need something else. Only one does: *Blood Rush*, a typing test, the first extension of the store.

None of the three screens can be a typing test. A form tells the program nothing until it is sent, so it cannot mark a wrong letter. If the program answered each key, every letter would wait for another process.

## Decision

Muỗi gets a `type` screen now. The program sends a text, a number of seconds and actions. Muỗi draws the text, marks each letter, runs the clock and sends the counts once, in a `typed` line.

- The program still sends no colours, sizes or positions, and Muỗi stays the only one that draws.
- `muoi` stays 1. An older Muỗi refuses the screen, and `from` in `muoi.json` says which version an extension needs.
- The program gets counts, not keys. It never learns what was typed.
- The rule of three stands for every other new kind of screen.

## Alternatives

- **Wait for three extensions:** follows ADR 1, but the store then opens without an example that shows what Muỗi can draw.
- **A form with one field:** needs no new code, but shows no mistakes while you type.
- **A typing test inside Muỗi:** the same work, and nobody else could use the screen, for example to practise code or the words of a language.
- **Let the program draw:** every idea fits, but ADR 1 gave this up so that all extensions look like one app.

## Consequences

- One new file, `ext_type.blood`, holds the screen. Muỗi has to keep `type` working for as long as it reads version 1.
- If no second extension uses it, we paid for a screen with one user.
- It checks letter by letter with input methods off, so a text in Vietnamese cannot be typed with Telex yet.

## Evidence

In a test without a window, 240 keys sent 1, 6 and 40 at a time all arrived, in order, with the space bar among them. So did five keys sent at the moment the screen appeared. Another test runs *Blood Rush* on the Ruby that comes with macOS 26: a start, two results, a choice of length, and what it saved. Nobody has typed on it with a real keyboard yet.

## When to look at this again

A second extension uses `type` and needs more than it has, or a year passes without one.
