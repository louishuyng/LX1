require "json"
require_relative "qr_code"

FORM = { show: "form", id: "input", title: "QR Code", send: "create",
         fields: [{ id: "text", label: "Text or link", hint: "https://example.org" }] }.freeze

def page(name, text)
  facts = []
  if (host = QRCode.web_host(text))
    facts << { name: "Kind", value: "Web link" } << { name: "Host", value: host }
  end
  facts << { name: "Text", value: text }
  { show: "page", id: "code", title: "QR Code", image: name, fit: "pixels",
    facts: facts, actions: [{ id: "copy", title: "copy text", icon: "clipboard" }] }
end

def tell(message)
  message = message.merge(n: @request_n) if @request_n.is_a?(Integer)
  puts JSON.generate(message)
  $stdout.flush
end

qr = QRCode.new(ENV["LX1_DATA"])
text = nil
begin
  while (line = $stdin.gets)
    event = JSON.parse(line)
    @request_n = event["n"]
    begin
      case event["on"]
      when "open", "back"
        text = nil
        qr.clear
        tell(FORM) if event["on"] == "open"
      when "send"
        next unless event["screen"] == "input"

        text = nil
        qr.clear
        value = event.dig("values", "text")
        name = qr.create(value)
        text = value
        tell(page(name, text))
      when "pick"
        if text && event["screen"] == "code" && event["action"] == "copy" && ["", "item"].include?(event["id"].to_s)
          tell(do: "copy", text: text)
        else
          tell(FORM)
        end
      end
    rescue QRCode::Error => e
      tell(show: "page", id: "failed", title: "QR Code", kind: "failed", head: "No QR code", text: "#{e.message}\nPress Esc to go back.")
    end
  end
ensure
  begin
    qr.clear
  rescue QRCode::Error => e
    warn e.message
  end
end
