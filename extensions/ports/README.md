# Ports

Lists the programs you started that listen on a TCP port of this Mac, by port number.

- A laptop marks a loopback address. A link marks a wildcard or a specific network address.
- Select a wildcard listener to see its address and process together. “Listening on all addresses” describes the binding, not whether anyone can connect. Long labels and large lists may show the binding as text.
- <kbd>↵</kbd> shows the process ID, address and when it started.
- <kbd>⌘↵</kbd> opens the HTTP address in your browser.
- *copy address* copies the address and port. A wildcard address uses `localhost`.
- *stop…* asks how: ask the program to quit, or end it now.
- *refresh* reads up to 1,000 listeners again.

## What it uses

It runs `/usr/sbin/lsof` and `/bin/ps`, which come with macOS. It sees only the programs you started, because it runs as you. It checks the process ID, start time, name, address and port again when you submit the form. If any changed, it refuses to stop the process. It saves nothing and never goes online.
