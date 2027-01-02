require "minitest/autorun"
require "stringio"
require_relative "ports"

class PortsTest < Minitest::Test
  SAMPLE = "p501\ncnode\nn*:3000\n"
  PICK = { on: "pick", action: "stop", id: "501:3000" }
  SEND = { on: "send", screen: "stop 501", values: { how: ASK } }

  def exercise(events, current: SAMPLE, started: "Monday", scans: [SAMPLE, current], dates: ["Monday", started])
    input = $stdin
    $stdin = StringIO.new(events.map(&:to_json).join("\n"))
    status = Struct.new(:success?).new(true)
    capture = lambda do |_, command, *args|
      value = command == "/usr/sbin/lsof" ? scans.shift : dates.shift
      [value.to_s, "", status]
    end
    signals = []
    Process.stub(:kill, ->(sig, pid) { signals << [sig, pid] }) do
      Open3.stub(:capture3, capture) do
        output, = capture_io { run_ports }
        @lines = output.lines.map { |l| JSON.parse(l) }
      end
    end
    signals
  ensure
    $stdin = input
  end

  def test_detail_actions_and_refresh
    exercise([{ on: "pick", screen: "ports", id: "501:3000", action: "read" },
              { on: "pick", screen: "501:3000", id: "", action: "copy" },
              { on: "pick", screen: "ports", action: "refresh" }])
    assert_equal "501:3000", @lines.first["id"]
    assert_equal "localhost:3000", @lines[1]["text"]
    assert_equal "empty", @lines.last["kind"]
    assert_equal "[::1]:3000", endpoint(host: "[::1]", port: "3000")
    assert_equal "127.0.0.2:3001", endpoint(host: "127.0.0.2", port: "3001")
  end

  def test_listener_scope
    loopbacks = %w[127.0.0.2 127.255.255.255 [::1] [::ffff:127.0.0.1]]
    wildcards = %w[* 0.0.0.0 [::]]
    specific = %w[192.0.2.1 [2001:db8::1] 127.example 127.0.0.1/8 *invalid]
    hosts = loopbacks + wildcards + specific
    scan = hosts.each_with_index.map { |host, i| "p501\ncnode\nn#{host}:#{3000 + i}\n" }.join
    assert_empty exercise([{ on: "open" }], scans: [scan])
    items = @lines.first.fetch("items")
    assert_equal hosts, items.map { |i| i["page"]["facts"][1]["value"].rpartition(":").first }
    items.zip(hosts).each do |item, host|
      assert_equal(loopbacks.include?(host) ? "laptop" : "link", item["icon"], host)
      assert_equal wildcards.include?(host), item["page"]["text"].include?("Listening on all addresses"), host
      assert_equal wildcards.include?(host), item["page"].key?("parts"), host
    end
  end

  def test_binding_budget_keeps_every_listener_and_fallback
    scan = 1000.times.map { |i| "p501\ncnode\nn*:#{3000 + i}\n" }.join
    assert_empty exercise([{ on: "open" }], scans: [scan])
    items = @lines.first.fetch("items")
    assert_equal 1000, items.size
    pages = items.map { |i| i["page"] }
    assert pages.all? { |p| p["text"].include?("→ node") && p["facts"].size == 2 }
    parts = pages.flat_map { |p| p.fetch("parts", []) }
    assert_equal 200, parts.size
    assert_operator JSON.generate(parts).bytesize, :<, 256 * 1024
    assert_operator JSON.generate(@lines.first).bytesize, :<, 1_048_576
    canvases = parts.select { |p| p["kind"] == "canvas" }
    assert_equal 8, canvases.size
    shapes = canvases.flat_map { |p| p.fetch("shapes") }
    assert_equal 24, shapes.size
    ids = (canvases + shapes).map { |p| p.fetch("id") }
    assert_equal ids.uniq, ids
    assert_equal "*:3008 → node", pages[8]["parts"].first["text"]
    refute pages[100].key?("parts")
  end

  def test_markdown_in_listener_name_stays_inside_inline_code
    scan = SAMPLE.sub("node", "a`**[b](c)**")
    assert_empty exercise([{ on: "open" }], scans: [scan])
    item = @lines.first["items"].first
    assert_equal "3000 a`**[b](c)**", item["title"]
    assert_equal "# `*:3000 → a'**[b](c)**`\n\nListening on all addresses", item["page"]["text"]
  end

  def test_store_examples
    sample = SAMPLE + "p502\ncruby\nn127.0.0.1:4000\np503\ncpostgres\nn127.0.0.1:5432\n" \
                      "p504\ncredis-server\nn127.0.0.1:6379\np505\ncjava\nn*:8080\n"
    assert_empty exercise([{ on: "open" }, PICK.merge(action: "read"), PICK.merge(screen: "501:3000", id: "item")],
                          scans: [sample, SAMPLE, SAMPLE], dates: ["Mon Jan  5 09:12:44 2026", "Monday"])
    shots = (1..3).map { |i| JSON.parse(File.read(File.join(__dir__, "shots/#{i}.json"))) }
    assert_equal shots, @lines
  end

  def test_page_stop_and_replies
    ["", "item"].each do |id|
      pick = PICK.merge(screen: "501:3000", id: id, n: 0)
      assert_equal [["TERM", 501]], exercise([pick, SEND.merge(n: 1), SEND])
      assert_equal [0, 1, 1, nil], @lines.map { |line| line["n"] }
      refute @lines.last.key?("n")
      assert_empty exercise([pick, SEND.merge(n: 2)], started: "")
      assert_equal "failed", @lines.last["kind"]
      assert_equal 2, @lines.last["n"]
    end
  end

  def test_confirm_once
    assert_equal [["TERM", 501]], exercise([PICK, SEND, SEND])
    assert_equal "stop 501", @lines.first["id"]
    assert_equal [["KILL", 501]], exercise([PICK, SEND.merge(values: { how: FORCE })])
  end

  def test_reject_stale_identity
    ["", SAMPLE.sub("501", "502"), SAMPLE.sub("3000", "4000"), SAMPLE.sub("node", "ruby")].each do |current|
      assert_empty exercise([PICK, SEND], current: current)
    end
    assert_empty exercise([PICK, SEND], started: "Tuesday")
    assert_empty exercise([PICK, SEND], started: "")
  end

  def test_reject_unconfirmed_signal
    assert_empty exercise([SEND])
    assert_empty exercise([PICK, { on: "back" }, SEND])
    assert_empty exercise([PICK, SEND.merge(screen: "stop 1")])
    assert_empty exercise([PICK, SEND.merge(values: { how: "invalid" })])
  end
end
