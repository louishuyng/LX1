require_relative "history"

SAMPLE = { id: "sample", title: "pick a colour", icon: "appearance", always: true }.freeze
ENTER = { id: "enter", title: "enter HEX", icon: "edit", always: true }.freeze
FORMATS = [
  { id: "hex", title: "copy HEX", icon: "clipboard" },
  SAMPLE,
  { id: "rgb", title: "copy RGB", key: "cmd+shift+r", icon: "clipboard" },
  { id: "hsl", title: "copy HSL", key: "cmd+shift+h", icon: "clipboard" },
  { id: "oklch", title: "copy OKLCH", key: "cmd+shift+o", icon: "clipboard" },
  ENTER
].freeze
ACTIONS = (FORMATS + [
  { id: "read", title: "show formats", icon: "info" },
  { id: "clear", title: "clear history…", icon: "trash", style: "danger" }
]).freeze
INPUT = { show: "form", id: "enter", title: "Color Picker", send: "convert",
          fields: [{ id: "hex", label: "HEX", hint: "#336699" }] }.freeze

def tell(message)
  message = message.merge(n: @request_n) if @request_n.is_a?(Integer)
  puts JSON.generate(message)
  $stdout.flush
end

def detail(color)
  pairs = color.contrast.map do |name, ratio|
    pass = ratio >= 4.5
    { name: "On #{name}", value: "%.2f:1, %s" % [ratio, pass ? "AA" : "below AA"],
      color: color.hex, behind: name == "white" ? "#ffffff" : "#000000", tone: pass ? "good" : "bad" }
  end
  { color: color.hex, text: color.formats.values.join("\n\n"), facts: pairs }
end

def recent(history)
  items = history.colors.map do |hex|
    color = Color.new(hex)
    formats = color.formats
    background = color.contrast.max_by { |_, ratio| ratio }.first
    { id: hex, title: hex, section: "Recent", tag: "#{background.capitalize} AA",
      color: hex, note: color.channels,
      words: formats.values.join(" "), page: detail(color) }
  end
  tell(show: "list", id: "colours", title: "Color Picker", items: items,
       empty: { head: items.empty? ? "No colours yet" : "No matching colours",
                text: "Pick a colour on screen or enter HEX." },
       actions: items.empty? ? [SAMPLE, ENTER] : ACTIONS)
end

def remember(history, hex)
  saved = history.add(hex)
  recent(history)
  tell(do: "say", text: "History is available only in this session.") unless saved
rescue ArgumentError
  tell(do: "say", tone: "bad", text: "Enter six HEX digits, like #336699.")
end

def pick(history, event)
  list = event["screen"] == "colours"
  key = list ? event["id"] : event["screen"]
  return recent(history) unless list || history.colors.include?(key)
  return tell(do: "sample") if event["action"] == "sample"
  return tell(INPUT) if event["action"] == "enter"
  return recent(history) unless history.colors.include?(key)

  color = Color.new(key)
  case event["action"]
  when "read"
    tell(detail(color).merge(show: "page", id: key, title: key, actions: FORMATS))
  when "clear"
    tell(show: "form", id: "clear", title: "Clear recent colours?", send: "confirm",
         fields: [{ id: "choice", label: "History", options: ["keep", "clear"], value: "keep" }])
  else
    value = color.formats[event["action"]]
    value ? tell(do: "copy", text: value) : recent(history)
  end
end

history = History.new(ENV["LX1_DATA"])
confirming = false
while (line = $stdin.gets)
  event = JSON.parse(line)
  @request_n = event["n"]
  confirmed = confirming && event["screen"] == "clear" && event.dig("values", "choice") == "clear"
  confirming = false
  case event["on"]
  when "open" then recent(history)
  when "sampled"
    remember(history, event["hex"]) unless event["hex"] == ""
  when "pick"
    confirming = event["action"] == "clear" && event["screen"] == "colours" && history.colors.include?(event["id"])
    pick(history, event)
  when "send"
    case event["screen"]
    when "enter"
      hex = event.dig("values", "hex").to_s.strip
      remember(history, hex.start_with?("#") ? hex : "##{hex}")
    when "clear"
      if confirmed && !history.clear
        tell(do: "say", tone: "bad", text: "Could not clear saved colours. Check the data folder.")
      else
        recent(history)
      end
    end
  end
end
