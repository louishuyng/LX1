require "json"
require_relative "unix_time"

FORM = {
  show: "form", id: "input", title: "Unix Time", send: "convert",
  fields: [
    { id: "format", label: "Format", options: UnixTime::FORMATS, value: "seconds" },
    { id: "timestamp", label: "Timestamp", hint: "seconds, milliseconds or ISO 8601 with offset" }
  ]
}.freeze
LABELS = { "utc" => "UTC", "local" => "Local time", "seconds" => "Seconds", "milliseconds" => "Milliseconds" }.freeze

def tell(n, message)
  message = message.merge(n: n) if n.is_a?(Integer)
  puts JSON.generate(message)
end

def retry_form(input, message)
  format, timestamp = FORM[:fields].map(&:dup)
  timestamp[:value] = input["timestamp"] if input["timestamp"].is_a?(String)
  if format[:options].include?(input["format"])
    format[:value] = input["format"]
    timestamp[:wrong] = message
  else
    format[:wrong] = message
  end
  FORM.merge(fields: [format, timestamp])
end

def timeline(id, ms)
  fraction = ms / 1000.0
  rail = { kind: "line", w: 300, h: 60, width: 3, fill: "muted",
           id: "#{id}-rail", points: [0, 0.233333, 1, 0.233333] }
  shapes = [rail]
  if ms.positive?
    shapes << rail.merge(id: "#{id}-fill", fill: "accent", width: 4, points: [0, 0.233333, fraction, 0.233333])
  end
  shapes << rail.merge(id: "#{id}-tick", fill: "accent", width: 2, points: [fraction, 0.066667, fraction, 0.4])
  shapes << { kind: "text", id: "#{id}-value", text: "#{ms} ms", fill: "accent",
              x: 0, y: 28, w: 64, h: 24 }
  { kind: "canvas", id: "#{id}-fraction", h: 60, box: [300, 60], shapes: shapes }
end

def preview(id, text, ms)
  parts = [{ kind: "text", text: LABELS.fetch(id), tone: "muted" }]
  if id == "utc" || id == "local"
    parts << { kind: "text", text: text[0, 10], bold: true, size: 16, h: 20 }
    time, offset = text[11..-1].split(/(?=[Z+-])/)
    parts << { kind: "text", text: time, bold: true, size: 22, h: 26 }
    parts << { kind: "text", text: offset }
  else
    parts << { kind: "text", text: text, bold: true, size: 22, h: 26 }
  end
  parts << timeline(id, ms)
  parts << { kind: "row", parts: [
    { kind: "text", text: "0 ms", w: "1fr" },
    { kind: "text", text: "1,000 ms", align: "right", w: "1fr" }
  ] }
end

def results(values)
  ms = values.fetch("milliseconds").to_i % 1000
  offset = values.fetch("local")[/([+-]\d\d):00\z/, 1]
  marks = { "utc" => "Z", "local" => offset ? "%+d" % offset.to_i : "Loc", "seconds" => "s", "milliseconds" => "ms" }
  items = values.map do |id, text|
    facts = values.reject { |key, _| key == id }.map do |key, value|
      { name: LABELS.fetch(key), value: value }
    end
    { id: id, title: LABELS.fetch(id), note: text, icon: "clock", mark: marks.fetch(id),
      page: { text: text, facts: facts, parts: preview(id, text, ms) } }
  end
  { show: "list", id: "results", title: "Unix Time", items: items,
    actions: [{ id: "copy", title: "copy", icon: "clipboard" }] }
end

$stdout.sync = true
values = {}
$stdin.each_line do |line|
  event = JSON.parse(line)
  n = event["n"]
  case event["on"]
  when "open"
    values = {}
    tell(n, FORM)
  when "send"
    next unless event["screen"] == "input"

    input = event["values"]
    input = {} unless input.is_a?(Hash)
    values = {}
    begin
      values = UnixTime.convert(input["format"], input["timestamp"])
      tell(n, results(values))
    rescue ArgumentError => error
      tell(n, retry_form(input, error.message))
      tell(n, do: "say", text: error.message)
    end
  when "pick"
    next unless event["screen"] == "results" && event["action"] == "copy"

    value = values[event["id"]]
    tell(n, value ? { do: "copy", text: value } : { do: "say", text: "convert a timestamp first" })
  when "back"
    values = {} if event["screen"] == "input"
  end
end
