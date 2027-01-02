require "minitest/autorun"
require "tmpdir"
require "json"
require_relative "worktrees"

class WorktreesTest < Minitest::Test
  def test_nul_fields
    rows = Worktrees.parse("worktree /a b\nc\0HEAD 0123456789\0detached\0locked for review\0\0" \
                         "worktree /b\0HEAD 123\0branch refs/heads/fix/test\0prunable gone\0\0" \
                         "worktree /c\0bare\0\0")
    assert_equal ["Detached 01234567", "fix/test", "Bare repository"], rows.map { |r| r[:title] }
    assert_equal ["locked", "prunable", ""], rows.map { |r| r[:tag] }
    assert_equal %w[lock folder branch], rows.map { |r| Worktrees.icon(r[:tag]) }
    assert_equal "/a b\nc", rows.first[:path]
    assert_raises(Worktrees::Error) { Worktrees.parse("worktree /broken\0") }
    assert_raises(Worktrees::Error) { Worktrees.list("--version") }
  end

  def test_path_previews
    script = <<~'RUBY'
      require "./worktrees"
      def Worktrees.list(_)
        [{ path: "/Users/rae/Code/atlas", title: "main", tag: "" },
         { path: "/Users/rae/Work/atlas-login", title: "fix/login", tag: "locked" }] +
          7.times.map { |n| { path: "/repo-#{n}", title: "branch-#{n}", tag: "" } }
      end
      load "main.rb"
    RUBY
    event = { on: "send", screen: "repository", values: { folder: "/example" } }
    out, err, status = Open3.capture3("/usr/bin/ruby", "-e", script, chdir: __dir__, stdin_data: event.to_json)
    assert status.success?, err
    list = JSON.parse(out)
    items = list.fetch("items")
    assert_equal 8, items.count { |item| item["page"]["parts"] }
    assert_equal "/repo-6", items.last["page"]["facts"].last["value"]
    assert_equal JSON.parse(File.read(File.join(__dir__, "shots/2.json"))), list.merge("items" => items.first(2))
    header, canvas = items[1]["page"]["parts"]
    assert_equal "Locked", header["parts"].last["text"]
    labels = canvas["shapes"].select { |s| s["kind"] == "text" }
    assert_equal ["/Users/rae", "Work", "atlas-login"], labels.map { |s| s["text"] }
    assert_equal "accent", labels.last["fill"]
  end

  def test_explicit_repository
    Dir.mktmpdir do |temp|
      root = File.realpath(temp)
      repo = File.join(root, "Thử $(exit) project")
      env = { "HOME" => root, "PATH" => "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM" => "1" }
      assert system(env, "/usr/bin/git", "init", "-q", "-b", "main", repo, unsetenv_others: true)
      subdir = File.join(repo, "subdir")
      Dir.mkdir(subdir)
      assert_raises(Worktrees::Error) { Worktrees.list(subdir) }
      before = Dir.glob(File.join(repo, ".git", "**", "*")).map { |f| [f, File.mtime(f)] }
      events = [{ on: "open" }, { on: "send", screen: "repository", values: { folder: "relative" }, n: 1 },
                { on: "send", screen: "repository", values: { folder: repo }, n: 2 },
                { on: "pick", screen: "trees", action: "copy", id: "0", n: 3 }]
      out, err, status = Open3.capture3(env, "/usr/bin/ruby", File.join(__dir__, "main.rb"),
                                        stdin_data: events.map(&:to_json).join("\n"))
      assert status.success?, err
      form, error, list, copy = out.lines.map { |l| JSON.parse(l) }
      assert_equal [1, 2, 3], [error, list, copy].map { |r| r.delete("n") }
      shots = (1..3).map { |i| JSON.parse(File.read(File.join(__dir__, "shots/#{i}.json"))) }
      assert_equal shots[0], form
      assert_equal shots[2], error
      assert_equal shots[1]["actions"], list["actions"]
      segments = list["items"].first["page"]["parts"].last["shapes"]
      assert_equal "…ử $(exit) project", segments.last["text"]
      assert_equal "main", list.fetch("items").first["title"]
      assert_equal repo, list["items"].first["page"]["facts"].last["value"]
      assert_equal({ "do" => "copy", "text" => repo }, copy)
      assert_equal before, Dir.glob(File.join(repo, ".git", "**", "*")).map { |f| [f, File.mtime(f)] }
    end
  end
end
