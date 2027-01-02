# Lists TCP listeners and confirms their identity again before stopping one.
require "json"
require_relative "listeners"

REFRESH = { id: "refresh", title: "refresh", key: "cmd+shift+r", icon: "refresh" }.freeze
ACTIONS = [
  { id: "read", title: "inspect", icon: "info" },
  { id: "open", title: "open HTTP in browser", icon: "web" },
  { id: "copy", title: "copy address", key: "cmd+shift+c", icon: "clipboard" },
  { id: "stop", title: "stop…", key: "cmd+backspace", icon: "stop" },
  REFRESH
].freeze
ASK = "ask it to quit"
FORCE = "end it now"
ALL_ADDRESSES = "Listening on all addresses"

def tell(message)
  message[:n] = @request_n if @request_n.is_a?(Integer)
  line = JSON.generate(message)
  if message[:items] && line.bytesize >= 1_048_576
    message[:items].each { |item| item[:page].delete(:parts) }
    line = JSON.generate(message)
  end
  puts line
  $stdout.flush
end

def listener_scope(host)
  return :wildcard if host == "*"
  return :unknown if host.include?("/")

  ip = IPAddr.new(host)
  return :wildcard if ip.to_i.zero?
  ip = ip.native if ip.ipv4_mapped?
  ip.loopback? ? :loopback : :specific
rescue IPAddr::InvalidAddressError
  :unknown
end

def detail(listener, scope = listener_scope(listener[:host]))
  address = "#{listener[:host]}:#{listener[:port]}"
  facts = [
    { name: "Process", value: listener[:pid] },
    { name: "Address", value: address }
  ]
  facts << { name: "Started", value: listener[:started] } if listener[:started]
  heading = "#{address} → #{listener[:name]}".tr("`", "'").gsub(/[[:cntrl:]]/, " ").strip
  description = scope == :wildcard ? ALL_ADDRESSES : "TCP listener"
  { text: "# `#{heading}`\n\n#{description}", facts: facts }
end

def binding_parts(listener, index)
  address = "#{listener[:host]}:#{listener[:port]}"
  name = listener[:name]
  label = "#{address} → #{name}"
  return if name.strip.empty? || label.match?(/[[:cntrl:]]/) || label.bytesize > 30

  # Two parts per binding. Only short labels fit the canvas at 16 pt.
  caption = { kind: "text", text: ALL_ADDRESSES }
  if index >= 8 || address.bytesize > 9 || name.bytesize > 9
    return [{ kind: "text", text: label, bold: true, h: 44 }, caption]
  end

  shapes = [
    { id: "address-#{index}", kind: "text", x: 0, y: 10, w: 94, h: 50, text: address, fill: "accent", size: 16 },
    { id: "link-#{index}", kind: "line", points: [0.365385, 0.5, 0.596154, 0.5], fill: "accent", width: 2, w: 260, h: 70 },
    { id: "process-#{index}", kind: "text", x: 160, y: 10, w: 96, h: 50, text: name, size: 16 }
  ]
  [{ kind: "canvas", id: "binding-#{index}", h: 70, box: [260, 70], shapes: shapes }, caption]
end

def show_list
  bindings = 0
  items = listeners.first(1000).map do |key, p|
    scope = listener_scope(p[:host])
    page = detail(p, scope)
    if scope == :wildcard && bindings < 100 && (parts = binding_parts(p, bindings))
      page[:parts] = parts
      bindings += 1
    end
    { id: key, title: "#{p[:port]} #{p[:name]}", note: p[:host] == "*" ? "any address" : p[:host],
      words: p[:pid], section: "TCP listeners", icon: scope == :loopback ? "laptop" : "link", page: page }
  end
  if items.empty?
    tell(show: "page", id: "ports", title: "Ports", kind: "empty", head: "No listening ports",
         text: "No TCP ports are listening. Start a server and refresh.", actions: [REFRESH])
  else
    tell(show: "list", id: "ports", title: "Ports", items: items, actions: ACTIONS)
  end
end

def show_page(listener)
  tell(detail(identity(listener)).merge(show: "page", id: "#{listener[:pid]}:#{listener[:port]}",
                                        title: "Port #{listener[:port]}", actions: ACTIONS.drop(1)))
end

def show_stop(listener)
  fields = [{ id: "how", label: "How", options: [ASK, FORCE], value: ASK }]
  tell(show: "form", id: "stop #{listener[:pid]}", title: "Stop #{listener[:name]} on port #{listener[:port]} (PID #{listener[:pid]})", send: "stop it", fields: fields)
end

def pick(key, action)
  if action == "refresh"
    show_list
    return nil
  end
  listener = listeners[key]
  unless listener
    show_list
    tell(do: "say", text: "That listener closed. Choose a port from the updated list.")
    return nil
  end

  case action
  when "read" then show_page(listener)
  when "open" then tell(do: "open", link: "http://#{endpoint(listener)}")
  when "copy" then tell(do: "copy", text: endpoint(listener))
  when "stop"
    pending = identity(listener)
    show_stop(pending)
    return pending
  end
  nil
end

def stop(pending, screen, how)
  pid = confirmed_pid(pending, screen, how)
  unless pid
    tell(do: "say", text: "The listener changed. Go back and select it again.")
    return
  end
  Process.kill(how == FORCE ? "KILL" : "TERM", pid)
  tell(do: "say", text: "asked the process to stop")
  show_list
end

def run_ports
  pending = nil
  while (line = $stdin.gets)
    event = JSON.parse(line)
    @request_n = event["n"]
    previous = pending
    pending = nil
    begin
      case event["on"]
      when "open" then show_list
      when "pick"
        key = event["id"].to_s
        key = event["screen"] if key.empty? || key == "item"
        pending = pick(key, event["action"])
      when "send" then stop(previous, event["screen"], event.dig("values", "how"))
      end
    rescue IOError, SystemCallError
      tell(show: "page", id: "ports", title: "Ports", kind: "failed", head: "Process unavailable",
           text: "Could not check or stop the process. Refresh before trying again.", actions: [REFRESH])
    end
  end
end

run_ports if $PROGRAM_NAME == __FILE__
