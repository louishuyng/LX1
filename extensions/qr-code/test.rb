require "json"
require "minitest/autorun"
require "tmpdir"
require_relative "qr_code"

class QRCodeTest < Minitest::Test
  def test_store_shape_ids
    ids = [2, 3].flat_map do |number|
      shot = JSON.parse(File.read(File.join(__dir__, "shots/#{number}.json")))
      shapes = preview_canvas(shot).fetch("shapes")
      refute_empty shapes
      shapes.map { |shape| shape.fetch("id") }
    end
    assert ids.all? { |id| id.is_a?(String) && !id.strip.empty? }
    assert_equal ids.uniq, ids
  end

  def test_unusable_input
    qr = QRCode.new(nil)
    [nil, " ", "á" * 257, "missing folder"].each { |v| assert_raises(QRCode::Error) { qr.create(v) } }
  end

  def test_web_host_only_for_unambiguous_links
    assert_equal "example.org", QRCode.web_host("HTTP://Example.ORG:8080/a%20b?q=1#top")
    assert_equal "192.0.2.1", QRCode.web_host("https://192.0.2.1/")
    assert_equal "[2001:db8::1]", QRCode.web_host("https://[2001:db8::1]:443/")
    ["example.org", "ftp://example.org", "https:///path", " https://example.org", "https://example.org\n",
     "https://example.org/a b", "https://example.org/?q=%xz", "https://example.org\\@example.net",
     "https://example.org@example.net", "https://@example.net", "https://a..b", "http://-name.example",
     "http://example.org:", "https://example.org:65536", "https://example.org:bad", "https://%65xample.org",
     "http://127.1", "http://0177.0.0.1", "http://0x7f000001", "http://256.0.0.1"].each do |text|
      assert_nil QRCode.web_host(text), text
    end
  end

  # A column stretches its children across the page. A row gives the code
  # its own width and the two spaces divide the remaining room.
  def preview_canvas(shot)
    row = shot.fetch("parts").first
    assert_equal "row", row.fetch("kind")
    left, canvas, right = row.fetch("parts")
    assert_equal({ "kind" => "space", "w" => "1fr" }, left)
    assert_equal left, right
    assert_equal "canvas", canvas.fetch("kind")
    assert_equal row.fetch("h"), canvas.fetch("w")
    assert_equal canvas.fetch("w"), canvas.fetch("h")
    canvas
  end

  # Store previews ship without the extension files. Compare every embedded
  # module with the PNG the installed extension generates, including its border.
  def check_preview(shot, png, page)
    refute shot.key?("image")
    canvas = preview_canvas(shot)
    facts = shot.fetch("parts").last
    assert_equal page.fetch("facts"), shot.fetch("facts")
    assert_equal({ "kind" => "facts", "facts" => page.fetch("facts") }, facts)
    assert_equal page["actions"], shot["actions"]
    side = png[16, 4].unpack1("N") + 6
    assert_equal [side, side], canvas["box"]
    background, *runs = canvas.fetch("shapes")
    assert_equal({ "kind" => "box", "x" => 0, "y" => 0, "w" => side, "h" => side, "fill" => "#ffffff" },
                 background.reject { |key, _| key == "id" })
    actual = Array.new(side) { "0" * side }
    runs.each do |shape|
      assert_equal %w[box #000000], shape.values_at("kind", "fill")
      assert_equal 1, shape["h"]
      actual.fetch(shape["y"])[shape["x"], shape["w"]] = "1" * shape["w"]
    end
    script = <<~'JS'
      ObjC.import("AppKit")
      function run() {
        const data = $.NSFileHandle.fileHandleWithStandardInput.readDataToEndOfFile
        const bitmap = $.NSBitmapImageRep.imageRepWithData(data)
        const rows = []
        for (let y = 0; y < bitmap.pixelsHigh; y++) {
          let row = ""
          for (let x = 0; x < bitmap.pixelsWide; x++) {
            const pixel = bitmap.colorAtXY(x, y).colorUsingColorSpace($.NSColorSpace.sRGBColorSpace)
            row += pixel.redComponent < 0.5 ? "1" : "0"
          }
          rows.push(row)
        }
        return rows.join("\n")
      }
    JS
    output, err, status = Open3.capture3("/usr/bin/osascript", "-l", "JavaScript", "-e", script, stdin_data: png)
    assert status.success?, err
    border = ["0" * side] * 3
    assert_equal border + output.lines.map { |row| "000#{row.chomp}000" } + border, actual
  end

  def test_real_png_and_cleanup
    Dir.mktmpdir do |dir|
      original = File.join(dir, "user.png")
      File.write(original, "keep")
      env = { "LX1_DATA" => dir }
      Open3.popen3(env, "/usr/bin/ruby", File.join(__dir__, "main.rb")) do |input, output, error, process|
        n = 0
        request = lambda do |event|
          n += 1
          input.puts(JSON.generate(event.merge(n: n)))
          reply = JSON.parse(output.gets)
          assert_equal n, reply.delete("n")
          reply
        end
        sample = File.join(dir, "qr-#{'a' * 24}.png")
        File.write(sample, "left after a forced exit")
        assert_equal JSON.parse(File.read(File.join(__dir__, "shots/1.json"))), request.call(on: "open")
        refute File.exist?(sample)
        names = ["https://example.org", "Meet at Gate 3", "LX1 · Đà Nẵng ' $()"].map.with_index do |message, index|
          page = request.call(on: "send", screen: "input", values: { text: message })
          assert_equal "pixels", page["fit"], page.to_s
          facts = [{ "name" => "Text", "value" => message }]
          if index.zero?
            facts.unshift({ "name" => "Kind", "value" => "Web link" }, { "name" => "Host", "value" => "example.org" })
          end
          assert_equal facts, page["facts"]
          name = page["image"]
          path = File.join(dir, name)
          png = File.binread(path)
          assert_equal "\x89PNG\r\n\x1a\n".b, png[0, 8]
          width, height = png[16, 8].unpack("NN")
          assert_equal width, height
          assert_includes 21..179, width
          assert_equal 0600, File.stat(path).mode & 0777
          if index < 2
            shot = JSON.parse(File.read(File.join(__dir__, "shots/#{index + 2}.json")))
            check_preview(shot, png, page)
          end
          ["", "item"].each do |id|
            assert_equal message, request.call(on: "pick", screen: "code", action: "copy", id: id)["text"]
          end
          input.puts(JSON.generate(on: "back", screen: "input"))
          assert_equal "input", request.call(on: "pick", screen: "code", action: "copy")["id"]
          refute File.exist?(path)
          name
        end
        refute_equal names.first, names.last
        assert_equal "failed", request.call(on: "send", screen: "input", values: { text: "" })["kind"]
        request.call(on: "send", screen: "input", values: { text: "final" })
        input.close
        assert process.value.success?, error.read
      end
      assert_equal ["user.png"], Dir.children(dir)
    end
  end
end
