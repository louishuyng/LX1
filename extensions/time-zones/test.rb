require "json"
require "open3"
require "tmpdir"
require_relative "time_zones"

ENV["TZ"] = "Europe/Paris"

def destination(source, date, time, city)
  rows = TimeZones.convert(source, date, time)
  raise unless ENV["TZ"] == "Europe/Paris"
  raise unless rows.size == 17 && rows.none? { |row| row[:city] == source }
  rows.find { |row| row[:city] == city }
end

raise unless destination("New York", "2025-03-09", "01:59", "UTC")[:time] == "2025-03-09 06:59 +00:00"
raise unless destination("New York", "2025-03-09", "03:00", "UTC")[:time] == "2025-03-09 07:00 +00:00"
raise unless destination("UTC", "2025-11-02", "05:30", "New York")[:time] == "2025-11-02 01:30 -04:00"
raise unless destination("UTC", "2025-11-02", "06:30", "New York")[:time] == "2025-11-02 01:30 -05:00"
raise unless destination("Kathmandu", "2024-02-29", "05:45", "UTC")[:time] == "2024-02-29 00:00 +00:00"
raise unless destination("Berlin", "2025-01-01", "01:00", "UTC")[:time] == "2025-01-01 00:00 +00:00"
yesterday = destination("Sydney", "2025-01-01", "00:30", "Los Angeles")
raise unless yesterday[:days] == -1 && yesterday[:time] == "2024-12-31 05:30 -08:00"
raise unless destination("Honolulu", "2025-01-01", "23:30", "Auckland")[:days] == 1

[
  ["../../UTC", "2024-01-01", "00:00"],
  ["UTC", "2024-1-1", "00:00"],
  ["UTC", "2025-02-29", "12:00"],
  ["UTC", "2025-04-31", "12:00"],
  ["UTC", "2024-01-01", "24:00"],
  ["UTC", "2024-01-01", "12:60"],
  ["UTC", "2024-01-01", "12:00Z"],
  ["UTC", nil, []]
].each do |input|
  begin
    TimeZones.convert(*input)
    raise "accepted #{input.inspect}"
  rescue ArgumentError
    raise unless ENV["TZ"] == "Europe/Paris"
  end
end

def new_york(date, time)
  { on: "send", screen: "input", values: { source: "New York", date: date, time: time } }
end

copy = { on: "pick", screen: "cities", action: "copy", id: "Asia/Ho_Chi_Minh" }
invalid = [
  [new_york("2025-03-09", "02:30"), "time", "skips"],
  [new_york("2025-11-02", "01:30"), "time", "UTC: 2025-11-02 05:30 or 2025-11-02 06:30"],
  [new_york("2025-02-29", "12:00"), "date", "valid date"],
  [new_york("2025-02-28", "25:00"), "time", "23:59"],
  [{ on: "send", screen: "input", values: { date: "2025-02-28", time: "12:00" } }, "source", "city"]
]
events = [
  { on: "open" }, *invalid.map(&:first),
  new_york("2025-07-14", "17:30"), copy, copy.merge(id: "unknown"),
  { on: "back", screen: "input" }, copy
]
numbered = [
  { on: "open", n: 0, settings: {} },
  { on: "open", n: 1, settings: { source: "Berlin" } },
  { on: "open", n: 2, settings: { source: "../../UTC" } },
  new_york("2025-07-14", "17:30").merge(n: 3), copy.merge(n: 4),
  invalid.first.first.merge(n: 5), copy.merge(n: 6),
  { on: "open", n: "7" }
]

Dir.mktmpdir do |dir|
  input = (numbered + events).map { |event| JSON.generate(event) }.join("\n") + "\n"
  command = JSON.parse(File.read(File.join(__dir__, "lx1.json"))).fetch("run")
  out, err, status = Open3.capture3({ "LX1_DATA" => dir }, *command, chdir: __dir__, stdin_data: input)
  raise err unless status.success? && err.empty?
  raise unless Dir.empty?(dir)
  lines = out.lines.map { |line| JSON.parse(line) }
  replies = lines.shift(9)
  raise unless lines.size == events.size - 1 + invalid.size
  form = lines.shift
  raise unless form == JSON.parse(File.read(File.join(__dir__, "shots/2.json")))
  raise unless lines.first == JSON.parse(File.read(File.join(__dir__, "shots/3.json")))
  retry_screen, notice = lines.first(2)
  invalid.each do |event, field, reason|
    correction, message = lines.shift(2)
    raise unless message["do"] == "say" && message["text"].include?(reason)
    expected = form["fields"].map do |item|
      id = item["id"]
      value = event[:values].fetch(id.to_sym, item["value"])
      item.merge("value" => value).merge(id == field ? { "wrong" => message["text"] } : {})
    end
    raise unless correction == form.merge("fields" => expected)
  end
  list, copied, unknown, stale = lines
  raise unless list == JSON.parse(File.read(File.join(__dir__, "shots/1.json")))
  raise unless copied == { "do" => "copy", "text" => "Ho Chi Minh City: 2025-07-15 04:30 +07:00" }
  raise unless unknown["do"] == "say" && stale["do"] == "say"

  berlin = form["fields"].map(&:dup)
  berlin.first["value"] = "Berlin"
  raise unless replies == [
    form.merge("n" => 0), form.merge("fields" => berlin, "n" => 1), form.merge("n" => 2),
    list.merge("n" => 3), copied.merge("n" => 4),
    retry_screen.merge("n" => 5), notice.merge("n" => 5), stale.merge("n" => 6), form
  ]
end
# The hand positions repeat every 12 hours, but the face must change.
times = %w[05:30 05:59 06:00 09:15 17:30 17:59 18:00 23:45]
requests = times.map do |time|
  JSON.generate(on: "send", screen: "input", values: { source: "London", date: "2025-01-14", time: time })
end
out, status = Open3.capture2("/usr/bin/ruby", "main.rb", chdir: __dir__, stdin_data: requests.join("\n") + "\n")
raise unless status.success? && out.lines.size == times.size
hands = out.lines.map do |line|
  items = JSON.parse(line).fetch("items")
  ids = []
  items.each do |row|
    mark = row.fetch("mark")
    raise unless row["icon"] == "clock" && JSON.generate(mark).bytesize <= 1024
    ids << mark.fetch("id")
    ids.concat(mark.fetch("shapes").map { |shape| shape.fetch("id") })
  end
  raise unless ids.uniq == ids
  items.find { |row| row["title"] == "UTC" }.fetch("mark").fetch("shapes")
end
hands.zip(%w[night night day day day day night night]).each do |shapes, face|
  raise unless shapes.map { |s| s["fill"] } == [face, "text", face, "text", "text"]
  raise unless shapes[2]["points"] == shapes[3]["points"]
end
raise unless hands[0][3]["points"] == hands[4][3]["points"]
raise unless hands[0][3]["points"].last(2) == [0.5687488, 0.756574]
raise unless hands[0][1]["points"].last(2) == [0.5, 0.90625]
raise unless hands[2][1]["points"].last(2) == [0.5, 0.09375]
raise unless hands[3][1]["points"].last(2) == [0.90625, 0.5]
raise unless hands[7][1]["points"].last(2) == [0.09375, 0.5]
puts "time-zones: ok"
