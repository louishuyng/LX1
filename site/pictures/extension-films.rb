# Runs an extension of this repository with invented data and prints its answers to the last event.
# ARGV: the id, the folder for a picture that it makes, then every event since it was opened.
require "json"
require "fileutils"
require "tmpdir"

id, pictures, *events = ARGV

# What `git worktree list --porcelain -z` would print. Git never runs, and no repository is read.
TREES = [
  ["worktree /Users/you/Code/kelp", "HEAD 4c1f09ab", "branch refs/heads/main"],
  ["worktree /Users/you/Work/kelp-fix", "HEAD 91be27d0", "branch refs/heads/fix/login"],
  ["worktree /Users/you/Work/kelp-map", "HEAD 07aa53ce", "branch refs/heads/offline-map", "locked"],
  ["worktree /Users/you/Work/kelp-2.4", "HEAD e8305b16", "detached"]
].map { |fields| fields.join("\0") + "\0\0" }.join

command = ["/usr/bin/ruby", "main.rb"]
if id == "git-worktrees"
  invented = "def Worktrees.list(_); parse(#{TREES.dump}); end"
  command = ["/usr/bin/ruby", "-r", "./worktrees", "-e", "#{invented}; load %q(main.rb)"]
end

Dir.mktmpdir do |data|
  IO.popen({ "LX1_DATA" => data, "TZ" => "Asia/Ho_Chi_Minh" }, command, "r+:UTF-8", chdir: "extensions/#{id}") do |app|
    events.each_with_index { |event, n| app.puts(JSON.generate(JSON.parse(event).merge(n: n))) }
    answer = app.each_line.find { |line| JSON.parse(line)["n"] == events.size - 1 }
    picture = JSON.parse(answer)["image"]
    # The program deletes its picture when it ends.
    FileUtils.cp(File.join(data, picture), pictures) if picture
    app.close_write
    more = app.each_line.select { |line| JSON.parse(line)["n"] == events.size - 1 }
    # The numbers are those of this run, not those of the app.
    [answer, *more].each { |line| puts JSON.generate(JSON.parse(line).reject { |key, _| key == "n" }) }
  end
end
