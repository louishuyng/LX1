require "open3"

module Worktrees
  class Error < StandardError; end

  def self.parse(data)
    raise Error, "Git returned an incomplete list." unless data.end_with?("\0\0")

    data.split("\0\0").map do |block|
      fields = block.split("\0")
      path = fields.shift.to_s
      unless path.start_with?("worktree /") && path.valid_encoding?
        raise Error, "Git returned an unreadable path."
      end

      path = path.delete_prefix("worktree ")
      branch = fields.find { |s| s.start_with?("branch refs/heads/") }
      head = fields.find { |s| s.start_with?("HEAD ") }
      title = if branch
                branch.delete_prefix("branch refs/heads/").scrub
              elsif fields.include?("bare")
                "Bare repository"
              else
                "Detached #{head.to_s.delete_prefix("HEAD ")[0, 8]}".strip
              end
      flag = %w[prunable locked].find { |key| fields.any? { |f| f.partition(" ").first == key } }
      { path: path, title: title, tag: flag.to_s }
    end
  end

  def self.icon(tag)
    case tag
    when "locked" then "lock"
    when "prunable" then "folder"
    else "branch"
    end
  end

  def self.list(folder)
    unless folder.is_a?(String) && folder.start_with?("/", "~/") && !folder.include?("\0")
      raise Error, "Enter a repository path starting with / or ~/."
    end

    root = File.realpath(File.expand_path(folder))
    marker = File.join(root, ".git")
    unless !File.symlink?(marker) && (File.directory?(marker) || File.file?(marker))
      raise Error, "Choose the folder that contains .git."
    end

    # Suppress inherited repository overrides and never discover a parent repository.
    env = { "HOME" => ENV["HOME"], "PATH" => "/usr/bin:/bin", "GIT_CEILING_DIRECTORIES" => File.dirname(root),
            "GIT_CONFIG_NOSYSTEM" => "1", "GIT_CONFIG_GLOBAL" => "/dev/null", "GIT_OPTIONAL_LOCKS" => "0" }
    output, _, status = Open3.capture3(env, "/usr/bin/git", "-C", root, "worktree", "list", "--porcelain", "-z",
                                       unsetenv_others: true)
    raise Error, "Git could not read this repository. Check Git and the folder permissions." unless status.success?
    raise Error, "No worktrees were listed. Choose a repository root." if output.empty?

    parse(output.force_encoding("UTF-8"))
  rescue SystemCallError, ArgumentError
    raise Error, "Check the repository path and make sure Git is installed."
  end
end
