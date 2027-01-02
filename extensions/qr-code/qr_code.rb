require "base64"
require "open3"
require "securerandom"
require "uri"

class QRCode
  class Error < StandardError; end

  def self.web_host(text)
    return unless text.ascii_only?
    return if text.match?(/[\x00-\x20\x60\x7f\\<>"^|{}]|%(?!\h{2})/)

    # URI.parse drops an empty username or port.
    authority = text[%r{\Ahttps?://([^/?#]+)}i, 1]
    return if !authority || authority.include?("@") || authority.end_with?(":")

    uri = URI.parse(text)
    return unless uri.is_a?(URI::HTTP) && uri.host && uri.port.between?(1, 65_535)

    host = uri.host.downcase
    return host if host.start_with?("[") && host.include?(":")
    return if host.size > 253

    labels = host.split(".", -1)
    return unless labels.all? { |label| label.match?(/\A[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\z/) }

    # Browsers can interpret shortened, octal or hexadecimal hosts as different addresses.
    if labels.last.match?(/\A(?:\d+|0x\h*)\z/)
      return unless labels.size == 4 && labels.all? { |part| part.to_i.to_s == part && part.to_i <= 255 }
    end
    host
  rescue URI::Error
    nil
  end

  def initialize(folder)
    @folder = folder unless folder.to_s.empty?
  end

  def create(text)
    raise Error, "Enter a link or text." unless text.is_a?(String) && !text.strip.empty?
    raise Error, "Use at most 512 bytes." if text.bytesize > 512
    raise Error, "Reopen QR Code to get a data folder." unless @folder

    encoded, _, status = Open3.capture3("/usr/bin/osascript", "-l", "JavaScript", File.join(__dir__, "generate.js"), stdin_data: text)
    raise Error, "macOS could not draw this code. Try a shorter message." unless status.success?

    png = Base64.strict_decode64(encoded.strip)
    unless png.start_with?("\x89PNG\r\n\x1a\n".b) && png.bytesize < 2_000_000
      raise Error, "macOS returned an unreadable picture."
    end

    name = "qr-#{SecureRandom.hex(12)}.png"
    File.open(File.join(@folder, name), File::WRONLY | File::CREAT | File::EXCL, 0600) { |file| file.write(png) }
    name
  rescue SystemCallError, ArgumentError
    raise Error, "Check access to the extension data folder and try again."
  end

  def clear
    return unless @folder

    Dir.children(@folder).each do |name|
      next unless name.match?(/\Aqr-[a-f0-9]{24}\.png\z/)

      File.unlink(File.join(@folder, name))
    end
  rescue SystemCallError
    raise Error, "Could not remove a previous code. Check the extension data folder."
  end
end
