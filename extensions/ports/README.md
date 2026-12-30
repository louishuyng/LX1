# Ports

Lists the programs you started that listen on a TCP port of this Mac, by port number.

- <kbd>↵</kbd> shows its command, its process and when it started.
- <kbd>⌘↵</kbd> opens `http://localhost:<port>` in your browser.
- *Copy address* copies `localhost:<port>`.
- *Stop…* asks how: ask the program to quit, or end it now.

## What it uses

It runs `/usr/sbin/lsof` and `/bin/ps`, which come with macOS. It sees only the programs you started, because it runs as you. It stops a program only after you send the form, saves nothing and never goes online.
