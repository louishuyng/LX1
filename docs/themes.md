# Write a theme

LX1 comes with ten themes. You can add your own in Settings or as a small JSON file.

## Built-in themes

*Silver* (the default), *Catppuccin*, *One Dark*, *Dracula*, *Tokyo Night*, *Gruvbox*, *Nord*, *Solarized*, *GitHub* and *Rosé Pine*. Each one has light and dark colours.

Choose one under *Settings* → *Look* → *Colour* → *Theme*. *Appearance* in the same group sets which colours LX1 uses: *Follow system* (the default) switches with macOS, and *Light* or *Dark* stays all day.

## Make a theme in Settings

In *Look*, select *Theme* and press <kbd>⌘K</kbd>.

| Action | Key | What it does |
|---|---|---|
| *Add theme* | <kbd>⌘N</kbd> | Starts with the colours you use now |
| *Edit theme* | <kbd>⌘E</kbd> | Changes a theme you made |
| *Duplicate theme* | <kbd>⌘D</kbd> | Starts with a copy of the selected theme |
| *Show in Finder* | <kbd>⇧⌘R</kbd> | Shows the file of a theme you made |
| *Move theme to Trash* | <kbd>⌘⌫</kbd> | Removes a theme you made. If you use it now, LX1 switches to Silver |

Built-in themes offer only *Add theme* and *Duplicate theme*.

In the editor, type a name and three colours for *Light* and for *Dark*: *Surface*, *Ink* and *Accent*. <kbd>Tab</kbd> moves to the next field and <kbd>⇧Tab</kbd> to the one before. Leave all three fields of one side empty to use the remaining side in both appearances.

The previews show the draft with its contrast and leave your saved theme alone. Press <kbd>⌘S</kbd> to save. <kbd>Esc</kbd> closes the editor. If you changed something, LX1 asks first: <kbd>Esc</kbd> keeps editing and <kbd>⌘⌫</kbd> discards the changes.

## Write the file yourself

Save this UTF-8 JSON file as `~/.config/lx1/themes/night-shift.json`:

```json
{
  "name": "Night Shift",
  "light": { "surface": "#f8f9fb", "ink": "#18191d", "accent": "#434b60" },
  "dark": { "surface": "#141416", "ink": "#f4f4f5", "accent": "#ccd2e1" }
}
```

Close Settings and open it again. LX1 reads the folder each time Settings opens, and when it starts with a theme of your own. Then choose *Night Shift* under *Theme*.

The filename before `.json` is the theme ID. Use one or more lowercase letters (`a–z`), digits (`0–9`) or hyphens. To rename the theme without changing its ID, edit `name`. Use 1 to 40 characters without control characters.

Include `light`, `dark` or both. Each needs three colours in `#rrggbb` format: `surface` for the background, `ink` for text and `accent` for highlights. Add `"keyInk": "#434b60"` inside a side to set the colour of the key labels. Without it they use the `ink` of that side. LX1 ignores unknown fields.

## Contrast and limits

- **Text:** LX1 warns when the contrast of `ink` against `surface` falls below 4.5:1. It still accepts the theme.
- **Accent:** it needs a contrast of at least 3:1 against `surface`.
- **File:** a regular file of at most 16 KB (16,384 bytes), not a symbolic link.
- **Folder:** LX1 checks the first 50 `.json` entries in filename order. Invalid themes count too.

An invalid theme stays in the list and shows the reason. Fix the file before you use it. If one side is wrong, fix or remove that side. If LX1 cannot read the theme you use, it switches to Silver and says *Theme unavailable*.
