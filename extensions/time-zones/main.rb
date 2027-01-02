require "json"
require_relative "time_zones"

FORM = {
  show: "form", id: "input", title: "Time Zones", send: "convert",
  fields: [
    { id: "source", label: "From", options: TimeZones::ZONES.keys, value: "UTC" },
    { id: "date", label: "Date (YYYY-MM-DD)", hint: "2025-07-14" },
    { id: "time", label: "Time (HH:MM)", hint: "17:30" }
  ]
}.freeze

def tell(n, message)
  message = message.merge(n: n) if n.is_a?(Integer)
  puts JSON.generate(message)
end

def open_form(settings)
  return FORM unless settings.is_a?(Hash) && TimeZones::ZONES.key?(settings["source"])

  fields = FORM[:fields].map(&:dup)
  fields.first[:value] = settings["source"]
  FORM.merge(fields: fields)
end

def retry_form(input, error)
  fields = FORM[:fields].map(&:dup)
  fields.each do |field|
    value = input[field[:id]]
    if value.is_a?(String) && (!field[:options] || field[:options].include?(value))
      field[:value] = value
    end
    field[:wrong] = error.message if field[:id] == error.field
  end
  FORM.merge(fields: fields)
end

def hand(id, degrees, length, width, fill)
  radians = degrees * Math::PI / 180
  x = 0.5 + Math.sin(radians) * length / 32
  y = 0.5 - Math.cos(radians) * length / 32
  { kind: "line", id: id, points: [0.5, 0.5, x.round(7), y.round(7)],
    w: 32, h: 32, width: width, fill: fill }
end

def clock(id, hour, minute)
  face = hour.between?(6, 17) ? "day" : "night"
  angle = (hour % 12) * 30 + minute * 0.5
  { kind: "canvas", id: id, w: 32, h: 32, box: [32, 32], shapes: [
    { kind: "box", id: "#{id}-face", x: 1, y: 1, w: 30, h: 30, radius: 15, fill: face },
    hand("#{id}-minute", minute * 6, 13, 1.65, "text"),
    hand("#{id}-gap", angle, 8.5, 3.3, face),
    hand("#{id}-hour", angle, 8.5, 2.1, "text"),
    { kind: "box", id: "#{id}-pivot", x: 14, y: 14, w: 4, h: 4, radius: 2, fill: "text" }
  ] }
end

def results(rows)
  items = rows.each_with_index.map do |row, index|
    item = { id: row[:zone], title: row[:city], note: row[:time], icon: "clock",
             mark: clock("clock-#{index}", row[:hour], row[:minute]) }
    item[:tag] = "%+dd" % row[:days] unless row[:days].zero?
    item
  end
  { show: "list", id: "cities", title: "Time Zones", items: items,
    actions: [{ id: "copy", title: "copy time", icon: "clipboard" }] }
end

$stdout.sync = true
rows = []
$stdin.each_line do |line|
  event = JSON.parse(line)
  n = event["n"]
  case event["on"]
  when "open"
    rows = []
    tell(n, open_form(event["settings"]))
  when "send"
    next unless event["screen"] == "input"

    input = event["values"]
    input = {} unless input.is_a?(Hash)
    rows = []
    begin
      rows = TimeZones.convert(input["source"], input["date"], input["time"])
      tell(n, results(rows))
    rescue TimeZones::InvalidInput => error
      tell(n, retry_form(input, error))
      tell(n, do: "say", text: error.message)
    end
  when "pick"
    next unless event["screen"] == "cities" && event["action"] == "copy"

    row = rows.find { |item| item[:zone] == event["id"] }
    if row
      tell(n, do: "copy", text: "#{row[:city]}: #{row[:time]}")
    else
      tell(n, do: "say", text: "convert a time first")
    end
  when "back"
    rows = [] if event["screen"] == "input"
  end
end
