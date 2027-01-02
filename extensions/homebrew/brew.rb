require "json"
require "uri"

module Brew
  class Failure < StandardError; end

  ENVIRONMENT = { "HOMEBREW_NO_AUTO_UPDATE" => "1", "HOMEBREW_NO_ANALYTICS" => "1" }.freeze

  # Keep brew in LX1's process group. Reap it on refresh, timeout or EOF too.
  def self.run(*args)
    IO.popen(ENVIRONMENT, ["brew", *args], "r", in: File::NULL, err: File::NULL) do |pipe|
      output = +""
      deadline = Process.clock_gettime(Process::CLOCK_MONOTONIC) + 30
      inputs = block_given? ? [$stdin, pipe] : [pipe]
      loop do
        remaining = deadline - Process.clock_gettime(Process::CLOCK_MONOTONIC)
        raise Failure if remaining <= 0
        ready = IO.select(inputs, nil, nil, remaining)
        raise Failure unless ready

        if ready.first.include?($stdin)
          yield $stdin.gets
          next
        end
        chunk = pipe.read_nonblock(65_536, exception: false)
        break unless chunk
        output << chunk unless chunk == :wait_readable
      end
      pipe.close
      raise Failure unless $?.success? && output.force_encoding("UTF-8").valid_encoding?
      output
    ensure
      unless pipe.closed?
        begin
          Process.kill("KILL", pipe.pid)
        rescue Errno::ESRCH
          # The child exited as the request was cancelled.
        end
      end
    end
  end

  def self.inventory(kind)
    run("list", "--#{kind}").each_line.each_with_object({}) do |line, packages|
      token = line.strip
      next if token.empty?
      # The token may be pasted into a terminal as part of the upgrade command.
      raise Failure unless token.match?(/\A[a-zA-Z0-9][a-zA-Z0-9+_.@-]{0,199}\z/)

      id = "#{kind} #{token}"
      packages[id] = { id: id, name: token, token: token, kind: kind }
    end
  end

  def self.installed
    casks = Thread.new do
      Thread.current.report_on_exception = false
      inventory("cask")
    end
    begin
      formulae = inventory("formula")
    ensure
      casks.join
    end
    formulae.merge(casks.value)
  end

  def self.website(value)
    return unless value.is_a?(String)
    url = URI.parse(value)
    value if url.is_a?(URI::HTTP) && url.host && !url.userinfo
  rescue URI::InvalidURIError
    nil
  end

  def self.details(packages, text)
    data = JSON.parse(text)
    raise Failure unless data.is_a?(Hash) && data["formulae"].is_a?(Array) && data["casks"].is_a?(Array)

    result = {}
    %w[formulae casks].each do |key|
      data[key].each do |entry|
        next unless entry.is_a?(Hash)
        formula = key == "formulae"
        id = formula ? "formula #{entry["name"]}" : "cask #{entry["token"]}"
        package = packages[id]
        next unless package
        installed = entry["installed"]
        if formula
          next unless installed.is_a?(Array) && !installed.empty? && installed.all? { |i| i.is_a?(Hash) }
          flags = installed.map { |i| i["installed_on_request"] }
          version = installed.last["version"]
          latest = entry["versions"].is_a?(Hash) ? entry["versions"]["stable"] : nil
        else
          flags = [entry["installed_on_request"]]
          version = installed
          latest = entry["version"]
        end
        next unless version.is_a?(String) && !version.empty?
        name = entry["name"].first if !formula && entry["name"].is_a?(Array)
        requested = flags.include?(true) ? true : (false if flags.all?(false))
        result[id] = package.merge(
          requested: requested,
          name: name.is_a?(String) && !name.empty? ? name.gsub(/\s+/, " ")[0, 80] : package[:token],
          about: entry["desc"].to_s.gsub(/\s+/, " ")[0, 120],
          home: website(entry["homepage"]), installed: version[0, 80], latest: latest.to_s[0, 80],
          outdated: entry["outdated"] == true
        )
      end
    end
    result
  rescue JSON::ParserError
    raise Failure
  end

  def self.upgrade(package)
    "brew upgrade --#{package[:kind]} #{package[:token]}" if package[:outdated]
  end
end
