require "json"
require_relative "convert"

STYLES = { "camel" => "camelCase", "pascal" => "PascalCase",
           "snake" => "snake_case", "kebab" => "kebab-case" }.freeze
MARKS = { "camel" => "aB", "pascal" => "AB", "snake" => "a_b", "kebab" => "a-b" }.freeze

def title_runs(title, source, words, separator)
  pieces = []
  words.each_with_index do |word, i|
    original, gap = source[i]
    before = original.scan(/\X/)
    after = word.scan(/\X/)
    # Capitalising the first letter can expand it (ß → Ss). Align the rest from the end.
    extra = after.size - before.size
    after.each_with_index do |letter, j|
      pieces << [letter, j < extra || letter != before[j - extra]]
    end
    if !separator.empty? && i < words.size - 1
      pieces << [separator, !gap.include?(separator)]
    end
  end

  runs = []
  pieces.chunk(&:last).each do |changed, group|
    return if runs.size == 32
    run = { text: group.map(&:first).join }
    run.merge!(tone: "accent", bold: true) if changed
    runs << run
  end
  return unless runs.any? { |run| run[:bold] }
  # Removing a gap can join two graphemes. Never split one across runs.
  runs if runs.flat_map { |run| run[:text].scan(/\X/) } == title.scan(/\X/)
end

def tell(n, message)
  message = message.merge(n: n) if n.is_a?(Integer)
  puts JSON.generate(message)
  $stdout.flush
end

def show_form(n, value = "", wrong = nil)
  # Never echo a value the multiline field cannot hold.
  if value.valid_encoding? && value.bytesize <= 100_000
    field = { id: "text", label: "Text", hint: "Enter words or an identifier", lines: true }
    field.merge!(value: value, wrong: wrong) if wrong
    tell(n, show: "form", id: "input", title: "Case Converter", send: "convert", fields: [field])
  end
  tell(n, do: "say", text: wrong) if wrong
end

results = {}
while (line = $stdin.gets)
  event = JSON.parse(line)
  n = event["n"]
  case event["on"]
  when "open"
    results = {}
    show_form(n)
  when "send"
    results = {}
    text = event.dig("values", "text")
    text = "" unless text.is_a?(String)
    begin
      items = []
      each_conversion(text) do |id, title, source, words, separator|
        results[id] = title
        item = { id: id, title: title, note: STYLES.fetch(id), icon: "text", mark: MARKS.fetch(id) }
        runs = title_runs(title, source, words, separator)
        item[:titleRuns] = runs if runs
        items << item
      end
      tell(n, show: "list", id: "results", title: "Case Converter",
           items: items, actions: [{ id: "copy", title: "copy", icon: "clipboard" }])
    rescue InvalidText => e
      show_form(n, text, e.message)
    end
  when "pick"
    text = results[event["id"]]
    if event["screen"] == "results" && event["action"] == "copy" && text
      tell(n, do: "copy", text: text)
    else
      tell(n, do: "say", text: "go back and convert the text again")
    end
  when "back"
    results = {}
  end
end
