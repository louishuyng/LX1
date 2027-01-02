require_relative "brew"

class Homebrew
  READ = { id: "read", title: "read", icon: "info" }.freeze
  HOME = { id: "home", title: "open its website", icon: "web" }.freeze
  NAME = { id: "name", title: "copy package name", icon: "clipboard" }.freeze
  UPGRADE = { id: "copy", title: "copy upgrade command", icon: "terminal" }.freeze
  REFRESH = { id: "refresh", title: "refresh", icon: "refresh" }.freeze
  RETRY = { id: "refresh", title: "try again", icon: "refresh" }.freeze

  def run
    @packages = {}
    @screens = []
    while (line = $stdin.gets)
      request = handle(line)
      request = refresh while request == :refresh
      break if request == :quit
    end
  end

  def tell(message)
    message[:n] = @n if @n
    line = JSON.generate(message)
    if message[:items] && line.bytesize >= 1_000_000
      message[:items].each { |item| item[:page].delete(:parts) }
      line = JSON.generate(message)
    end
    # Keep every row and its Read action if previews exceed the line limit.
    if message[:items] && line.bytesize >= 1_000_000
      message[:items].each do |item|
        item.delete(:page)
        item[:note] = item[:note].split(" · ", 2).first
      end
      line = JSON.generate(message)
    end
    if message[:show] && @screens.size == 5
      delay = @screens.shift + 1 - Process.clock_gettime(Process::CLOCK_MONOTONIC)
      sleep(delay) if delay > 0
    end
    puts line
    $stdout.flush
    @screens << Process.clock_gettime(Process::CLOCK_MONOTONIC) if message[:show]
  end

  def status(text, actions = [])
    tell(show: "page", id: "packages", title: "Homebrew", text: text, actions: actions)
  end

  def refresh
    query = @query
    @query = nil
    @selected = nil
    @visible = {}
    @packages = {}
    status("Reading installed formulae and casks…")
    begin
      @packages = Brew.installed
    rescue Errno::ENOENT
      return status("Could not find Homebrew. Check your PATH or install it from [brew.sh](https://brew.sh).", [RETRY])
    rescue Brew::Failure, SystemCallError
      return status("Could not read installed packages. Check brew list in Terminal and try again.", [RETRY])
    end
    return status("No formulae or casks installed. Refresh after installing a package.", [REFRESH]) if @packages.empty?

    # A nil query leaves filtering to LX1, including on older launchers without n.
    @query = query || "" if @n && @packages.size > 1000
    @checking = true
    show_list
    list_n = @n
    begin
      text = Brew.run("info", "--installed", "--json=v2") do |line|
        return :quit unless line
        request = handle(line)
        return :refresh if request == :refresh
        # Only a new search changes which list the version check updates.
        list_n = @n if request == :search
      end
      @packages.merge!(Brew.details(@packages, text))
    rescue Brew::Failure, SystemCallError
      # The installed names are still usable if Homebrew cannot check versions.
    end
    @n = list_n
    @checking = false
    # Sending "packages" while a detail is open would pop it off LX1's stack.
    @list_pending = @selected
    @selected ? show_page(@packages.fetch(@selected)) : show_list(regroup: true)
  end

  def group(package)
    return "Updates" if package[:outdated]
    return "Unknown" if package[:requested].nil?

    package[:requested] ? "Installed" : "Dependencies"
  end

  def kind_label(package)
    case package[:requested]
    when true then package[:kind]
    when false then "#{package[:kind]} · dependency"
    else "#{package[:kind]} · install reason unknown"
    end
  end

  def package_icon(package)
    return "up" if package[:outdated]
    return "apps" if package[:kind] == "cask"

    package[:requested] == false ? "terminal" : "tool"
  end

  def show_list(regroup: false)
    @list_pending = false
    matches = @packages.values
    key = @query.to_s.strip.downcase
    unless key.empty?
      matches.select! do |p|
        p[:token].downcase.include?(key) || p[:name].downcase.include?(key) ||
          kind_label(p).include?(key) || p[:about].to_s.downcase.include?(key)
      end
    end
    groups = matches.group_by { |p| group(p) }
    packages = %w[Updates Installed Dependencies Unknown].flat_map do |section|
      groups.fetch(section, []).sort_by { |p| p[:name].downcase }
    end
    # LX1 follows the selected id across a sort. Keep it above the row limit
    # when a late version check reorders a full list.
    visible = if regroup && packages.size > 1000 && @visible.size == 1000
                packages.select { |p| @visible.key?(p[:id]) }
              else
                packages.first(1000)
              end
    comparisons = 0
    items = visible.map do |p|
      note = kind_label(p)
      note += " · #{p[:about]}" unless p[:about].to_s.empty?
      section = group(p)
      actions = package_actions(p, list: true).map { |a| a[:id] }
      versions = update_versions(p)
      page = preview(p, versions)
      # At most six parts per comparison, 200 across the screen.
      if versions && comparisons < 33
        page[:parts] = update_parts(p)
        comparisons += 1
      end
      item = { id: p[:id], title: p[:name], note: note, section: section, page: page, actions: actions }
      item[:words] = p[:token] if p[:token] != p[:name]
      item[:icon] = package_icon(p)
      item.merge!(tag: "update", tone: "warning") if p[:outdated]
      item
    end
    @visible = items.each_with_object({}) { |item, ids| ids[item[:id]] = true }
    title = +"Homebrew"
    title << " · first 1,000 of #{packages.size}" if packages.size > items.size
    title << " · checking for updates…" if @checking
    title << " · some details unavailable" if !@checking && packages.any? { |p| !p[:installed] }
    actions = [READ, HOME, NAME, UPGRADE, REFRESH].select { |a| items.any? { |i| i[:actions].include?(a[:id]) } }
    list = { show: "list", id: "packages", title: title, busy: @checking, items: items, actions: actions }
    list[:filter] = "program" if @query
    tell(list)
  end

  def package_actions(package, list: false)
    actions = [NAME]
    actions << HOME if package[:home]
    actions << UPGRADE if package[:outdated]
    actions << READ if list
    actions << REFRESH
  end

  def update_versions(package)
    return unless package[:outdated]

    versions = package.values_at(:installed, :latest)
    versions if versions.all? { |v| !v.strip.empty? && !v.match?(/[`[:cntrl:]]/) }
  end

  def update_parts(package)
    parts = [{ kind: "text", text: package[:name], bold: true }]
    parts << { kind: "text", text: package[:about] } unless package[:about].empty?
    parts << { kind: "row", h: 44, gap: 12, parts: [
      { kind: "text", text: package[:installed], size: 16, align: "center", w: "1fr" },
      { kind: "icon", icon: "right" },
      { kind: "text", text: package[:latest], size: 16, align: "center", tone: "good", w: "1fr" }
    ] }
    parts
  end

  def preview(package, versions = nil)
    facts = []
    text = "# #{package[:name]}"
    if package[:installed]
      text += "\n\n`#{versions.join(" → ")}`" if versions
      text += "\n\n#{package[:about]}" unless package[:about].empty?
      facts << { name: "Installed", value: package[:installed] }
      unless package[:latest].empty?
        latest = { name: "Latest", value: package[:latest] }
        latest[:tone] = "good" if package[:outdated]
        facts << latest
      end
    else
      text += @checking ? "\n\nChecking versions…" : "\n\nCould not read versions. Refresh to try again."
    end
    facts << { name: "Type", value: kind_label(package) }
    { text: text, facts: facts }
  end

  def show_page(package)
    page = preview(package)
    if (command = Brew.upgrade(package))
      page[:text] += "\n\nUpgrade in Terminal:\n\n```\n#{command}\n```"
    end
    tell(page.merge(show: "page", id: package[:id], title: package[:name], actions: package_actions(package)))
  end

  def handle(line)
    event = JSON.parse(line)
    @n = event["n"].is_a?(Integer) ? event["n"] : nil
    case event["on"]
    when "open"
      @query = nil
      return :refresh
    when "search"
      return stale unless @query && @n && !@selected && event["screen"] == "packages" && event["text"].is_a?(String)
      @query = event["text"]
      show_list
      return :search
    when "back"
      if event["screen"] == "packages" && @selected
        @selected = nil
        show_list(regroup: true) if @list_pending
      end
    when "pick"
      list = event["screen"] == "packages" && !@selected
      page = @selected && event["screen"] == @selected && ["", "item"].include?(event["id"])
      return stale unless list || page
      return stale if list && @query && event.fetch("text", "") != @query
      return :refresh if event["action"] == "refresh"
      return stale if list && !@visible.key?(event["id"])

      package = @packages[list ? event["id"] : @selected]
      return stale unless package
      case event["action"]
      when "read"
        return stale unless list
        @selected = package[:id]
        show_page(package)
      when "name" then tell(do: "copy", text: package[:token])
      when "home"
        return tell(do: "say", text: "No website listed.") unless package[:home]
        tell(do: "open", link: package[:home])
      when "copy"
        command = Brew.upgrade(package)
        return tell(do: "say", text: "No update listed for this package.") unless command
        tell(do: "copy", text: command)
      else stale
      end
    end
  end

  def stale
    tell(do: "say", text: "Selection unavailable. Refresh and choose again.")
  end
end

Homebrew.new.run
