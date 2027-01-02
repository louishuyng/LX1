require "json"
require "open3"
require "tmpdir"

def check(value)
  raise "check failed at #{caller.first}" unless value
end

def receive(io)
  raise "timed out at #{caller.first}" unless IO.select([io], nil, nil, 4)
  io.gets || raise("unexpected EOF")
end

def screen(output, n = nil)
  line = receive(output)
  check(line.bytesize <= 1_000_000)
  message = JSON.parse(line)
  check(!message.key?("settings"))
  check(n.nil? ? !message.key?("n") : message.delete("n").eql?(n))
  message
end

def pick(input, action, id = "", screen = "packages", **extra)
  input.puts JSON.generate(on: "pick", screen: screen, id: id, action: action, **extra)
end

def search(input, text, n)
  input.puts JSON.generate(on: "search", screen: "packages", text: text, n: n)
end

def results(output, n)
  list = screen(output, n)
  check(list["show"] == "list" && list["id"] == "packages" && list["filter"] == "program")
  list
end

def open_list(input, output, refresh = false, **extra)
  refresh ? pick(input, "refresh", **extra) : input.puts(JSON.generate(on: "open", **extra))
  check(screen(output, extra[:n])["text"].include?("Reading"))
  screen(output, extra[:n])
end

def stopped(pid)
  Process.kill(0, pid)
  false
rescue Errno::ESRCH
  true
end

def shot(number, message)
  path = File.join(__dir__, "shots", "#{number}.json")
  check(JSON.parse(File.read(path)) == message)
end

# Installation names come from list, never from a slow or stale info response.
INFO = {
  formulae: [
    { name: "lark", desc: "Search logs by field", installed: [{ version: "1.2", installed_on_request: true }],
      versions: { stable: "1.3" }, outdated: true, homepage: "https://lark.example.org/" },
    { name: "libreed", desc: "Parse log records", installed: [{ version: "2.1", installed_on_request: false }],
      versions: { stable: "2.1" }, outdated: false },
    { name: "absent", outdated: true }
  ],
  casks: [
    { token: "field-notes", name: ["Field Notes"], desc: "Organise field recordings",
      installed: "4.2", installed_on_request: true, version: "4.2", outdated: false, homepage: "file:///tmp/not-a-website" }
  ]
}.freeze

