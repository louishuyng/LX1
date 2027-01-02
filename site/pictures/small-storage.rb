# Runs the example until it has counted its invented folders. Prints its page, or what it answers to the event in ARGV[1].
require "json"

IO.popen(["/usr/bin/ruby", ARGV[0]], "r+:UTF-8") do |app|
  app.puts('{"on":"open"}')
  line = app.each_line.find { |text| (told = JSON.parse(text))["show"] == "page" && !told["busy"] }
  unless ARGV[1].to_s.empty?
    app.puts(ARGV[1])
    line = app.gets
  end
  puts(line)
  app.close_write
end
