# How Blood Rush is made

Install Blood Rush from the LX1 Store, or copy its [extension folder](../../extensions/blood-rush/) to `~/.config/lx1/extensions`. Type `blood rush` in LX1, select Blood Rush and press <kbd>↵</kbd>.

![Example Blood Rush result of 85 words a minute and 92% exactness in a 30-second test.](../media/steps/blood-rush-result.webp "In this example, the best score rose from 78 words a minute.")

1. On `{"on":"open"}`, the [Ruby program](../../extensions/blood-rush/blood_rush.rb) chooses words and sends a `type` screen. Its screen ID is `test`. The actions are `again` for new words and `modes` for the list of durations.
2. LX1 starts the timer on the first key. When time runs out or the user finishes, LX1 sends the counts:

   ```json
   {
     "on": "typed",
     "screen": "test",
     "ms": 30000,
     "right": 212,
     "wrong": 9,
     "keys": 230,
     "done": false
   }
   ```

3. The program calculates speed and exactness:

   ```ruby
   def result_of(event)
     { "speed" => (event["right"] * 12_000.0 / [event["ms"], 1].max).round, "exact" => (event["right"] * 100.0 / [event["keys"], 1].max).round }
   end
   ```

4. The result page shows **85 words a minute** and **92% exactness**. If the previous best for 30 seconds was 78, the bars share one scale and the difference reads **+7 WPM**. A 15-second test has its own record.
5. The program writes a new best to `results.json` only for a positive score that beats the previous record or sets the first one. If saving fails, the result page shows the score and explains that it was not saved. The previous record stays intact.

See [A text to type](../extensions.md#a-text-to-type) for the screen format.
