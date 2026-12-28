# 4. Keep new settings out of the lists that 1.1.4 replaces

- **Status:** accepted on 2026-12-28 by Louis Huy Nguyen.
- **Scope:** appearance, shortcuts, features and choices. The defaults domain, panel centre and user files do not move.

## Context

Version 1.1.4 reads six appearance settings. Changing text size there replaces the whole list, discarding any new settings that a later version put in it. Merely reading the list does not do this. The same problem affects an unfamiliar shortcut when someone records a key. Changing only the new writer to preserve unknown lines cannot fix a writer already shipped.

## Decision

Keep the six existing Look IDs, the first 67 actions and leader, the first 16 features and the first 15 choices in their original lists. Append to the ID tables, not necessarily to the screen. The new entries live in `lookPlus`, `keysPlus`, `featuresPlus` and `choicesPlus` in the same defaults domain. A setting keeps its ID. The name of the list distinguishes a feature from its shortcut.

Read without writing. If the extra list is absent, accept additions that a preview wrote in the original list. On an edit, save those additions first and read them back before removing their old copies. Compare the current settings with the last effective values and apply just the changes to the lists on disk. Keep unknown lines. A reset removes the override but leaves `schema=1` so an old preview value cannot return. Do not rewrite a group with an unfamiliar schema.

A custom size stores `window=custom`, `window-points` and the original preset as `window-base` in the extra list. Keep the original preset where 1.1.4 can read it. No preset line means medium. Use Custom only while the preset still matches. A different preset wins without throwing away the points. The appearance reader validates the pair. Choosing a preset keeps the pair, resetting the size clears it.

Resolve older shortcuts first. A later action can use its recorded shortcut or its default only when free. A missing line, an explicit default and `none` are distinct. A conflict changes the effective binding, not the recorded choice. Only recording or resetting that action changes its override.

## Consequences

A rollback needs no restore operation. After upgrading again, a change in an older version still counts. A preset written with the same value, or changed and changed back between reads, is indistinguishable from no change. Reading back a defaults value confirms the process can see it, not that two lists form an atomic disk transaction. A preview that wrote new settings into the old list cannot be protected if someone edits that list in 1.1.4 before the new writer saves it.

See [architecture](../architecture.md), [privacy](../privacy.md) and the [preference tests](../../src/panel/preferences.blood).
