# How Ports is made

Ports sends a confirmation form when you choose *stop…*, and does not act until you submit it. Install Ports from Muỗi’s store: type `/store`, press <kbd>↵</kbd>, then select Ports and press <kbd>↵</kbd> to install it. Or copy the [extension folder](../../extensions/ports/) to `~/.config/muoi/extensions`. Then type `ports` and press <kbd>↵</kbd> to open it.

1. On `{"on":"open"}`, the [Ruby program](../../extensions/ports/ports.rb) reads listening TCP ports with `lsof` and sends a list. A row ID combines a process ID with a port.
2. When you choose *stop…*, Muỗi sends the screen, row and action.

   ```json
   {"on":"pick","screen":"ports","id":"1234:5000","action":"stop"}
   ```

3. The program looks up the listener and sends a form. Its ID names the process and its `how` field controls the choice.

   ```ruby
   def show_stop(listener)
     fields = [{ id: "how", label: "how", options: [ASK, FORCE], value: ASK }]
     tell(show: "form", id: "stop #{listener[:pid]}", title: "stop #{listener[:name]}", send: "stop it", fields: fields)
   end
   ```

4. On submit, Muỗi returns the choice. The program handles the request and sends back a message. Closing the form does not submit it.

   ```json
   {"on":"send","screen":"stop 1234","values":{"how":"ask it to quit"}}
   ```

See [A form](../extensions.md#a-form) for the screen format.
