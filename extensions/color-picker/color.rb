class Color
  attr_reader :hex

  def initialize(hex)
    raise ArgumentError, "Expected #RRGGBB" unless hex.is_a?(String) && hex.ascii_only? && hex.match?(/\A#[0-9a-fA-F]{6}\z/)

    @hex = hex.upcase.freeze
    @bytes = @hex[1..-1].scan(/../).map(&:hex)
    @rgb = @bytes.map { |value| value / 255.0 }
    @linear = @rgb.map { |c| c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055)**2.4 }
  end

  def channels
    @bytes.join(" ")
  end

  def formats
    { "hex" => hex, "rgb" => "rgb(#{channels})", "hsl" => hsl, "oklch" => oklch }
  end

  def contrast
    r, g, b = @linear
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    { "white" => 1.05 / (y + 0.05), "black" => (y + 0.05) / 0.05 }
  end

  private

  def hsl
    r, g, b = @rgb
    low, high = @rgb.minmax
    delta = high - low
    light = (high + low) / 2
    saturation = delta.zero? ? 0 : delta / (1 - (2 * light - 1).abs)
    hue = if delta.zero?
            0
          elsif high == r
            (g - b) / delta
          elsif high == g
            (b - r) / delta + 2
          else
            (r - g) / delta + 4
          end
    "hsl(#{degrees(hue * 60)} #{percent(saturation)} #{percent(light)})"
  end

  # Linear sRGB -> cone responses -> Oklab. Keep precision until the CSS string.
  def oklch
    r, g, b = @linear
    l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    light = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    b_lab = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    chroma = Math.hypot(a, b_lab).round(4)
    hue = chroma.zero? ? 0 : Math.atan2(b_lab, a) * 180 / Math::PI
    "oklch(#{percent(light)} #{number(chroma)} #{degrees(hue)})"
  end

  def degrees(value)
    number(value.round(1) % 360)
  end

  def percent(value)
    "#{number((value * 100).round(2))}%"
  end

  def number(value)
    value.to_s.delete_suffix(".0")
  end
end
