require "json"
require "strscan"

# Copy tokens, not decoded values: duplicate keys, escapes and numbers must survive.
class Formatter
  class Invalid < StandardError; end

  attr_reader :first_repeat, :repeat_count

  STRING = %r{
    " (?:
      [^"\\\x00-\x1f]
      | \\ ["\\/bfnrt]
      | \\u (?: [dD][89aAbB]\h{2} \\u[dD][c-fC-F]\h{2} | (?![dD][89a-fA-F])\h{4} )
    )* "
  }x
  NUMBER = /-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/

  def initialize(text)
    raise Invalid, "enter a JSON value" unless text.is_a?(String) && !text.empty?
    raise Invalid, "use at most 4,000 bytes" if text.bytesize > 4000
    raise Invalid, "use UTF-8 text" unless text.valid_encoding?

    @input = StringScanner.new(text)
    @pretty = +""
    @minified = +""
    @line = 1
    @repeat_count = 0
  end

  def format
    space
    value(0)
    expected("end of input") unless @input.eos?
    { "pretty" => @pretty, "minified" => @minified }
  end

  private

  def expected(what)
    raise Invalid, "invalid JSON at byte #{@input.pos + 1}: expected #{what}"
  end

  def space
    @input.skip(/[ \t\r\n]+/)
  end

  def take(pattern)
    token = @input.scan(pattern)
    return false unless token

    @pretty << token
    @minified << token
    space
    token
  end

  def indent(depth)
    @pretty << "\n" << "  " * depth
    @line += 1
  end

  def value(depth)
    if take(/\{/)
      container(depth, "}")
    elsif take(/\[/)
      container(depth, "]")
    elsif !take(STRING) && !take(NUMBER) && !take(/true|false|null/)
      expected("a value")
    end
  end

  def container(depth, delimiter)
    raise Invalid, "use at most 64 levels of nesting" if depth >= 64
    closing = delimiter == "}" ? /\}/ : /\]/
    return if take(closing)

    seen = {} if delimiter == "}"
    loop do
      indent(depth + 1)
      if seen
        token = take(STRING) || expected("a quoted key")
        key = JSON.parse(token)
        if seen.key?(key)
          @first_repeat ||= [key, seen[key], @line]
          @repeat_count += 1
        else
          seen[key] = @line
        end
        expected(":") unless take(/:/)
        @pretty << " "
      end
      value(depth + 1)
      break unless take(/,/)
    end
    indent(depth)
    expected(", or #{delimiter}") unless take(closing)
  end
end
