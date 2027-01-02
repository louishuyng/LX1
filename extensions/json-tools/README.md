# JSON Tools

Enter JSON and press <kbd>⌘↵</kbd> to validate it. If validation fails, correct the input in place.

The preview shows up to 40 lines with two spaces per level. If a key repeats in the same object, the warning gives the first pair’s line numbers in the full formatted JSON, before wrapping. It counts further repeats, including those beyond the preview. Long keys and keys with special characters may appear only in the JSON.

When both lines appear in the preview, versions of LX1 that support line marks can point to them. Otherwise, the warning still gives both line numbers. Copy Code copies only the JSON shown in the preview, without the warning or marks.

- <kbd>↵</kbd> copies the full formatted JSON.
- <kbd>⌘↵</kbd> copies the minified JSON.
- <kbd>Esc</kbd> returns to the input.

Only whitespace outside strings changes. Both copies keep duplicate keys, key order, escapes and numbers such as `12.50` and `1e+2`. Use at most 4,000 UTF-8 bytes and 64 nesting levels. Unicode surrogate escapes must come in pairs.

## What it uses

JSON Tools runs on the Ruby that comes with macOS. It reads only the form input, never the clipboard or your files. It saves nothing, starts no programs and makes no network requests. LX1 writes to the clipboard only when you choose a copy action.
