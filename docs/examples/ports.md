# How Ports is made

Install Ports from the LX1 Store, or copy its [extension folder](../../extensions/ports/) to `~/.config/lx1/extensions`. Type `ports` in LX1, select Ports and press <kbd>↵</kbd>.

![The Ports confirmation form has ask it to quit selected, with end it now available.](../media/steps/ports-confirm.webp "You can inspect both choices without submitting the form.")

1. On `{"on":"open"}`, the [Ruby program](../../extensions/ports/ports.rb) lists TCP listeners with `lsof`. Each row ID combines the process ID and port. A laptop marks a loopback address. A preview such as `*:3000 → node` means the process listens on all addresses.
2. Choose **Stop…** in <kbd>⌘</kbd><kbd>K</kbd> to inspect the confirmation form. Press <kbd>Esc</kbd> to leave it without sending a signal. Choosing **Stop…** sends this event, not a stop command:

   ```json
   { "on": "pick", "screen": "ports", "id": "1234:5000", "action": "stop" }
   ```

3. The extension checks the process start time and shows the name, port and process ID. The `how` field defaults to **Ask it to quit**. **End it now** stops the process without giving it time to save work.
4. Submitting the form sends the choice:

   ```json
   { "on": "send", "screen": "stop 1234", "values": { "how": "ask it to quit" } }
   ```

   The extension accepts the confirmation only once. It checks the listener and start time again before sending `TERM` or `KILL`. If the process changed or the check failed, it sends no signal.

See [A form](../extensions.md#a-form) for the screen format.
