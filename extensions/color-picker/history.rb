require "json"
require "tempfile"
require_relative "color"

class History
  attr_reader :colors

  def initialize(folder)
    @file = File.join(folder, "history.json") unless folder.to_s.empty?
    @colors = read_colors
  end

  def add(hex)
    color = Color.new(hex)
    @colors = [color.hex, *@colors.reject { |value| value == color.hex }].first(6)
    write_colors
  end

  def clear
    previous = @colors
    @colors = []
    return true if write_colors

    @colors = previous
    false
  end

  private

  def read_colors
    return [] unless @file && File.file?(@file)

    values = JSON.parse(File.read(@file, 1024).to_s)
    return [] unless values.is_a?(Array)

    values.select { |v| v.is_a?(String) && v.ascii_only? && v.match?(/\A#[0-9a-fA-F]{6}\z/) }.map(&:upcase).uniq.first(6)
  rescue SystemCallError, JSON::ParserError
    []
  end

  def write_colors
    return false unless @file

    Tempfile.create("history", File.dirname(@file)) do |temp|
      temp.write(JSON.generate(@colors))
      temp.close
      File.rename(temp.path, @file)
    end
    true
  rescue SystemCallError, IOError
    false
  end
end
