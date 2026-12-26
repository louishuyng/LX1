# How Blood Rush is made

Blood Rush asks Muỗi to run a typing test, then saves the best score for each duration in `results.json`.

The [Ruby program](../../extensions/blood-rush/blood_rush.rb) chooses words and sends a `type` screen. Muỗi counts the keystrokes and sends the result back. The program compares its speed with the saved best and sends a result page.