Dir.mktmpdir do |dir|
  # System Ruby calls uname at startup. PATH must never find a real brew.
  File.symlink("/usr/bin/uname", "#{dir}/uname")
  env = { "HOME" => dir, "PATH" => dir, "LX1_DATA" => dir }
  run = JSON.parse(File.read(File.join(__dir__, "lx1.json"))).fetch("run")
  File.mkfifo("#{dir}/started")
  File.mkfifo("#{dir}/release")
  File.open("#{dir}/started", "r+") do |started|
    File.open("#{dir}/release", "r+") do |release|
      release.sync = true
      Open3.popen2(env, *run, chdir: __dir__) do |input, output, process|
        start = Process.clock_gettime(Process::CLOCK_MONOTONIC)
        check(open_list(input, output, n: 0, settings: {})["text"].include?("find Homebrew"))
        brew = "#{dir}/brew"
        File.write(brew, <<~'RUBY')
          #!/usr/bin/ruby
          Dir.chdir(ENV.fetch("LX1_DATA"))
          case ARGV
          when ["list", "--formula"] then print File.read("formula")
          when ["list", "--cask"]
            exit 1 unless File.exist?("cask")
            print File.read("cask")
          when ["info", "--installed", "--json=v2"]
            File.write("started", "#{Process.pid}\n")
            File.open("release") { |f| f.gets }
            exit 1 unless File.exist?("info")
            print File.read("info")
          else abort "unexpected arguments"
          end
        RUBY
        File.chmod(0700, brew)
        File.write("#{dir}/formula", "")
        check(open_list(input, output, true)["text"].include?("Could not read"))
        File.write("#{dir}/cask", "")
        check(open_list(input, output, true)["text"].include?("No formulae"))
        # Three opens each send two screens. The sixth must wait a full second from the first.
        check(Process.clock_gettime(Process::CLOCK_MONOTONIC) - start >= 1)
        File.write("#{dir}/formula", "--flag\n")
        check(open_list(input, output, true)["text"].include?("Could not read"))

        File.write("#{dir}/formula", "libreed\nlark\n")
        File.write("#{dir}/cask", "field-notes\n")
        File.write("#{dir}/info", JSON.generate(INFO))
        quick = open_list(input, output, true, n: 11)
        check(quick["items"].map { |p| p["id"] } == ["cask field-notes", "formula lark", "formula libreed"])
        check(quick["busy"] && quick["items"].all? { |i| i["page"]["text"].include?("Checking") })
        check(quick["items"].all? { |item| item["section"] == "Unknown" })
        check(quick["items"].map { |i| i["icon"] } == %w[apps tool tool])
        check(quick["items"].none? { |i| i["page"].key?("parts") })
        receive(started)
        pick(input, "copy", "formula lark", n: 12)
        check(screen(output, 12)["do"] == "say")
        pick(input, "name", "cask field-notes")
        check(screen(output) == { "do" => "copy", "text" => "field-notes" })
        pick(input, "read", "formula lark", n: 13)
        check(screen(output, 13)["text"].include?("Checking"))
        pick(input, "name", "item", "formula lark", n: 14)
        check(screen(output, 14) == { "do" => "copy", "text" => "lark" })
        release.puts "go"
        detail = screen(output, 11)
        check(detail["id"] == "formula lark")
        pick(input, "copy", "", detail["id"])
        check(screen(output) == { "do" => "copy", "text" => "brew upgrade --formula lark" })
        pick(input, "home", "item", detail["id"], n: 15)
        check(screen(output, 15)["link"] == "https://lark.example.org/")
        pick(input, "name", "wrong", detail["id"], n: 16)
        check(screen(output, 16)["do"] == "say")
        input.puts JSON.generate(on: "back", screen: "packages")
        list = screen(output)
        check(list["items"].map { |p| p["id"] } == ["formula lark", "cask field-notes", "formula libreed"])
        check(list["items"].last["note"].include?("dependency"))
        check(list["id"] == quick["id"])
        check(list["items"].map { |p| p["id"] }.sort == quick["items"].map { |p| p["id"] }.sort)
        check(list["items"][1]["words"] == "field-notes")
        check(list["busy"] == false && list["actions"].first["id"] == "read")
        check(list["items"].map { |i| i["section"] } == %w[Updates Installed Dependencies])
        check(list["items"].map { |i| i["icon"] } == %w[up apps terminal])
        update, current = list["items"]
        check(!detail.key?("parts") && list["items"].drop(1).none? { |i| i["page"].key?("parts") })
        comparison = update["page"]["parts"]
        check(comparison.map { |p| p["kind"] } == %w[text text row])
        check(comparison.last["parts"].map { |p| p["text"] || p["icon"] } == %w[1.2 right 1.3])
        check(update["page"]["text"].include?("1.2 → 1.3") && update["page"]["text"].include?("Search logs by field"))
        check(!detail["text"].include?("→") && list["items"].drop(1).none? { |i| i["page"]["text"].include?("→") })
        check(update["page"]["facts"] == detail["facts"] && update["tone"] == "warning")
        check(update["actions"].include?("copy") && (current["actions"] & %w[copy home]).empty?)
        pick(input, "copy", update["id"])
        check(screen(output)["text"] == "brew upgrade --formula lark")
        %w[home copy].each do |action|
          pick(input, action, current["id"])
          check(screen(output)["do"] == "say")
        end
        pick(input, "copy", "", detail["id"])
        check(screen(output)["do"] == "say")
        pick(input, "read", "cask field-notes")
        page = screen(output)
        check(page["actions"].none? { |a| %w[copy home].include?(a["id"]) })
        pick(input, "copy", "", page["id"])
        check(screen(output)["do"] == "say")

        dependency = INFO[:formulae][1].merge(outdated: true, versions: {})
        File.write("#{dir}/info", JSON.generate(formulae: [dependency], casks: INFO[:casks]))
        File.write("#{dir}/formula", "libreed\nunknown\n")
        pick(input, "refresh", "", page["id"])
        check(screen(output)["show"] == "page")
        check(screen(output)["items"].last["section"] == "Unknown")
        receive(started)
        release.puts "go"
        packages = screen(output)["items"]
        check(packages.map { |i| i["section"] } == %w[Updates Installed Unknown])
        check(packages.first["id"] == "formula libreed" && packages.first["note"].include?("dependency"))
        check(packages.first["icon"] == "up" && !packages.first["page"]["text"].include?("→"))
        check(packages.none? { |p| p["page"].key?("parts") })
        check(packages.last["note"].include?("unknown"))

        File.write("#{dir}/formula", "")
        File.delete("#{dir}/info")
        pick(input, "refresh", n: 17)
        check(screen(output, 17)["show"] == "page")
        check(screen(output, 17)["items"].size == 1)
        receive(started)
        pick(input, "name", "cask field-notes", n: "18")
        check(screen(output)["text"] == "field-notes")
        release.puts "go"
        failed = screen(output, 17)
        check(failed["title"].include?("unavailable") && failed["busy"] == false)
        check(failed["items"].first["page"]["text"].include?("Refresh"))
        pick(input, "name", "formula lark")
        check(screen(output)["do"] == "say")
        File.write("#{dir}/info", "{")
        open_list(input, output, true)
        receive(started)
        release.puts "go"
        check(screen(output)["items"].first["title"] == "field-notes")

        cask = INFO[:casks].first.reject { |k, _| k == :installed_on_request }.merge(version: "5.0", outdated: true)
        File.write("#{dir}/info", JSON.generate(formulae: [], casks: [cask]))
        open_list(input, output, true, n: 19)
        receive(started)
        pick(input, "read", "cask field-notes", n: 20)
        check(screen(output, 20)["id"] == "cask field-notes")
        input.puts JSON.generate(on: "back", screen: "packages")
        pick(input, "name", "cask field-notes", n: 21)
        check(screen(output, 21)["text"] == "field-notes")
        release.puts "go"
        updated_cask = screen(output, 19)["items"].first
        check(updated_cask["tag"] == "update" && updated_cask["icon"] == "up")
        check(updated_cask["page"]["text"].include?("4.2 → 5.0"))
        check(updated_cask["page"]["parts"].last["parts"].last["text"] == "5.0")
        check(!updated_cask["actions"].include?("home"))
        pick(input, "read", "cask field-notes")
        unknown = screen(output)
        check(unknown["title"] == "Field Notes")
        check(unknown["facts"].last["value"].include?("install reason unknown"))
        pick(input, "copy", "", "cask field-notes")
        check(screen(output)["text"] == "brew upgrade --cask field-notes")
        input.puts JSON.generate(on: "back", screen: "packages")

        # Long metadata must not cost a row its detail action or merge same-name packages.
        formulae = 1000.times.map { |i| INFO[:formulae].first.merge(name: "log-#{i}", desc: "記" * 120) }
        File.write("#{dir}/formula", formulae.map { |p| p[:name] }.join("\n"))
        File.write("#{dir}/cask", "log-0\n")
        File.write("#{dir}/info", JSON.generate(formulae: formulae, casks: [cask.merge(token: "log-0")]))
        legacy = open_list(input, output, true)
        check(!legacy.key?("filter"))
        names = legacy["items"].map { |p| p["id"] }
        check(names.size == 1000 && names.include?("formula log-0") && names.include?("cask log-0"))
        check(!names.include?("formula log-999"))
        receive(started)
        release.puts "go"
        rows = screen(output)["items"]
        check(rows.map { |p| p["id"] }.sort == names.sort)
        check(rows.size == 1000 && rows.all? { |i| i["actions"].include?("read") })
        pick(input, "read", "formula log-0")
        check(screen(output)["facts"].first["value"] == "1.2")
        input.puts JSON.generate(on: "back", screen: "packages")

        File.write("#{dir}/cask", "")
        local = open_list(input, output, true, n: 22)
        check(local["items"].size == 1000 && !local.key?("filter"))
        receive(started)
        release.puts "go"
        check(!screen(output, 22).key?("filter"))

        File.write("#{dir}/cask", "log-0\n")
        large = open_list(input, output, true, n: 23)
        check(large["filter"] == "program" && large["items"].map { |p| p["id"] } == names)
        receive(started)
        # Both queries arrive before either response; only the latest gets the metadata update.
        search(input, "log-99", 24)
        search(input, "LOG-999", 25)
        check(results(output, 24)["items"].size == 11)
        found = results(output, 25)
        check(found["busy"] && found["items"].map { |p| p["id"] } == ["formula log-999"])
        pick(input, "name", "formula log-999", text: "log-99", n: 26)
        check(screen(output, 26)["do"] == "say")
        pick(input, "name", "formula log-99", text: "LOG-999", n: 27)
        check(screen(output, 27)["do"] == "say")
        pick(input, "name", "formula log-999", text: "LOG-999", n: 28)
        check(screen(output, 28) == { "do" => "copy", "text" => "log-999" })
        release.puts "go"
        updated = results(output, 25)
        check(!updated["busy"] && updated["items"].map { |p| p["id"] } == ["formula log-999"])
        check(updated["items"].first["section"] == "Updates")
        search(input, "log-0", 29)
        check(results(output, 29)["items"].map { |p| p["id"] } == ["cask log-0", "formula log-0"])
        search(input, "missing", 30)
        check(results(output, 30)["items"].empty?)

        # Search narrows the list enough to keep previews, but not all comparison rows.
        search(input, "log-9", 31)
        previews = results(output, 31)["items"].map { |item| item.fetch("page") }
        check(previews.size == 111 && previews.all? { |p| p["text"].include?("1.2 → 1.3") })
        comparisons = previews.map { |p| p["parts"] }.compact
        check(comparisons.size == 33 && JSON.generate(comparisons).bytesize < 256 * 1024)
        check(comparisons.sum { |parts| parts.size + parts.last["parts"].size } <= 200)
        search(input, "", 32)
        check(results(output, 32)["items"] == rows)

        # The final update was below the cut before regrouping. It should not
        # evict a visible row until the user makes a fresh search.
        late = formulae.last
        File.write("#{dir}/info", JSON.generate(formulae: [late], casks: []))
        before = open_list(input, output, true, n: 32, text: "")
        receive(started)
        release.puts "go"
        after = results(output, 32)
        check(before["items"].map { |p| p["id"] }.sort == after["items"].map { |p| p["id"] }.sort)
        search(input, "log-999", 33)
        check(results(output, 33)["items"].first["section"] == "Updates")

        File.delete("#{dir}/info")
        input.puts(JSON.generate(on: "open", n: 32))
        check(screen(output, 32)["show"] == "page")
        check(results(output, 32)["busy"])
        receive(started)
        search(input, "log-999", 33)
        check(results(output, 33)["busy"])
        release.puts "go"
        failed = results(output, 33)
        check(!failed["busy"] && failed["title"].include?("unavailable"))
        check(failed["items"].map { |p| p["id"] } == ["formula log-999"])
        pick(input, "name", "formula log-999", text: "log-999", n: 34)
        check(screen(output, 34)["text"] == "log-999")

        open_list(input, output, true, n: 35, text: "log-999")
        first = receive(started).to_i
        open_list(input, output, true, n: 36, text: "log-999")
        second = receive(started).to_i
        check(stopped(first))
        input.close
        check(process.join(4) && process.value.success?)
        check(stopped(second))
        shot(1, list)
        shot(2, detail)
        shot(3, quick)
      end
    end
  end
end

puts "Homebrew checks passed"
