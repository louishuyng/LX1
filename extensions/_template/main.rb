# Shows a list of words, and a page about the one you choose.
require "json"

WORDS = {
  "hello" => "What you say when you meet someone.",
  "thanks" => "What you say when someone helped you.",
  "goodbye" => "What you say when you leave."
}.freeze
ACTIONS = [{ id: "read", title: "read" }, { id: "copy", title: "copy" }].freeze

def tell(message)
  puts JSON.generate(message)
  $stdout.flush
end

def show_list
  items = WORDS.map { |word, meaning| { id: word, title: word, note: meaning } }
  tell(show: "list", id: "words", title: "words", items: items, actions: ACTIONS)
end

while (line = $stdin.gets)
  event = JSON.parse(line)
  case event["on"]
  when "open" then show_list
  when "pick"
    word = event["id"]
    case event["action"]
    when "read" then tell(show: "page", title: word, text: "# #{word}\n\n#{WORDS[word]}")
    when "copy" then tell(do: "copy", text: word)
    end
  end
end
