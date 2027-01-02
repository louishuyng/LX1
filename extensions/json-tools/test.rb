#!/usr/bin/ruby
require "json"
require "open3"
require_relative "formatter"

raw = %q|{"x":-0,"x":123456789012345678901234567890.100E-02,"\u0078":"Đà  Nẵng \/ \n \" \uD83d\uDE80"}|
pretty = "{\n  " + raw[1...-1].gsub(",", ",\n  ").gsub(":", ": ") + "\n}"
raise "changed tokens" unless Formatter.new(pretty).format == { "pretty" => pretty, "minified" => raw }
%w[true false null 0 -0.1e+20 [] {}].each do |value|
  raise value unless Formatter.new(" \t#{value}\r\n").format["pretty"] == value
end

deep = "[" * 64 + "]" * 64
full = '"' + "a" * 3998 + '"'
[deep, full].each { |text| raise unless Formatter.new(text).format["minified"] == text }

bad = ["", " ", nil, "null true", "/*x*/1", "//x\n0", "NaN", "Infinity", "01", "-01",
       "+1", "1.", ".2", "1e", "1E+", "[1,]", "[1 2]", "[}", "{x:1}", '{"x":}', '{"x":2,}',
       '"open', '"\x21"', '"\u12"', '"\uD800"', '"\udc00"', '"\ud800\u0041"', "\"a\tb\"",
       "\u00a01", "[#{deep}]", full + " "]
bad.each do |text|
  begin
    Formatter.new(text).format
    raise "accepted #{text.inspect}"
  rescue Formatter::Invalid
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

def check_mark(page, lines)
  mark, = page.fetch("codeMarks")
  raise unless page["codeMarks"].size == 1 && mark["block"] == 1 && mark["tone"] == "warning"
  raise unless mark["lines"] == lines
  raise unless page["text"].start_with?("#{mark.fetch("label")} #{mark.fetch("detail")}\n\n```json\n")
end

sample = '{"city":"Đà Nẵng","rates":[12.50,1e+2],"tag":"bay","tag":"river"}'
submit = { on: "send", screen: "input", values: { text: sample } }
copy = { on: "pick", screen: "result", id: "", action: "pretty" }
back = { on: "back", screen: "input" }
minify = copy.merge(action: "minified")
form, page, formatted, compact, stale = run({ on: "open" }, submit, copy, minify, back, copy)
raise unless form == shot(1) && form["fields"].first["lines"] == true
raise unless page == shot(2) && stale["do"] == "say"
check_mark(page, [7, 8])
warning, block = page["text"].split("\n\n", 2)
raise unless warning == "Repeated key “tag” on lines 7 and 8. Both values kept."
raise unless formatted == { "do" => "copy", "text" => block.lines[1...-1].join.chomp }
raise unless compact == { "do" => "copy", "text" => sample }

nested = %q|{"port":0,"child":{"port":[{},{"port":5}],"\u0070ort":-0.20e+3}}|
healthy = %q|[{"port":1,"Port":2,"child":{"port":3}},{"port":1,"text":"port"}]|
repeat, original, clean = run(submit.merge(values: { text: nested }), minify,
                              submit.merge(values: { text: healthy }))
check_mark(repeat, [4, 10])
raise unless repeat["text"].start_with?("Repeated key “port” on lines 4 and 10. Both values kept.\n\n")
raise unless original == { "do" => "copy", "text" => nested }
raise if clean.key?("codeMarks")
raise unless clean["text"] == "```json\n#{Formatter.new(healthy).format["pretty"]}\n```"

["\n```[x](link)**", "a" * 1800].each do |key|
  token = JSON.generate(key)
  unsafe = run(submit.merge(values: { text: "{#{token}:1,#{token}:2}" })).first
  check_mark(unsafe, [2, 3])
  raise unless unsafe["text"].split("\n\n", 2).first == "Repeated key on lines 2 and 3. Both values kept."
end

edge, outside = run(*[36, 37].map do |count|
  submit.merge(values: { text: %Q|{"port":[#{([0] * count).join(",")}],"port":1e+2}| })
end)
check_mark(edge, [2, 40])
raise unless edge["text"].include?("\n  \"port\": 1e+2\n```")
raise if outside.key?("codeMarks")

late = %Q|{"port":[#{([0] * 40).join(",")}],"port":2}|
truncated, complete = run(submit.merge(values: { text: late }), copy)
raise if truncated.key?("codeMarks")
raise unless truncated["text"].start_with?("Repeated key “port” on lines 2 and 44. Both values kept.")
raise unless truncated["text"].end_with?("First 40 lines. Copy includes all 45 lines.")
raise unless complete["text"] == Formatter.new(late).format["pretty"]

broken = "{\n  \"city\": \"Đà Nẵng\",\n  \"rates\": [12.50, ]\n}"
invalid = submit.merge(values: { text: broken })
corrected = submit.merge(values: { text: pretty.gsub("\n", "\r\n") })
_, retry_form, notice, stale, fixed, result = run(submit, invalid, copy, corrected, minify)
raise unless retry_form == shot(3) && retry_form["id"] == form["id"]
field = retry_form["fields"].first
raise unless field["value"] == broken && field["wrong"].include?("byte 47")
raise unless notice == { "do" => "say", "text" => field["wrong"] } && stale["do"] == "say"
check_mark(fixed, [2, 3])
raise unless fixed["text"].start_with?("Repeated key “x” on lines 2 and 3. 2 repeats in total. All values kept.")
raise unless result == { "do" => "copy", "text" => raw }

["", "[#{deep}]", full + " "].each do |value|
  retry_form, notice = run(submit.merge(values: { text: value }))
  field = retry_form["fields"].first
  raise unless field["value"] == value && !field["wrong"].empty?
  raise unless notice == { "do" => "say", "text" => field["wrong"] }
end

page, result = run(submit.merge(values: { text: deep }), copy)
raise unless page["text"].include?("First 40 lines") && result["text"] == Formatter.new(deep).format["pretty"]

numbered = run({ on: "open", n: 0, settings: {} }, submit.merge(n: 4),
               copy.merge(id: "item", n: 5), minify.merge(id: "item", n: 6),
               invalid.merge(n: 7), copy.merge(n: 8), { on: "open", n: "9" })
raise unless numbered == [
  shot(1).merge("n" => 0), shot(2).merge("n" => 4),
  formatted.merge("n" => 5), compact.merge("n" => 6),
  shot(3).merge("n" => 7), { "do" => "say", "text" => shot(3)["fields"].first["wrong"], "n" => 7 },
  stale.merge("n" => 8), shot(1)
]
puts "JSON Tools: OK"
