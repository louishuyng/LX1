class InvalidText < StandardError; end

def convert(text)
  titles = {}
  each_conversion(text) { |id, title| titles[id] = title }
  titles
end

def each_conversion(text)
  raise InvalidText, "enter a word or number" unless text.is_a?(String)
  raise InvalidText, "use at most 4,000 bytes" if text.bytesize > 4000
  raise InvalidText, "use UTF-8 text" unless text.valid_encoding?

  # Keep combining marks with their base letter across both HTTP|Server and my|URL.
  spaced = text.gsub(/(\p{Lu}\p{M}*)(?=\p{Lu}\p{M}*\p{Ll})/, '\1 ')
               .gsub(/(\p{Ll}\p{M}*)(?=\p{Lu})/, '\1 ')
  # Retain the gap after each word so an existing separator can stay plain.
  source = spaced.scan(/((?:\p{L}\p{M}*)+|\p{Nd}+)([^\p{L}\p{Nd}]*)/)
  raise InvalidText, "enter a word or number" if source.empty?

  words = source.map { |word, _| word.downcase }
  capitals = words.map(&:capitalize)
  camel = [words.first] + capitals.drop(1)
  yield "camel", camel.join, source, camel, ""
  yield "pascal", capitals.join, source, capitals, ""
  yield "snake", words.join("_"), source, words, "_"
  yield "kebab", words.join("-"), source, words, "-"
end
