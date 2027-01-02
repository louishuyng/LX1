require "open3"
require "minitest/autorun"
require_relative "color"

class ColorTest < Minitest::Test
  def test_sample
    sample = Color.new("#336699")
    assert_equal({ "hex" => "#336699", "rgb" => "rgb(51 102 153)", "hsl" => "hsl(210 50% 40%)",
                   "oklch" => "oklch(49.93% 0.0987 250.4)" }, sample.formats)
    assert_in_delta 5.99779, sample.contrast["white"], 0.00001
    assert_in_delta 3.50129, sample.contrast["black"], 0.00001
  end

  def test_primaries_and_hue_wrap
    assert_equal "oklch(62.8% 0.2577 29.2)", Color.new("#ff0000").formats["oklch"]
    assert_equal "hsl(120 100% 50%)", Color.new("#00ff00").formats["hsl"]
    assert_equal "hsl(240 100% 50%)", Color.new("#0000ff").formats["hsl"]
    assert_equal "hsl(300 100% 50%)", Color.new("#ff00ff").formats["hsl"]
    assert_equal "#ABCDEF", Color.new("#abcdef").hex
  end

  def test_neutrals
    black = Color.new("#000000")
    white = Color.new("#FFFFFF")
    assert_equal "oklch(0% 0 0)", black.formats["oklch"]
    assert_equal "oklch(100% 0 0)", white.formats["oklch"]
    assert_equal "hsl(0 0% 50.2%)", Color.new("#808080").formats["hsl"]
    assert_equal 21, black.contrast["white"]
    assert_equal 21, white.contrast["black"]
    assert_equal 1, black.contrast["black"]
    assert_equal 1, white.contrast["white"]
  end

  def test_reject_invalid_samples
    [nil, 0, "ABCDEF", "#123456\n", "#FFFFFFFF", "#GGGGGG", "#fff"].each do |bad|
      assert_raises(ArgumentError) { Color.new(bad) }
    end
  end
end

require "tmpdir"
require_relative "history"

class HistoryTest < Minitest::Test
  def test_six_distinct_values_only
    Dir.mktmpdir do |dir|
      history = History.new(dir)
      7.times { |i| assert history.add("#00000#{i}") }
      assert history.add("#000003")
      assert_equal %w[#000003 #000006 #000005 #000004 #000002 #000001], History.new(dir).colors
      assert_raises(ArgumentError) { history.add("bogus") }
      assert history.clear
      assert_empty History.new(dir).colors
    end
  end

  def test_damaged_history_and_missing_folder
    Dir.mktmpdir do |dir|
      file = File.join(dir, "history.json")
      File.write(file, "")
      assert_empty History.new(dir).colors
      File.write(file, '{"broken"')
      assert_empty History.new(dir).colors
      File.write(file, '[null,{},1,"#ffaa55","invalid","#FFAA55"]')
      assert_equal ["#FFAA55"], History.new(dir).colors
      history = History.new(File.join(dir, "missing"))
      refute history.add("#FFFFFF")
      assert_equal ["#FFFFFF"], history.colors
    end
  end
end

class PickerTest < Minitest::Test
  def replies(dir, events)
    output, err, status = Open3.capture3({ "LX1_DATA" => dir }, "/usr/bin/ruby", File.join(__dir__, "main.rb"),
                                         stdin_data: events.map(&:to_json).join("\n"))
    assert status.success?, err
    output.lines.map { |line| JSON.parse(line) }
  end

  def test_sample_cancel_and_resume
    Dir.mktmpdir do |dir|
      pick = { on: "pick", screen: "colours", id: "", action: "sample" }
      rows = replies(dir, [{ on: "open", n: 1 }, pick.merge(n: 2), { on: "sampled", hex: "", n: 3 },
                           pick.merge(n: 4), { on: "sampled", hex: "#336699", n: 5 },
                           pick.merge(action: "read", id: "#336699", n: 6),
                           pick.merge(screen: "#336699", action: "rgb", id: "item", n: 7)])
      assert_equal [1, 2, 4, 5, 6, 7], rows.map { |r| r.delete("n") }
      assert_equal %w[sample enter], rows[0]["actions"].map { |a| a["id"] }
      assert rows[0]["actions"].all? { |a| a["always"] }
      assert_equal [{ "do" => "sample" }] * 2, rows[1..2]
      [rows[0], rows[3], rows[4]].each_with_index do |row, index|
        assert_equal JSON.parse(File.read(File.join(__dir__, "shots/#{index + 1}.json"))), row
      end
      assert_equal "51 102 153", rows[3]["items"].first["note"]
      assert_includes rows[3]["items"].first["words"], "rgb(51 102 153)"
      assert_equal %w[hex sample], rows[3]["actions"].first(2).map { |a| a["id"] }
      assert_equal %w[cmd+shift+r cmd+shift+h cmd+shift+o], rows[3]["actions"].map { |a| a["key"] }.compact
      assert_equal({ "do" => "copy", "text" => "rgb(51 102 153)" }, rows[5])
      restarted = replies(dir, [{ on: "sampled", hex: "#ffffff" }, { on: "sampled", hex: "invalid" }])
      assert_equal %w[#FFFFFF #336699], restarted[0]["items"].map { |i| i["id"] }
      assert_equal "bad", restarted[1]["tone"]
      assert_equal %w[#FFFFFF #336699], History.new(dir).colors
    end
  end

  def test_recent_background_uses_the_higher_contrast
    Dir.mktmpdir do |dir|
      events = %w[336699 EFAD68 757575 767676].map do |hex|
        { on: "send", screen: "enter", values: { hex: hex } }
      end
      recent = replies(dir, events).last.fetch("items")
      assert_equal ["Black AA", "White AA", "Black AA", "White AA"], recent.map { |row| row["tag"] }
      recent.each do |row|
        ratios = Color.new(row["color"]).contrast
        value = ratios.fetch(row["tag"].split.first.downcase)
        assert_equal ratios.values.max, value
        assert_operator value, :>=, 4.5
      end
    end
  end

  def test_manual_input_and_history
    Dir.mktmpdir do |dir|
      events = [{ on: "pick", screen: "colours", id: "", action: "enter" },
                { on: "send", screen: "enter", values: { hex: "xyz" } },
                { on: "send", screen: "enter", values: { hex: "336699" } }]
      sample = Color.new("#336699")
      pick = { on: "pick", screen: "colours", id: sample.hex }
      sample.formats.each_key { |action| events << pick.merge(action: action) }
      clear = { on: "send", screen: "clear", values: { choice: "clear" } }
      events.concat([clear, pick.merge(action: "clear"), { on: "back" }, clear, pick.merge(action: "clear"), clear])
      rows = replies(dir, events)
      assert_equal "form", rows[0]["show"]
      assert_equal "say", rows[1]["do"]
      assert_equal sample.hex, rows[2]["items"].first["color"]
      assert_equal JSON.parse(File.read(File.join(__dir__, "shots/2.json"))), rows[2]
      assert_equal %w[good bad], rows[2]["items"].first["page"]["facts"].map { |f| f["tone"] }
      assert_equal sample.formats.values, rows[3..6].map { |r| r["text"] }
      assert_equal rows[2], rows[7]
      assert_equal "clear", rows[8]["id"]
      assert_equal rows[2], rows[9]
      assert_equal "clear", rows[10]["id"]
      assert_empty rows[11]["items"]
      assert_empty History.new(dir).colors
    end
  end
end
