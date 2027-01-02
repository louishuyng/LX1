require "json"
require_relative "formatter"

ACTIONS = [{ id: "pretty", title: "copy formatted", icon: "clipboard" },
           { id: "minified", title: "copy minified", icon: "clipboard" }].freeze

def tell(n, message)
  message = message.merge(n: n) if n.is_a?(Integer)
  puts JSON.generate(message)
  $stdout.flush
end

def show_form(n, value = "", wrong = nil)
  # Never echo a value the multiline field cannot hold.
  if value.valid_encoding? && value.bytesize <= 100_000
    field = { id: "text", label: "JSON", hint: "Paste JSON here", lines: true }
    field.merge!(value: value, wrong: wrong) if wrong
    tell(n, show: "form", id: "input", title: "JSON Tools", send: "validate", fields: [field])
  end
  tell(n, do: "say", text: wrong) if wrong
end

def preview(pretty, formatter)
  lines = pretty.lines
  shown = lines.first(40)
  text = "```json\n#{shown.join.chomp}\n```"
  text << "\n\nFirst 40 lines. Copy includes all #{lines.size} lines." if lines.size > 40
  page = { show: "page", id: "result", title: "Valid JSON", text: text, actions: ACTIONS }
  return page unless formatter.first_repeat

  key, first, second = formatter.first_repeat
  # The warning is Markdown, unlike the fenced JSON below it.
  name = key.match?(/\A[\p{L}\p{N} .-]{1,32}\z/) ? " “#{key}”" : ""
  label = "Repeated key#{name} on lines #{first} and #{second}."
  detail = formatter.repeat_count == 1 ? "Both values kept." : "#{formatter.repeat_count} repeats in total. All values kept."
  text.prepend("#{label} #{detail}\n\n")
  if second <= shown.size
    page[:codeMarks] = [{ block: 1, lines: [first, second], tone: "warning", label: label, detail: detail }]
  end
  page
end

def show_result(n, text)
  formatter = Formatter.new(text)
  results = formatter.format
  tell(n, preview(results["pretty"], formatter))
  results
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
      results = show_result(n, text)
    rescue Formatter::Invalid => e
      show_form(n, text, e.message)
    end
  when "pick"
    text = results[event["action"]]
    if event["screen"] == "result" && ["", "item"].include?(event["id"]) && text
      tell(n, do: "copy", text: text)
    else
      tell(n, do: "say", text: "go back and validate the JSON again")
    end
  when "back"
    results = {}
  end
end
