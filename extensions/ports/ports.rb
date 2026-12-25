# Lists the programs that listen on a port, says more about one, and stops it.
require "json"
require "open3"

ACTIONS = [
  { id: "read", title: "read" },
  { id: "open", title: "open in browser" },
  { id: "copy", title: "copy address" },
  { id: "stop", title: "stop…" }
].freeze
ASK = "ask it to quit"
FORCE = "end it now"

def tell(message)
  puts JSON.generate(message)
  $stdout.flush
end

def output(*command)
  Open3.capture3(*command).first.scrub
end

# One entry a port and process, from lsof's one-field-a-line output.
def listeners
  found = {}
  pid = name = ""
  output("/usr/sbin/lsof", "-nP", "-iTCP", "-sTCP:LISTEN", "-Fpcn").each_line(chomp: true) do |line|
    value = line[1..-1]
    case line[0]
    when "p" then pid = value
    when "c" then name = value
    when "n"
      host, _, port = value.rpartition(":")
      found["#{pid}:#{port}"] = { pid: pid, name: name, port: port, host: host }
    end
  end
  found.sort_by.with_index { |(_, p), i| [p[:port].to_i, i] }.to_h
end

def show_list
  items = listeners.map do |key, p|
    { id: key, title: "#{p[:port]} #{p[:name]}", note: p[:host] == "*" ? "any address" : p[:host] }
  end
  tell(show: "list", id: "ports", title: "ports", items: items, actions: ACTIONS)
end

def show_page(listener)
  command = output("/bin/ps", "-o", "command=", "-p", listener[:pid]).strip
  started = output("/bin/ps", "-o", "lstart=", "-p", listener[:pid]).strip
  facts = [
    { name: "process", value: listener[:pid] },
    { name: "address", value: "#{listener[:host]}:#{listener[:port]}" },
    { name: "started", value: started }
  ]
  tell(show: "page", title: "port #{listener[:port]}", text: "# #{listener[:name]}\n\n```\n#{command}\n```", facts: facts)
end

def show_stop(listener)
  fields = [{ id: "how", label: "how", options: [ASK, FORCE], value: ASK }]
  tell(show: "form", id: "stop #{listener[:pid]}", title: "stop #{listener[:name]}", send: "stop it", fields: fields)
end

def pick(key, action)
  listener = listeners[key]
  return show_list if listener.nil?

  case action
  when "read" then show_page(listener)
  when "open" then tell(do: "open", link: "http://localhost:#{listener[:port]}")
  when "copy" then tell(do: "copy", text: "localhost:#{listener[:port]}")
  when "stop" then show_stop(listener)
  end
end

def stop(pid, how)
  Process.kill(how == FORCE ? "KILL" : "TERM", pid)
  show_list
  tell(do: "say", text: "told it to stop")
rescue SystemCallError => e
  tell(do: "say", text: "could not stop it: #{e.message}")
end

while (line = $stdin.gets)
  event = JSON.parse(line)
  case event["on"]
  when "open" then show_list
  when "pick" then pick(event["id"], event["action"])
  when "send" then stop(Integer(event["screen"].split[1]), event["values"]["how"])
  end
end
