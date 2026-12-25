# Lists the formulae and casks that are installed, the outdated ones first, and says more about one.
require "json"
require "open3"

def tell(message)
  puts JSON.generate(message)
  $stdout.flush
end

def package(id, name, about, home, installed, latest, outdated, kind)
  { id: id, name: name, about: about.to_s, home: home, installed: installed.to_s, latest: latest.to_s, outdated: outdated, kind: kind }
end

def installed
  text, status = Open3.capture2("brew", "info", "--installed", "--json=v2")
  return unless status.success?

  all = JSON.parse(text)
  formulae = all["formulae"].select { |f| f["installed"].any? { |i| i["installed_on_request"] } }.map do |f|
    package("formula #{f["name"]}", f["name"], f["desc"], f["homepage"], f["installed"].last["version"], f["versions"]["stable"], f["outdated"], "formula")
  end
  casks = all["casks"].map do |c|
    package("cask #{c["token"]}", c["name"].first || c["token"], c["desc"], c["homepage"], c["installed"], c["version"], c["outdated"], "cask")
  end
  (formulae + casks).sort_by { |p| [p[:outdated] ? 0 : 1, p[:name].downcase] }.to_h { |p| [p[:id], p] }
rescue Errno::ENOENT
  nil
end

ACTIONS = [
  { id: "read", title: "read" },
  { id: "home", title: "open its website" },
  { id: "copy", title: "copy the update command" }
].freeze

def command(package)
  "brew upgrade --#{package[:kind]} #{package[:id].split.last}"
end

def show_list(packages)
  items = packages.values.map { |p| { id: p[:id], title: p[:name], note: p[:about], tag: p[:outdated] ? "update" : "" } }
  tell(show: "list", id: "packages", title: "homebrew", items: items, actions: ACTIONS)
end

def show_page(package)
  facts = [
    { name: "installed", value: package[:installed] },
    { name: "latest", value: package[:latest] },
    { name: "type", value: package[:kind] }
  ]
  text = "# #{package[:name]}\n\n#{package[:about]}\n\n[website](#{package[:home]})"
  text += "\n\nUpdate it in a terminal:\n\n```\n#{command(package)}\n```" if package[:outdated]
  tell(show: "page", title: package[:name], text: text, facts: facts)
end

packages = {}
while (line = $stdin.gets)
  event = JSON.parse(line)
  if packages.empty?
    # Homebrew can take longer than the five seconds an answer has. The list then takes this page's place.
    tell(show: "page", id: "packages", title: "homebrew", text: "Reading what is installed…") if event["on"] == "open"
    packages = installed || {}
    if packages.empty?
      tell(show: "page", id: "packages", title: "homebrew", text: "Homebrew listed nothing. Is it installed? [brew.sh](https://brew.sh) says how.")
      next
    end
  end
  case event["on"]
  when "open" then show_list(packages)
  when "pick"
    package = packages[event["id"]]
    case event["action"]
    when "read" then show_page(package)
    when "home" then tell(do: "open", link: package[:home])
    when "copy" then tell(do: "copy", text: command(package))
    end
  end
end
