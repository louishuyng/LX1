# Picks the words, keeps the best results and says how a test went. Muỗi draws the typing and counts it.
require "json"

LENGTHS = [15, 30, 60].freeze
# More than anyone types in a second, so the text never ends before the time does.
WORDS_A_SECOND = 5
WORDS = File.readlines(File.join(__dir__, "words.txt"), chomp: true, encoding: "UTF-8").freeze
DATA = ENV["MUOI_DATA"].to_s
FILE = File.join(DATA, "results.json")

def tell(message)
  puts JSON.generate(message)
  $stdout.flush
end

def read_kept
  kept = JSON.parse(File.read(FILE, encoding: "UTF-8"))
  return kept if kept.is_a?(Hash) && kept["best"].is_a?(Hash) && LENGTHS.include?(kept["length"])

  { "length" => 30, "best" => {} }
rescue SystemCallError, JSON::ParserError
  { "length" => 30, "best" => {} }
end

# Written beside the old file and then moved over it, so a stop in between loses nothing.
def save(kept)
  return if DATA.empty?

  File.write("#{FILE}.new", JSON.generate(kept))
  File.rename("#{FILE}.new", FILE)
rescue SystemCallError => e
  tell(do: "say", text: "could not save it: #{e.class.name.split("::").last}")
end

def some_words(count)
  words = []
  words << (WORDS - words.last(1)).sample while words.length < count
  words.join(" ")
end

def show_test(seconds)
  actions = [{ id: "again", title: "new words" }, { id: "modes", title: "choose a length" }]
  tell(show: "type", id: "test", title: "#{seconds} seconds", text: some_words(seconds * WORDS_A_SECOND), seconds: seconds, actions: actions)
end

def show_lengths(kept)
  items = LENGTHS.map do |seconds|
    best = kept["best"][seconds.to_s]
    { id: seconds.to_s, title: "#{seconds} seconds", note: best ? "best #{best["speed"]} words a minute" : "" }
  end
  tell(show: "list", id: "modes", title: "length", items: items, actions: [{ id: "start", title: "start" }])
end

# Five letters are a word, spaces too. Muỗi counts the same way while you type.
def result_of(event)
  { "speed" => (event["right"] * 12_000.0 / [event["ms"], 1].max).round, "exact" => (event["right"] * 100.0 / [event["keys"], 1].max).round }
end

def show_result(seconds, result, before, is_best)
  about =
    if result["speed"].zero? then "Too few right letters for a result."
    elsif is_best && before then "Your best in #{seconds} seconds. It was #{before["speed"]}."
    elsif is_best then "Your first result in #{seconds} seconds, so it is your best."
    else "Your best in #{seconds} seconds is #{before["speed"]}."
    end
  best = is_best ? result : before
  facts = [
    { name: "speed", value: "#{result["speed"]} words a minute" },
    { name: "exactness", value: "#{result["exact"]}%" },
    { name: "best", value: best ? "#{best["speed"]} words a minute, #{best["exact"]}%" : "none yet" }
  ]
  actions = [{ id: "again", title: "again" }, { id: "modes", title: "choose a length" }]
  tell(show: "page", id: "result", title: "result", text: "# #{result["speed"]} words a minute\n\n#{about}", facts: facts, actions: actions)
end

kept = read_kept
while (line = $stdin.gets)
  event = JSON.parse(line)
  case event["on"]
  when "open" then show_test(kept["length"])
  when "typed"
    result = result_of(event)
    key = kept["length"].to_s
    before = kept["best"][key]
    is_best = result["speed"].positive? && (before.nil? || result["speed"] > before["speed"])
    if is_best
      kept["best"][key] = result
      save(kept)
    end
    show_result(kept["length"], result, before, is_best)
  when "pick"
    case event["action"]
    when "again" then show_test(kept["length"])
    when "modes" then show_lengths(kept)
    when "start"
      seconds = event["id"].to_i
      next unless LENGTHS.include?(seconds)

      kept["length"] = seconds
      save(kept)
      show_test(seconds)
    end
  end
end
