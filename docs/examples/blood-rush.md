# How Blood Rush is made

Blood Rush sends Muỗi a typing test and saves the best score for each duration. Install Blood Rush from Muỗi’s store: type `/store`, press <kbd>↵</kbd>, then select Blood Rush and press <kbd>↵</kbd> to install it. Or copy the [extension folder](../../extensions/blood-rush/) to `~/.config/muoi/extensions`. Then type `blood rush` and press <kbd>↵</kbd> to try it.

1. On `{"on":"open"}`, the [Ruby program](../../extensions/blood-rush/blood_rush.rb) chooses words and sends a `type` screen. Its screen ID is `test`. The actions are `again` for new words and `modes` for the list of durations.
2. Muỗi starts the timer on the first key. When time runs out or the user finishes, Muỗi sends the counts:

   ```json
   {"on":"typed","screen":"test","ms":30000,"right":212,"wrong":9,"keys":230,"done":false}
   ```

3. The program calculates speed and exactness:

   ```ruby
   def result_of(event)
     { "speed" => (event["right"] * 12_000.0 / [event["ms"], 1].max).round, "exact" => (event["right"] * 100.0 / [event["keys"], 1].max).round }
   end
   ```

4. If the speed beats the previous best for that duration, the program updates `results.json`. It sends a `page` with the result and best score.

See [What Muỗi sends](../extensions.md#what-muỗi-sends) for the event format.
