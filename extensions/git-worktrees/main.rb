require "json"
require_relative "worktrees"

def tell(message)
  message = message.merge(n: @request_n) if @request_n.is_a?(Integer)
  line = JSON.generate(message)
  if message[:items] && line.bytesize >= 1_048_576
    message[:items].each { |item| item[:page].delete(:parts) }
    line = JSON.generate(message)
  end
  puts line
  $stdout.flush
end

def choose
  tell(show: "form", id: "repository", title: "Git Worktrees", send: "list worktrees",
       fields: [{ id: "folder", label: "Repository path", hint: "~/Code/atlas" }])
end

def diagram(index, title, tag, path)
  # Eight canvases fit a screen. Every row keeps the full path in its facts.
  return if index >= 8 || path == "/"

  header = [{ kind: "icon", icon: "branch" }, { kind: "text", text: title, size: 16, bold: true, w: "1fr" }]
  if tag == "locked"
    header << { kind: "icon", icon: "lock" } << { kind: "text", text: "Locked", tone: "accent" }
  end

  segments = path.split("/").drop(1)
  segments = [segments[0...-2].join("/"), *segments.last(2)] if segments.size > 3
  segments[0] = "/" + segments[0]
  id = "folders-#{index}"
  shapes = []
  segments.each_with_index do |segment, n|
    x = 68 * n
    y = 14 + 58 * n
    if n.positive?
      left = (x - 56) / 300.0
      mid = (y + 14) / 174.0
      shapes << { kind: "line", id: "#{id}-link-#{n}", w: 300, h: 174, fill: "accent", width: 2,
                  points: [left, (y - 30) / 174.0, left, mid, (x - 2) / 300.0, mid] }
    end
    last = n == segments.size - 1
    chars = segment.scan(/\X/)
    label = chars.size > 18 ? "…" + chars.last(17).join : segment
    shapes << { kind: "text", id: "#{id}-segment-#{n}", x: x, y: y, w: 300 - x, h: 28,
                text: label, bold: last, fill: last ? "accent" : "text" }
  end
  [{ kind: "row", h: 26, gap: 12, parts: header },
   { kind: "canvas", id: id, h: 174, box: [300, 174], shapes: shapes }]
end

paths = {}
while (line = $stdin.gets)
  event = JSON.parse(line)
  @request_n = event["n"]
  case event["on"]
  when "open"
    choose
  when "send"
    next unless event["screen"] == "repository"

    paths.clear
    begin
      rows = Worktrees.list(event.dig("values", "folder"))
      raise Worktrees::Error, "More than 1,000 worktrees. Choose a smaller repository." if rows.size > 1000

      items = rows.each_with_index.map do |worktree, index|
        path = worktree[:path]
        paths[index.to_s] = path
        display = path.gsub(/[[:cntrl:]]/, "�")
        item = { id: index.to_s, title: worktree[:title], note: display, tag: worktree[:tag],
                 icon: Worktrees.icon(worktree[:tag]),
                 section: worktree[:tag] == "prunable" ? "Missing" : "Worktrees",
                 page: { facts: [{ name: "Checkout", value: worktree[:title] }, { name: "Path", value: display }] } }
        item[:tone] = "warning" if worktree[:tag] == "prunable"
        parts = diagram(index, worktree[:title], worktree[:tag], display)
        item[:page][:parts] = parts if parts
        item
      end
      tell(show: "list", id: "trees", title: "Git Worktrees", items: items, actions: [{ id: "copy", title: "copy path", icon: "clipboard" }])
    rescue Worktrees::Error => e
      tell(show: "page", id: "error", title: "Git Worktrees", kind: "failed", head: "Cannot list worktrees", text: "#{e.message}\n\nPress Esc to edit the path.")
    end
  when "back"
    paths.clear
  when "pick"
    next unless event["screen"] == "trees" && event["action"] == "copy"

    path = paths[event["id"]]
    path ? tell(do: "copy", text: path) : choose
  end
end
