# Case Converter

Enter up to 4,000 UTF-8 bytes of text. Line breaks separate words. Press <kbd>⌘↵</kbd> to convert the text.

Choose camelCase, PascalCase, snake_case or kebab-case with <kbd>↑</kbd> and <kbd>↓</kbd>. Press <kbd>↵</kbd> to copy the selected text without its label. Press <kbd>Esc</kbd> to edit the input.

The marks `aB`, `AB`, `a_b` and `a-b` identify the four styles. Bold text shows which letters changed case and which separators were added or replaced. For `http server 24`, only the `S` in `httpServer24` turns bold. Results that need more than 32 text segments appear without highlighting. Search and copy always use the full result.

For example, `Đà Nẵng HTTPServer24` becomes `đà_nẵng_http_server_24` in snake case. Spaces and punctuation separate words. An acronym ends where the next capitalised word starts. Consecutive digits stay together. Vietnamese accents stay with their letters.

## What it uses

Case Converter runs on the Ruby that comes with macOS. It reads only the form input, never the clipboard or your files. It saves nothing, starts no programs and makes no network requests. LX1 copies text only when you select a result and press <kbd>↵</kbd>.
