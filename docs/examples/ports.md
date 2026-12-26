# How Ports is made

Ports sends a form when the user chooses *stop…* on a listener, and acts only after the user submits it.

The [Ruby program](../../extensions/ports/ports.rb) reads the listening TCP ports with `lsof` and sends a `list` screen. The form ties the stop request to the selected process and lets the user choose how to stop it.
