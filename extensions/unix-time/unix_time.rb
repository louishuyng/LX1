require "time"

module UnixTime
  FORMATS = ["seconds", "milliseconds", "ISO 8601"].freeze
  ISO = /\A(\d{4})-(\d{2})-(\d{2})T
         (?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d{1,3})?
         (?:Z|[+-](?:(?:0\d|1[0-3]):[0-5]\d|14:00))\z/x

  def self.milliseconds(format, text)
    raise ArgumentError, "choose a timestamp format" unless FORMATS.include?(format)
    raise ArgumentError, "enter a timestamp" unless text.is_a?(String)

    case format
    when "seconds"
      unless /\A[+-]?\d{1,12}(?:\.\d{1,3})?\z/.match?(text)
        raise ArgumentError, "enter seconds with up to three decimal places"
      end
      (Rational(text) * 1000).to_i
    when "milliseconds"
      raise ArgumentError, "enter whole milliseconds" unless /\A[+-]?\d{1,15}\z/.match?(text)

      text.to_i
    when "ISO 8601"
      date = ISO.match(text)
      # Time.iso8601 alone rolls impossible dates into the next month.
      unless date && date[1] != "0000" && Date.valid_date?(*date.captures.map(&:to_i), Date::GREGORIAN)
        raise ArgumentError, "use a date like 2026-03-18T09:30:00.123+07:00 or end it with Z"
      end
      (Time.iso8601(text).to_r * 1000).to_i
    end
  end

  def self.convert(format, text)
    ms = milliseconds(format, text)
    utc = Time.at(Rational(ms, 1000)).utc
    local = utc.getlocal
    unless (1..9999).cover?(utc.year) && (1..9999).cover?(local.year)
      raise ArgumentError, "use a date from year 0001 to 9999 in UTC and local time"
    end

    whole, fraction = ms.abs.divmod(1000)
    seconds = (ms.negative? ? "-" : "") + whole.to_s
    seconds += ".%03d" % fraction unless fraction.zero?
    precision = fraction.zero? ? 0 : 3
    # Historical local offsets can include seconds.
    offset = local.utc_offset % 60 == 0 ? "%:z" : "%::z"
    {
      "utc" => utc.iso8601(precision),
      "local" => local.strftime("%FT%T" + (precision.zero? ? "" : ".%L") + offset),
      "seconds" => seconds,
      "milliseconds" => ms.to_s
    }
  end
end
