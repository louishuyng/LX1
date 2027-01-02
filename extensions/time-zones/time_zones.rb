require "date"

module TimeZones
  ZONES = {
    "UTC" => "UTC",
    "Ho Chi Minh City" => "Asia/Ho_Chi_Minh",
    "Singapore" => "Asia/Singapore",
    "Tokyo" => "Asia/Tokyo",
    "Sydney" => "Australia/Sydney",
    "Auckland" => "Pacific/Auckland",
    "Honolulu" => "Pacific/Honolulu",
    "Los Angeles" => "America/Los_Angeles",
    "Chicago" => "America/Chicago",
    "New York" => "America/New_York",
    "São Paulo" => "America/Sao_Paulo",
    "London" => "Europe/London",
    "Paris" => "Europe/Paris",
    "Berlin" => "Europe/Berlin",
    "Johannesburg" => "Africa/Johannesburg",
    "Dubai" => "Asia/Dubai",
    "Mumbai" => "Asia/Kolkata",
    "Kathmandu" => "Asia/Kathmandu"
  }.freeze

  class InvalidInput < ArgumentError
    attr_reader :field

    def initialize(field, message)
      @field = field
      super(message)
    end
  end

  def self.wall_time(date, time)
    unless date.is_a?(String) && /\A\d{4}-\d{2}-\d{2}\z/.match?(date)
      raise InvalidInput.new("date", "enter the date as YYYY-MM-DD")
    end
    year, month, day = date.split("-").map(&:to_i)
    unless year >= 1970 && Date.valid_date?(year, month, day)
      raise InvalidInput.new("date", "enter a valid date from 1970 onwards")
    end
    unless time.is_a?(String) && /\A(?:[01]\d|2[0-3]):[0-5]\d\z/.match?(time)
      raise InvalidInput.new("time", "enter a time from 00:00 to 23:59")
    end

    Time.utc(year, month, day, *time.split(":").map(&:to_i))
  end

  def self.resolve(wall)
    # Check both sides of a clock change. Time.local silently picks a side.
    offsets = [wall - 86400, wall, wall + 86400].map { |t| t.getlocal.utc_offset }.uniq
    matches = offsets.map { |offset| wall - offset }.select do |instant|
      instant + instant.getlocal.utc_offset == wall
    end
    if matches.empty?
      raise InvalidInput.new("time", "the clock skips this time; choose a time before or after the change")
    end
    if matches.size > 1
      choices = matches.sort.map { |t| t.strftime("%F %R") }.join(" or ")
      raise InvalidInput.new("time", "this time occurs twice; use UTC: #{choices}")
    end
    matches.first
  end

  def self.convert(source, date, time)
    previous = ENV["TZ"]
    raise InvalidInput.new("source", "choose a source city or UTC") unless ZONES.key?(source)

    wall = wall_time(date, time)
    ENV["TZ"] = ZONES.fetch(source)
    instant = resolve(wall)
    ZONES.reject { |city, _| city == source }.map do |city, zone|
      ENV["TZ"] = zone
      local = instant.getlocal
      raise InvalidInput.new("date", "choose an earlier date") if local.year > 9999

      { city: city, zone: zone, time: local.strftime("%F %R %:z"), hour: local.hour,
        minute: local.min, days: (local.to_date - wall.to_date).to_i }
    end
  ensure
    ENV["TZ"] = previous
  end
end
