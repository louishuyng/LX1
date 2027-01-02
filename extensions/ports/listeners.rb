require "open3"
require "ipaddr"

def output(*command)
  text, error, status = Open3.capture3({ "LC_ALL" => "C" }, *command)
  return text.scrub if status.success?
  return "" if command.first == "/usr/sbin/lsof" && status.exitstatus == 1 && text.empty? && error.empty?

  raise IOError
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
      next unless pid.match?(/\A[1-9]\d*\z/) && port.match?(/\A\d+\z/) && port.to_i.between?(1, 65535)

      found["#{pid}:#{port}"] = { pid: pid, name: name, port: port, host: host }
    end
  end
  found.sort_by.with_index { |(_, p), i| [p[:port].to_i, i] }.to_h
end

def endpoint(listener)
  host = listener[:host]
  return "localhost:#{listener[:port]}" if host == "*"

  ip = IPAddr.new(host)
  address = ip.ipv6? ? "[#{ip}]" : ip.to_s
  "#{address}:#{listener[:port]}"
rescue IPAddr::InvalidAddressError
  raise IOError
end

def identity(listener)
  started = output("/bin/ps", "-o", "lstart=", "-p", listener[:pid]).strip
  raise IOError if started.empty?

  listener.merge(started: started)
end

def confirmed_pid(pending, screen, how)
  return unless pending && screen == "stop #{pending[:pid]}" && [ASK, FORCE].include?(how)

  current = listeners["#{pending[:pid]}:#{pending[:port]}"]
  Integer(pending[:pid]) if current && identity(current) == pending
end
