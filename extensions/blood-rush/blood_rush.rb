# Picks the words, keeps the best results and says how a test went. LX1 draws the typing and counts it.
require "json"

LENGTHS = [15, 30, 60].freeze
# More than anyone types in a second, so the text never ends before the time does.
WORDS_A_SECOND = 5
WORDS = File.readlines(File.join(__dir__, "words.txt"), chomp: true, encoding: "UTF-8").freeze
DATA = ENV["LX1_DATA"].to_s
FILE = File.join(DATA, "results.json")

def tell(message)
  message[:n] = @request_n if @request_n.is_a?(Integer)
  puts JSON.generate(message)
  $stdout.flush
end

def read_kept
  fallback = { "length" => 30, "best" => {} }
  return fallback if DATA.empty?

  kept = JSON.parse(File.read(FILE, encoding: "UTF-8"))
  return fallback unless kept.is_a?(Hash)

  length = kept["length"]
  fallback["length"] = length if length.is_a?(Integer) && LENGTHS.include?(length)
  return fallback unless kept["best"].is_a?(Hash)

  LENGTHS.each do |seconds|
    record = kept["best"][seconds.to_s]
    next unless record.is_a?(Hash)
    next unless record["speed"].is_a?(Integer) && record["speed"].positive?
    next unless record["exact"].is_a?(Integer) && record["exact"].between?(0, 100)

    fallback["best"][seconds.to_s] = record.slice("speed", "exact")
  end
  fallback
rescue SystemCallError, JSON::ParserError, EncodingError
  fallback
end

# Written beside the old file and then moved over it, so a stop in between loses nothing.
def save(kept)
  return false if DATA.empty?

  File.write("#{FILE}.new", JSON.generate(kept))
  File.rename("#{FILE}.new", FILE)
  true
rescue SystemCallError
  false
end

def some_words(count)
  words = []
  words << (WORDS - words.last(1)).sample while words.length < count
  words.join(" ")
end

def show_test(seconds)
  actions = [{ id: "again", title: "new words", icon: "refresh" }, { id: "modes", title: "choose a length", icon: "clock" }]
  tell(show: "type", id: "test", title: "#{seconds} seconds", text: some_words(seconds * WORDS_A_SECOND), seconds: seconds, actions: actions)
end

def show_lengths(kept)
  items = LENGTHS.map do |seconds|
    best = kept["best"][seconds.to_s]
    { id: seconds.to_s, title: "#{seconds} seconds", icon: "clock", note: best ? "best #{best["speed"]} words a minute" : "" }
  end
  tell(show: "list", id: "modes", title: "Length", items: items, actions: [{ id: "start", title: "start", icon: "play" }])
end

# Five letters are a word, spaces too. LX1 counts the same way while you type.
def result_of(event)
  { "speed" => (event["right"] * 12_000.0 / [event["ms"], 1].max).round, "exact" => (event["right"] * 100.0 / [event["keys"], 1].max).round }
end

def result_parts(speed, previous, about, facts)
  inset = { kind: "space", w: "inset" }
  row = ->(height, *parts) { { kind: "row", h: height, parts: [inset, *parts, inset] } }
  heading = [{ kind: "text", text: "#{speed} wpm", size: 22, bold: true }]
  if previous
    heading << { kind: "text", text: "%+d WPM" % (speed - previous),
                 tone: speed > previous ? "good" : "text", w: "1fr", align: "right" }
  end
  scale = [speed, previous.to_i, 1].max
  gap = { kind: "space", w: 8 }
  rows = [["Previous best", previous], ["This run", speed]].map do |label, value|
    row.call(24, { kind: "text", text: label, w: 112 }, gap,
             { kind: "bar", hold: value.to_i.fdiv(scale) }, gap,
             { kind: "text", text: value ? value.to_s : "—", w: 40, align: "right" })
  end
  [{ kind: "scroll", parts: [
    row.call(26, *heading),
    *rows,
    *about.split(/(?<=,) /).map { |line| row.call(20, { kind: "text", text: line, w: "1fr" }) },
    row.call(26, { kind: "text", text: "Information", bold: true }),
    { kind: "facts", facts: facts }
  ] }]
end

def show_result(seconds, result, before, is_best, saved)
  about =
    if result["speed"].zero? then "Too few right letters for a result."
    elsif !saved then "Could not save this result. Check the extension data folder."
    elsif is_best && before then "Your best in #{seconds} seconds. It was #{before["speed"]}."
    elsif is_best then "Your first result in #{seconds} seconds, so it is your best."
    else "Your best in #{seconds} seconds is #{before["speed"]}."
    end
  best = is_best && saved ? result : before
  facts = [
    { name: "Speed", value: "#{result["speed"]} words a minute" },
    { name: "Exactness", value: "#{result["exact"]}%", progress: result["exact"] / 100.0 },
    { name: "Best", value: best ? "#{best["speed"]} words a minute, #{best["exact"]}%" : "none yet" }
  ]
  facts.last[:tone] = "good" if is_best && saved
  if before
    delta = result["speed"] - before["speed"]
    facts << { name: "Vs previous best", value: "%+d words a minute" % delta }
  end
  actions = [{ id: "again", title: "again", icon: "refresh" }, { id: "modes", title: "choose a length", icon: "clock" }]
  page = { show: "page", id: "result", title: "Result", text: about, facts: facts, actions: actions }
  page[:parts] = result_parts(result["speed"], before && before["speed"], about, facts) if saved
  page.merge!(kind: "failed", head: "Result not saved", text: "#{about}\n#{result["speed"]} words a minute, #{result["exact"]}% exact.") unless saved
  tell(page)
end

kept = read_kept
while (line = $stdin.gets)
  event = JSON.parse(line)
  @request_n = event["n"]
  case event["on"]
  when "open" then show_test(kept["length"])
  when "typed"
    result = result_of(event)
    key = kept["length"].to_s
    before = kept["best"][key]
    is_best = result["speed"].positive? && (before.nil? || result["speed"] > before["speed"])
    saved = true
    if is_best
      updated = kept.merge("best" => kept["best"].merge(key => result))
      saved = save(updated)
      kept = updated if saved
    end
    show_result(kept["length"], result, before, is_best, saved)
  when "pick"
    case event["action"]
    when "again" then show_test(kept["length"])
    when "modes" then show_lengths(kept)
    when "start"
      seconds = event["id"].to_i
      next unless LENGTHS.include?(seconds)

      kept["length"] = seconds
      saved = save(kept)
      show_test(seconds)
      tell(do: "say", text: "Could not save the length for next time.") unless saved
    end
  end
end
