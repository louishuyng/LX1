require "minitest/autorun"
require_relative "main"

class MapTest < Minitest::Test
  class Sample < Storage
    attr_reader :line

    def scan_sample
      @root = Node.new("", "Sample", 0, {}, nil)
    end

    def say(line)
      @line = line
    end
  end

  def tiles(line)
    line[:shapes].reject { |s| s[:inside] }.to_h { |s| [s[:id], s.values_at(:x, :y, :w, :h)] }
  end

  def test_scan_keeps_a_partition_even_between_updates
    [[420, 147], [663, 251]].each do |width, height|
      sample = Sample.new
      sample.hear("on" => "size", "w" => width, "h" => height)
      old = {}
      moved = false
      [[90, 67, 33], [96, 67, 33], [96, 134, 33], [96, 134, 33, 19], [190, 134, 130, 124], [201, 156, 144, 125]].each do |sizes|
        sizes.each_with_index do |size, i|
          name = i.to_s
          sample.here.add([name], size - (sample.here.kids[name]&.bytes || 0))
        end
        sample.map(ms: 400, steady: true)
        target = tiles(sample.line)
        start = sample.line[:ms].zero? ? target : old
        assert_equal target.keys.sort, start.keys.sort
        moved ||= start != target
        25.times do |frame|
          rects = target.map do |id, box|
            x, y, w, h = start[id].zip(box).map { |a, b| a + (b - a) * frame / 24.0 }
            [x - GAP, y - GAP, x + w, y + h]
          end
          assert_in_delta (width - GAP) * (height - GAP), rects.sum { |x, y, r, b| (r - x) * (b - y) }, 0.001
          rects.combination(2) do |a, b|
            assert a[2] <= b[0] + 0.001 || b[2] <= a[0] + 0.001 || a[3] <= b[1] + 0.001 || b[3] <= a[1] + 0.001
          end
        end
        old = target
      end
      assert moved
    end
  end
end
