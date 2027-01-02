# The acceptance test of pages with parts and a canvas: a live treemap of a folder, made with the public protocol only.
# It reads names and sizes. It never moves or deletes a file.
require "json"

$stdout.sync = true
GAP = 3
LIP = 3
# The colour of each kind of file, for a dark and for a light look.
KINDS = %w[#ffbd89/#843405 #f4c776/#713c00 #cdb6ff/#63227a #88dbb2/#105637 #e8e2a0/#5b5200 #90d4de/#064959 #a8caff/#123d90 #a6abb6/#444957 #ff9292/#931732].freeze
MOST = 24
DEEPEST = 4
SAMPLE = {
  "Movies" => { "Trip to Da Lat" => 31.2, "Old phone" => 18.4, "Clips" => 6.1 },
  "Projects" => { "lamp" => { "build" => 12.8, "source" => 1.1, "pictures" => 2.9 }, "harbour" => { "node_modules" => 7.7, "source" => 0.6 }, "notes" => 0.3 },
  "Pictures" => { "2025" => 9.6, "2026" => 11.9, "Scans" => 1.4 },
  "Downloads" => { "installer.dmg" => 4.8, "maps.zip" => 3.1, "fonts" => 0.7 },
  "Music" => { "Live" => 5.2, "Demos" => 1.9 },
  "Caches" => { "browser" => 3.9, "tiles" => 1.3 },
  "Papers" => 1.2
}.freeze


Node = Struct.new(:path, :name, :bytes, :kids, :ink) do
  def folder?
    !kids.empty?
  end

  def at(names)
    names.reduce(self) { |n, x| n && n.kids[x] }
  end

  def add(names, bytes)
    self.bytes += bytes
    return if names.empty?

    kids[names[0]] ||= Node.new("#{path}/#{names[0]}", names[0], 0, {}, ink || (kids.size % 9) + 1)
    kids[names[0]].add(names[1..], bytes)
  end

  def largest
    kids.values.sort_by { |k| [-k.bytes, k.name] }
  end

end

def say(line)
  puts(JSON.generate(line))
end

def size_text(bytes)
  unit = %w[B KB MB GB TB].each_with_index.find { |_, i| bytes < 1000**(i + 1) } || ["TB", 4]
  value = bytes.to_f / 1000**unit[1]
  format(unit[1] > 0 ? "%.1f %s" : "%.0f %s", value, unit[0])
end

# Squarified treemap: strips of tiles that are as close to square as they come.
def squares(sizes, x, y, w, h)
  out = []
  total = sizes.sum.to_f
  return out if total <= 0

  left = sizes.map { |s| s / total * w * h }
  until left.empty?
    side = [w, h].min
    worst = ->(row) { sum = row.sum; row.map { |a| [side * side * a / (sum * sum), sum * sum / (side * side * a)].max }.max }
    n = 1
    n += 1 while n < left.size && worst.(left[0..n]) <= worst.(left[0...n])
    row = left.shift(n)
    yield w >= h, n if block_given?
    deep = left.empty? ? (w >= h ? w : h) : row.sum / side
    at = 0.0
    row.each do |a|
      long = a / row.sum * side
      out << (w >= h ? [x, y + at, deep, long] : [x + at, y, long, deep])
      at += long
    end
    w >= h ? (x += deep; w -= deep) : (y += deep; h -= deep)
  end
  out
end

class Storage
  def initialize
    @news = Queue.new
    @ticked = {}
    @place = []
    @size = [0, 0]
    @boxes = {}
    scan_sample
  end

  def run
    loop do
      if IO.select([$stdin], nil, nil, @scan&.alive? || !@news.empty? ? 0.4 : nil)
        line = $stdin.gets or break
        hear(JSON.parse(line))
      end
      count
    end
  end

  def scan_sample
    start("Invented folders") do
      leaves = []
      walk = ->(names, x) { x.is_a?(Hash) ? x.each { |k, v| walk.(names + [k], v) } : leaves << [names, (x * 1e9).to_i] }
      walk.([], SAMPLE)
      12.times { leaves.each_with_index { |(names, bytes), i| @news << [names, bytes / 12]; sleep 0.03 if (i % 2).zero? } }
    end
  end

  def scan(folder)
    start(File.basename(folder)) do
      look = lambda do |dir, names|
        Dir.each_child(dir) do |name|
          full = File.join(dir, name)
          stat = File.lstat(full)
          at = names.size < DEEPEST ? names + [name.scrub] : names
          stat.directory? ? look.(full, at) : @news << [at, stat.blocks * 512]
        rescue SystemCallError
          next
        end
      rescue SystemCallError
        nil
      end
      look.(folder, [])
    end
  end

  def start(name, &work)
    @scan&.kill&.join
    @news.clear
    @ticked.clear
    @place = []
    @root = Node.new("", name, 0, {}, nil)
    @scan = Thread.new do
      work.call
    ensure
      @news << :finished
    end
  end

  def count
    return if @news.empty?

    @news.size.times do
      item = @news.pop
      @root.add(*item) unless item == :finished
    end
    return if @overlay
    show
    map(ms: 400, steady: true)
  end

  def here
    @root.at(@place) || @root
  end

  def tick(node)
    @ticked[node.path] ? "yes" : (@ticked.keys.any? { |k| k.start_with?("#{node.path}/") } ? "part" : "no")
  end

  def share(node)
    here.bytes.zero? ? 0 : (node.bytes * 100.0 / here.bytes).round
  end

  ACTIONS = [
    { id: "go", title: "Open" },
    { id: "tick", title: "Select", key: "space" },
    { id: "review", title: "Review", key: "cmd+shift+r" },
    { id: "choose", title: "Choose a folder", key: "cmd+shift+f" },
    { id: "up", title: "Go back" }
  ].freeze

  def fits(node)
    node.folder? ? %w[go tick review choose] : %w[tick review choose]
  end

  def show
    busy = @scan.alive?
    picked = @ticked.values.sum(&:bytes)
    @overlay = false
    actions = @place.empty? ? ACTIONS[0...-1] : ACTIONS[0...-1] + [ACTIONS.last.merge(always: true)]
    say(show: "page", id: "map", title: here.name, busy: busy, actions: actions, esc: @place.empty? ? "" : "up", parts: [
          { kind: "column", gap: 10, h: "1fr", parts: [
            { kind: "row", gap: 12, parts: [
              { kind: "text", text: ([@root.name] + @place).join("  ›  "), w: "1fr", bold: true, size: 15 },
              { kind: "text", text: picked.positive? ? "#{size_text(picked)} selected" : "#{size_text(here.bytes)}#{busy ? " so far" : ""}", tone: picked.positive? ? "accent" : "muted", w: 170, align: "right" }
            ] },
            { kind: "canvas", id: "tiles", h: "3fr" },
            { kind: "list", id: "rows", h: "2fr", empty: "Nothing counted yet.", items: here.largest.first(200).map { |n| { id: n.path, title: n.name, tag: size_text(n.bytes), tick: tick(n), icon: n.folder? ? "folder" : "document", actions: fits(n) } } }
          ] }
        ])
  end

  # `from`: the box that the tiles grow out of.
  def map(ms: 230, steady: false, from: nil)
    w, h = @size
    return if w <= GAP || h <= GAP

    nodes = here.largest.reject { |n| n.bytes.zero? }.first(MOST)
    strips = []
    boxes = squares(nodes.map { |n| [n.bytes, nodes[0].bytes * 0.012].max }, GAP, GAP, w - GAP, h - GAP) do |column, count|
      strips << [column, count]
    end
    # Matching ids alone aren't enough: only neighbours sharing the same cuts can move together.
    layout = [nodes.map(&:path), strips]
    ms = 0 if layout != @layout && (!from || @scan&.alive?)
    @layout = from ? nil : layout
    @boxes = {}
    shapes = nodes.zip(boxes).flat_map do |node, (x, y, tw, th)|
      # Round shared edges, not the size of each tile independently.
      left, top, right, bottom = [x, y, x + tw, y + th].map(&:round)
      box = @boxes[node.path] = [left, top, [right - left - GAP, 1].max, [bottom - top - GAP, 1].max]
      tile(node, *box, from && inside(box, from))
    end
    say(draw: "tiles", ms: ms, steady: steady, clear: true, shapes: shapes)
  end

  def inside(box, from)
    w, h = @size
    [from[0] + box[0] / w * from[2], from[1] + box[1] / h * from[3], box[2] / w * from[2], box[3] / h * from[3]].map { |n| n.round(1) }
  end

  def tile(node, x, y, w, h, from)
    id = node.path
    state = tick(node)
    base = { id: id, name: "#{node.name}, #{size_text(node.bytes)}", x: x, y: y, w: w, h: h, radius: 6, fill: "#{KINDS[node.ink - 1]} 62%", actions: fits(node) }
    base[:from] = from if from
    out = [base, { id: "#{id}|face", inside: id, w: w, h: h - LIP, radius: 6, fill: "#{KINDS[node.ink - 1]} #{state == "no" ? 24 : 38}%" }]
    return out if w < 30 || h < 26

    tall = h > 52
    compact = tall && w <= 76 && h < 66
    icon_y = tall ? (compact ? 4 : 7) : (h - LIP - 16) / 2
    out << { id: "#{id}|icon", inside: id, kind: "icon", text: node.folder? ? "folder" : "document", x: 8, y: icon_y, w: 16, h: 16 }
    if tall && (w >= 55 || h >= 63)
      below = h >= (compact ? 63 : 66) && w < 54 + node.name.length * 9
      left = below ? 5 : 30
      right = below || w <= 76 ? 5 : 26
      top = below ? (compact ? 21 : 23) : 6
      out << { id: "#{id}|name", inside: id, kind: "text", text: node.name, size: 12, x: left, y: top, w: [w - left - right, 1].max, h: compact ? 13 : 14 }
    end
    out << { id: "#{id}|part", inside: id, kind: "text", text: "#{share(node)}%", size: 17, bold: true, x: tall ? 9 : 30, y: tall ? h - LIP - 26 : (h - LIP - 22) / 2, w: [w - (tall ? 14 : 34), 1].max, h: 22, fit: "hide" }
    out << { id: "#{id}|size", inside: id, kind: "text", text: size_text(node.bytes), size: 11, fill: "muted", align: "right", x: 60, y: h - LIP - 24, w: w - 69, h: 20, fit: "hide" } if tall && w > 130
    out << { id: "#{id}|tick", inside: id, kind: "tick", tick: state, click: "tick", x: w - 23, y: 7, w: 16, h: 16 } if tall && w > 76
    out
  end

  def hear(event)
    case event["on"]
    when "open" then show
    when "size" then @size = [event["w"], event["h"]]; map(ms: 0)
    when "back"
      if event["screen"] == "map"
        show
        map
      end
    when "pick" then pick(event)
    when "send" then choose(event["values"]["path"])
    end
  end

  def pick(event)
    node = find(event["id"].to_s)
    @overlay = true if %w[review choose clean].include?(event["action"])
    case event["action"]
    when "go" then go(node)
    when "up" then up
    when "tick" then flip(node); show; map
    when "review" then review
    when "choose" then say(show: "form", id: "choose", title: "Choose a folder", send: "count", fields: [{ id: "path", label: "Folder", hint: "~/Downloads" }])
    when "drop" then @ticked.delete(event["id"]); @ticked.empty? ? (show; map) : review
    when "clean" then say(show: "page", id: "ended", kind: "done", title: "Done", head: "Nothing was moved", text: "This is a prototype. It would have moved #{@ticked.size} items to the Trash, and asked first.")
    end
  end

  def find(path)
    @root.at(path.split("/").reject(&:empty?))
  end

  def go(node)
    return show unless node&.folder?

    from = @boxes[node.path]
    @place = node.path.split("/").reject(&:empty?)
    show
    map(ms: 260, from: from)
  end

  def up
    @place.pop
    show
    map(ms: 260)
  end

  def flip(node)
    return unless node

    return @ticked.delete(node.path) if @ticked[node.path]

    # What lies in it is part of it now, and what it lies in is not ticked as a whole.
    @ticked.reject! { |k, _| k.start_with?("#{node.path}/") || node.path.start_with?("#{k}/") }
    @ticked[node.path] = node
  end

  def review
    if @ticked.empty?
      @overlay = false
      return say(do: "say", text: "Select something first")
    end

    say(show: "page", id: "review", title: "Review", parts: [
          { kind: "column", gap: 10, h: "1fr", parts: [
            { kind: "text", text: "#{@ticked.size} selected, #{size_text(@ticked.values.sum(&:bytes))}", bold: true, size: 15 },
            { kind: "text", text: "Look at each one before you clean up.", tone: "muted" },
            { kind: "list", id: "picks", h: "1fr", items: @ticked.values.sort_by { |n| -n.bytes }.map { |n| { id: n.path, title: n.name, note: n.path.delete_prefix("/"), tag: size_text(n.bytes), tick: "yes", icon: n.folder? ? "folder" : "document" } } }
          ] }
        ], actions: [{ id: "drop", title: "Leave it out" }, { id: "clean", title: "Clean up", key: "cmd+backspace", sure: "Move #{@ticked.size} items to the Trash?" }])
  end

  def choose(path)
    folder = File.expand_path(path.to_s.strip)
    return say(show: "form", id: "choose", title: "Choose a folder", send: "count", fields: [{ id: "path", label: "Folder", value: path, wrong: "no folder there" }]) unless File.directory?(folder)

    scan(folder)
    show
    map
  end
end

Storage.new.run if $PROGRAM_NAME == __FILE__
