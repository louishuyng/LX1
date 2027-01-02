#!/usr/bin/ruby
require "json"
require "open3"
require_relative "convert"

sample = "Đà Nẵng HTTPServer24"
raise unless convert(sample) == {
  "camel" => "đàNẵngHttpServer24", "pascal" => "ĐàNẵngHttpServer24",
  "snake" => "đà_nẵng_http_server_24", "kebab" => "đà-nẵng-http-server-24"
}

{
  "myXMLParser42ID" => "my_xml_parser_42_id",
  "  ĐỖ__Thanh...HÀ--2026beta! " => "đỗ_thanh_hà_2026_beta",
  "HTTPĐo\u0302\u0300ng12Ho\u0302\u0300" => "http_đo\u0302\u0300ng_12_ho\u0302\u0300",
  "Đa\u0300Na\u0306\u0303ng" => "đa\u0300_na\u0306\u0303ng",
  "APIĐ\u1EA7u" => "api_đầu",
  "0012" => "0012"
}.each { |source, expected| raise source unless convert(source)["snake"] == expected }
raise unless convert("Đ" * 2000)["snake"] == "đ" * 2000
[nil, "", " \t", "__..💡", "\u0300", "a" * 4001].each do |text|
  begin
    convert(text)
    raise "accepted invalid input"
  rescue InvalidText
  end
end

def run(*events)
  input = events.map { |event| JSON.generate(event) + "\n" }.join
  out, err, status = Open3.capture3({ "LX1_DATA" => nil }, "/usr/bin/ruby", "main.rb",
                                   chdir: __dir__, stdin_data: input)
  raise "extension failed: #{err}" unless status.success? && err.empty?
  out.lines.map { |line| JSON.parse(line) }
end

def shot(number)
  JSON.parse(File.read(File.join(__dir__, "shots", "#{number}.json")))
end

submit = { on: "send", screen: "input", values: { text: "http server 24" } }
picks = %w[camel pascal snake kebab].map do |id|
  { on: "pick", screen: "results", id: id, action: "copy" }
end
back = { on: "back", screen: "input" }
replies = run({ on: "open" }, submit, *picks, picks.first.merge(id: "unknown"), back, picks.first)
raise unless replies.size == 8 && replies[0] == shot(1) && replies[1] == shot(2)
raise unless replies[0]["fields"].first["lines"] == true
raise unless replies.last(2).all? { |reply| reply["do"] == "say" }
shot(2)["items"].each_with_index do |item, i|
  raise unless replies[i + 2] == { "do" => "copy", "text" => item["title"] }
end

cases = {
  sample => { "camel" => "[đ]àNẵngH[ttp]Server24", "pascal" => "ĐàNẵngH[ttp]Server24" },
  "ĐÀ NẴNG" => { "camel" => "[đà]N[ẵng]" },
  "ĐA\u0300 NA\u0306\u0303NG" => { "camel" => "[đa\u0300]N[a\u0306\u0303ng]" },
  "ßeta ﬄow" => { "pascal" => "[Ss]eta[Ffl]ow" },
  "httpServer24" => { "camel" => "httpServer24", "snake" => "http[_s]erver[_]24" },
  "a_b-c d" => { "snake" => "a_b[_]c[_]d", "kebab" => "a[-]b-c[-]d" },
  "A_B" => { "snake" => "[a]_[b]", "pascal" => "AB" },
  "a--b" => { "kebab" => "a-b" },
  "0012" => { "camel" => "0012", "pascal" => "0012", "snake" => "0012", "kebab" => "0012" }
}
events = cases.keys.map { |text| submit.merge(values: { text: text }) }
cases.zip(run(*events)).each do |(text, expected), screen|
  titles = convert(text)
  screen.fetch("items").each do |item|
    id = item.fetch("id")
    title = titles.fetch(id)
    raise text unless item["title"] == title
    runs = item.fetch("titleRuns", [{ "text" => title }])
    raise text unless (1..32).cover?(runs.size)
    raise text unless runs.flat_map { |r| r.fetch("text").scan(/\X/) } == title.scan(/\X/)
    marked = runs.map { |r| r["bold"] ? "[#{r["text"]}]" : r["text"] }.join
    raise "#{text}: #{marked}" if expected.key?(id) && marked != expected[id]
  end
end

limit = "Ab" * 16
at_limit, over_limit, copy = run(submit.merge(values: { text: limit }),
                                 submit.merge(values: { text: limit + "A" }), picks[2])
raise unless at_limit["items"][2].fetch("titleRuns").size == 32
plain = over_limit["items"][2]
raise if plain.key?("titleRuns")
raise unless plain["mark"] == "a_b" && plain["icon"] == "text"
raise unless copy == { "do" => "copy", "text" => "ab_" * 16 + "a" }

corrected = submit.merge(values: { text: "đa\u0300\r\nna\u0306\u0303ng\nHTTPServer24" })
{ "" => "enter a word or number", "...\n  " => "enter a word or number",
  "Đ" * 2000 + "a" => "use at most 4,000 bytes" }.each do |value, error|
  invalid = submit.merge(values: { text: value })
  _, form, notice, stale, _, copy = run(submit, invalid, picks.last, corrected, picks.first)
  expected = shot(1)
  expected["fields"].first.merge!("value" => value, "wrong" => error)
  raise unless form == expected && notice == { "do" => "say", "text" => error }
  raise unless stale["do"] == "say"
  raise unless copy == { "do" => "copy", "text" => "đa\u0300Na\u0306\u0303ngHttpServer24" }
end

invalid = submit.merge(values: { text: "...\n  " })
numbered = run({ on: "open", n: 0, settings: {} }, submit.merge(n: 4),
               picks[2].merge(n: 5),
               invalid.merge(n: 7), picks.first.merge(n: 8), { on: "open", n: "9" })
raise unless numbered == [
  shot(1).merge("n" => 0), shot(2).merge("n" => 4),
  replies[4].merge("n" => 5),
  shot(3).merge("n" => 7), { "do" => "say", "text" => shot(3)["fields"].first["wrong"], "n" => 7 },
  replies.last.merge("n" => 8), shot(1)
]
puts "Case Converter: OK"
