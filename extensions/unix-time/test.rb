require "json"
require "open3"
require "tmpdir"
require_relative "unix_time"

ENV["TZ"] = "Asia/Ho_Chi_Minh"

before_epoch = UnixTime.convert("milliseconds", "-1")
raise unless before_epoch["utc"] == "1969-12-31T23:59:59.999Z"
raise unless before_epoch["seconds"] == "-0.001"
raise unless UnixTime.convert("seconds", "-0.001") == before_epoch
raise unless UnixTime.convert("seconds", "-1.02")["milliseconds"] == "-1020"
raise unless UnixTime.convert("seconds", "1000")["milliseconds"] == "1000000"
raise unless UnixTime.convert("milliseconds", "1000")["seconds"] == "1"
raise unless UnixTime.convert("ISO 8601", "1970-01-01T00:00:00Z")["seconds"] == "0"
raise unless UnixTime.convert("ISO 8601", "1969-12-31T23:30:00-00:30")["seconds"] == "0"
raise unless UnixTime.convert("ISO 8601", "2024-02-29T00:00:00.1Z")["utc"] == "2024-02-29T00:00:00.100Z"
raise unless UnixTime.convert("seconds", "200000000000.001")["milliseconds"] == "200000000000001"

{
  "seconds" => ["", nil, [], "1.0001", "1e3", "1.", "1x", "1\0", "999999999999"],
  "milliseconds" => ["-1.2", "+", "3 4", "1" * 1000],
  "minutes" => ["123"],
  "ISO 8601" => ["2024-02-29T00:00:00Z\n"] + %w[
    2025-02-29T12:00:00Z 2024-04-31T12:00:00Z 2024-02-29T24:00:00Z
    2024-02-29T12:60:00Z 2024-02-29T12:00:60Z 2024-02-29T12:00:00
    2024-02-29T12:00:00+14:01 2024-02-29T12:00:00-00:60 2024-02-29T12:00:00+0700
    2024-02-29T12:00:00.1234Z 2024-02-29T12:00:00Zx 0000-01-01T00:00:00Z
  ]
}.each do |format, inputs|
  inputs.each do |text|
    begin
      UnixTime.convert(format, text)
      raise "accepted #{format}: #{text.inspect}"
    rescue ArgumentError
    end
  end
end

send_time = { on: "send", screen: "input", values: { format: "ISO 8601", timestamp: "2025-02-28T15:00:00.123+07:00" } }
copy = { on: "pick", screen: "results", action: "copy" }
events = [{ on: "open" }, send_time]
%w[utc local seconds milliseconds].each { |id| events << copy.merge(id: id) }
events << copy.merge(id: "unknown") << { on: "back", screen: "input" } << copy.merge(id: "utc")
invalid = [
  { format: "ISO 8601", timestamp: "2025-02-28T15:00:00.123" },
  { format: "seconds", timestamp: "1.1234" },
  { format: "milliseconds", timestamp: "-1.2" }
]
invalid.each { |values| events << send_time.merge(values: values) }
events << send_time.merge(values: { format: "minutes", timestamp: "-1" })
events << send_time.merge(values: { format: "milliseconds", timestamp: "-1" })

events << send_time.merge(values: { format: "milliseconds", timestamp: "0" })

def check_timeline(list, ms)
  ids = []
  list.fetch("items").each do |item|
    parts = item.fetch("page").fetch("parts")
    canvas = parts.find { |part| part["kind"] == "canvas" }
    raise unless parts[0]["text"] == item["title"]
    result = parts.select { |part| part["size"] == 22 }
    value = item["note"].include?("T") ? item["note"].split("T").last.split(/[Z+-]/).first : item["note"]
    raise unless result.size == 1 && result.first.values_at("text", "h") == [value, 26]
    printed = parts.take_while { |part| part["kind"] == "text" }.drop(1).map { |part| part["text"] }.join
    raise unless printed == item["note"].delete("T")
    ids << canvas.fetch("id")
    shapes = canvas.fetch("shapes")
    ids.concat(shapes.map { |s| s.fetch("id") })
    tick, label = shapes.last(2)
    raise unless tick["points"].values_at(0, 2) == [ms / 1000.0] * 2
    raise unless label["text"] == "#{ms} ms" && label["x"].between?(0, 300 - label["w"])
  end
  raise unless ids == ids.uniq
end

numbered = [
  { on: "open", n: 0, settings: {} },
  send_time.merge(n: 3), copy.merge(id: "utc", n: 4),
  send_time.merge(values: invalid.first, n: 5), copy.merge(id: "utc", n: 6),
  { on: "open", n: "7" }
]

Dir.mktmpdir do |dir|
  input = (numbered + events).map { |event| JSON.generate(event) }.join("\n") + "\n"
  command = JSON.parse(File.read(File.join(__dir__, "lx1.json"))).fetch("run")
  out, err, status = Open3.capture3({ "LX1_DATA" => dir }, *command, chdir: __dir__, stdin_data: input)
  raise err unless status.success? && err.empty?
  raise unless Dir.empty?(dir)
  lines = out.lines.map { |line| JSON.parse(line) }
  replies = lines.shift(7)
  raise unless lines.size == events.size - 1 + invalid.size + 1
  form, list = lines.shift(2)
  raise unless form == JSON.parse(File.read(File.join(__dir__, "shots/2.json")))
  raise unless list == JSON.parse(File.read(File.join(__dir__, "shots/1.json")))
  raise unless list.fetch("items").map { |item| item["mark"] } == %w[Z +7 s ms]
  check_timeline(list, 123)
  list.fetch("items").each do |item|
    raise unless item["page"]["text"] == item["note"]
    facts = list["items"].reject { |row| row == item }.map do |row|
      { "name" => row["title"], "value" => row["note"] }
    end
    raise unless item["page"]["facts"] == facts
    raise unless lines.shift == { "do" => "copy", "text" => item.fetch("note") }
  end
  unknown, stale = lines.shift(2)
  raise unless unknown["do"] == "say" && stale["do"] == "say"
  retry_screen, notice = lines.first(2)
  raise unless lines.first == JSON.parse(File.read(File.join(__dir__, "shots/3.json")))
  format, timestamp = form["fields"]
  invalid.each do |values|
    correction, message = lines.shift(2)
    raise unless message["do"] == "say" && !message.fetch("text").empty?
    fields = [
      format.merge("value" => values[:format]),
      timestamp.merge("value" => values[:timestamp], "wrong" => message["text"])
    ]
    raise unless correction == form.merge("fields" => fields)
  end
  correction, message = lines.shift(2)
  raise unless message == { "do" => "say", "text" => "choose a timestamp format" }
  fields = [format.merge("wrong" => message["text"]), timestamp.merge("value" => "-1")]
  raise unless correction == form.merge("fields" => fields)
  raise unless lines.first["items"].first["note"] == before_epoch["utc"]
  check_timeline(lines.shift, 999)
  check_timeline(lines.shift, 0)

  raise unless replies == [
    form.merge("n" => 0),
    list.merge("n" => 3), { "do" => "copy", "text" => list["items"].first["note"], "n" => 4 },
    retry_screen.merge("n" => 5), notice.merge("n" => 5), stale.merge("n" => 6), form
  ]
end
puts "unix-time: ok"
