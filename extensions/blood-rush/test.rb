require "json"
require "minitest/autorun"
require "open3"
require "tmpdir"

class BloodRushTest < Minitest::Test
  MODES = { on: "pick", action: "modes" }
  RESULT = { on: "typed", right: 100, keys: 110, ms: 15_000 }

  def play(data, events, missing: false)
    Dir.mktmpdir do |dir|
      File.write(File.join(dir, "results.json"), data)
      path = missing ? File.join(dir, "missing") : dir
      output, err, status = Open3.capture3({ "LX1_DATA" => path }, "/usr/bin/ruby", File.join(__dir__, "blood_rush.rb"),
                                          stdin_data: events.map(&:to_json).join("\n"))
      assert status.success?, err
      yield JSON.parse(File.read(File.join(dir, "results.json"))) if block_given?
      output.lines.map { |line| JSON.parse(line) }
    end
  end

  def test_damaged_entry_does_not_erase_valid_best
    data = { length: 30, best: { "15" => { speed: 71, exact: 92 }, "30" => false, "60" => { speed: "83", exact: 102 } } }
    modes, result, updated = play(data.to_json, [MODES, RESULT, MODES])
    assert_equal ["best 71 words a minute", "", ""], modes["items"].map { |i| i["note"] }
    assert_equal "80 words a minute, 91%", result["facts"].last["value"]
    assert_equal "best 80 words a minute", updated["items"][1]["note"]
  end

  def test_invalid_storage
    ["{", "null", '{"length":30.0,"best":[]}', '{"length":15,"best":{"15":{"speed":80,"exact":null}}}'].each do |bad|
      assert_equal "result", play(bad, [RESULT]).first["id"]
    end
  end

  def test_result_matches_the_store_example
    data = { length: 30, best: { "30" => { speed: 78, exact: 89 } } }
    result = play(data.to_json, [{ on: "typed", right: 212, keys: 230, ms: 30_000 }]).first
    assert_equal JSON.parse(File.read(File.join(__dir__, "shots/2.json"))), result
  end

  def test_comparison_uses_the_previous_best_and_keeps_the_plain_page
    data = { length: 30, best: { "30" => { speed: 100, exact: 90 } } }
    slower, tie = play(data.to_json, [RESULT, RESULT.merge(right: 125, keys: 125)])
    heading, previous, current, message, label, facts = slower.fetch("parts").first.fetch("parts")
    assert_equal ["80 wpm", "-20 WPM"], heading["parts"].map { |part| part["text"] }.compact
    assert_equal 26, heading["h"]
    assert_equal [22, nil], heading["parts"].select { |part| part["kind"] == "text" }.map { |part| part["size"] }
    assert_equal "Information", label.dig("parts", 1, "text")
    assert_equal "text", heading["parts"][-2]["tone"]
    assert_equal [1.0, 0.8], [previous, current].map { |row| row.dig("parts", 3, "hold") }
    assert_equal slower.fetch("text"), message.dig("parts", 1, "text")
    assert_equal slower.fetch("facts"), facts["facts"]
    assert_equal "+0 WPM", tie.dig("parts", 0, "parts", 0, "parts", 2, "text")
  end

  def test_no_previous_best_or_right_letters
    empty, first = play("{}", [RESULT.merge(right: 0), RESULT])
    lines = first.fetch("parts").first.fetch("parts")[3...-2]
    assert_equal 2, lines.size
    assert_equal first.fetch("text"), lines.map { |line| line.dig("parts", 1, "text") }.join(" ")
    [empty, first].each do |result|
      heading, previous, current = result.fetch("parts").first.fetch("parts")
      assert_equal 1, heading["parts"].count { |part| part["kind"] == "text" }
      assert_equal "—", previous.dig("parts", 5, "text")
      assert_equal 0, previous.dig("parts", 3, "hold")
      assert_equal result == empty ? 0 : 1, current.dig("parts", 3, "hold")
    end
  end

  def test_store_test_and_lengths
    data = { length: 30, best: { "15" => { speed: 91, exact: 93 }, "30" => { speed: 85, exact: 92 },
                                 "60" => { speed: 76, exact: 95 } } }
    test, modes = play(data.to_json, [{ on: "open" }, MODES.merge(screen: "result", id: "item")])
    example = JSON.parse(File.read(File.join(__dir__, "shots/1.json")))
    words = File.readlines(File.join(__dir__, "words.txt"), chomp: true)
    [test, example].each do |screen|
      sample = screen.delete("text").split(" ")
      assert_equal 150, sample.length
      assert_empty sample - words
      refute sample.each_cons(2).any? { |a, b| a == b }
    end
    assert_equal example, test
    assert_equal JSON.parse(File.read(File.join(__dir__, "shots/3.json"))), modes
  end

  def test_request_numbers_are_only_for_replies
    events = [{ on: "open", n: 0 }, RESULT.merge(n: 1, settings: { project: "Sea" }),
              MODES.merge(screen: "result", id: "", n: 2), MODES.merge(screen: "result", id: "item")]
    replies = play("{}", events) do |kept|
      assert_equal({ "length" => 30, "best" => { "30" => { "speed" => 80, "exact" => 91 } } }, kept)
    end
    assert_equal [0, 1, 2, nil], replies.map { |line| line["n"] }
    refute replies.last.key?("n")
    assert_equal replies.last.merge("n" => 2), replies[2]
  end

  def test_failed_length_write_numbers_both_replies
    replies = play("{}", [{ on: "pick", action: "start", id: "15", n: 7 }], missing: true)
    assert_equal [7, 7], replies.map { |line| line["n"] }
    assert_equal 15, replies.first["seconds"]
    assert_equal "say", replies.last["do"]
  end

  def test_failed_write_does_not_claim_a_record
    result, modes = play("{}", [RESULT.merge(n: 3), MODES], missing: true)
    assert_equal 3, result["n"]
    assert_includes result["text"], "Could not save"
    assert_equal "failed", result["kind"]
    refute result.key?("parts")
    assert_equal "none yet", result["facts"].last["value"]
    assert_equal "", modes["items"][1]["note"]
  end
end
