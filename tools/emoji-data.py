#!/usr/bin/env python3
"""Write the bundled TSV: python3 tools/emoji-data.py > app/emoji.tsv."""
import hashlib
import re
import sys
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

UNICODE = "18.0.0"
CLDR = "49"
UCD = f"https://www.unicode.org/Public/{UNICODE}"
COMMON = f"https://raw.githubusercontent.com/unicode-org/cldr/release-{CLDR}/common"
INPUTS = {
    "annotations-en.xml": (f"{COMMON}/annotations/en.xml", "14d0e9bb5003c085250df4ac7bd7ba1e26d92e74174d7a3a2f42dc16e07fb155"),
    "annotations-vi.xml": (f"{COMMON}/annotations/vi.xml", "3fffc2f2e662330cb965e5be13b8224e417822ad0b20ae0b8f205f098a212cb0"),
    "annotationsDerived-en.xml": (f"{COMMON}/annotationsDerived/en.xml", "a4a6c1a4c341d94179cb116623c5f44c47400a5bc55da483423ef7430ecf622e"),
    "annotationsDerived-vi.xml": (f"{COMMON}/annotationsDerived/vi.xml", "bc0dd605678bee7f8b0af81f30f41c27a51de02b894b39d9f7379233c3ede274"),
    "emoji-data.txt": (f"{UCD}/ucd/emoji/emoji-data.txt", "80d00f8e616a0ef27fd6b8de3b758c06383b5d917e2977709578e68baf733bf1"),
    "emoji-test.txt": (f"{UCD}/emoji/emoji-test.txt", "8f3735cda1f92a779d78af67cf86066bb1f07143dc22f2ac29394d9bc57ab21a"),
}
GROUPS = dict(zip(
    ("Smileys & Emotion", "People & Body", "Animals & Nature", "Food & Drink",
     "Travel & Places", "Activities", "Objects", "Symbols", "Flags"),
    ("smileys", "people", "animals", "food", "travel", "activities", "objects", "signs", "flags"),
))
CODES = dict(zip("$ £ ¥ € ₫ ₩ ฿ ₹ ₱ ₺ ₴ ₪ ₦ ₸ ៛ ₭ ₮ ₿".split(),
                 "usd gbp jpy,cny eur vnd krw thb inr php try uah ils ngn kzt khr lak mnt btc".split()))


def fetch(name):
    url, checksum = INPUTS[name]
    if len(sys.argv) == 2:
        data = (Path(sys.argv[1]) / name).read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != checksum:
        raise ValueError(f"checksum mismatch: {name}")
    return data


def annotations(lang):
    names, words = {}, {}
    for section in ["annotationsDerived", "annotations"]:
        for node in ET.fromstring(fetch(f"{section}-{lang}.xml")).findall(".//annotation"):
            value = (node.text or "").strip()
            if not value or value in {"↑↑↑", "∅∅∅"} or "alt" in node.attrib:
                continue
            glyph = node.attrib["cp"].replace("\ufe0f", "")
            if node.get("type") == "tts":
                names[glyph] = value
            else:
                words[glyph] = [word.strip() for word in value.split("|")]
    return names, words


def emoji_records():
    group = ""
    for line in fetch("emoji-test.txt").decode().splitlines():
        if line.startswith("# group: "):
            group = line[len("# group: "):]
        match = re.fullmatch(r"([0-9A-F ]+?)\s*; fully-qualified\s*# \S+ E([\d.]+) (.+)", line)
        if match and group in GROUPS:
            codes, version, name = match.groups()
            yield "".join(chr(int(code, 16)) for code in codes.split()), GROUPS[group], version, name


def tone_bases():
    for match in re.finditer(r"^([0-9A-F]+)(?:\.\.([0-9A-F]+))?\s*; Emoji_Modifier_Base\b",
                             fetch("emoji-data.txt").decode(), re.M):
        yield from range(int(match[1], 16), int(match[2] or match[1], 16) + 1)


def symbol_group(glyph):
    n = ord(glyph)
    cat = unicodedata.category(glyph)
    if cat == "Sc" or glyph == "﷼":
        return "currency"
    if 0x2190 <= n < 0x2200:
        return "arrows"
    if 0x25a0 <= n < 0x2600:
        return "shapes"
    if cat == "Sm" or 0x2200 <= n < 0x2300:
        return "maths"
    return "marks"


def main():
    en, en_words = annotations("en")
    vi, vi_words = annotations("vi")
    rows = list(emoji_records())
    valid = {glyph for glyph, _, _, _ in rows}
    bases = set(tone_bases())

    def emit(glyph, group, version, name):
        key = glyph.replace("\ufe0f", "")
        english = en.get(key, name)
        vietnamese = vi.get(key, english)
        toned = re.sub(r"(.)\ufe0f?", lambda m: m[1] + "\U0001f3fb" if ord(m[1]) in bases else m[0], glyph)
        tone = "1" if toned != glyph and toned in valid else ""
        more = ([CODES[key]] if key in CODES else []) + en_words.get(key, [])
        fields = [glyph, group, tone, english, ",".join(dict.fromkeys(w for w in more if w != english)),
                  vietnamese, ",".join(dict.fromkeys(w for w in vi_words.get(key, []) if w != vietnamese)), version]
        print("\t".join(fields))

    seen = {glyph.replace("\ufe0f", "") for glyph, _, _, _ in rows}
    for glyph, group, version, name in rows:
        if not any(0x1f3fb <= ord(ch) <= 0x1f3ff for ch in glyph):
            emit(glyph, group, version, name)
    symbols = defaultdict(list)
    for key in sorted(en.keys() & vi.keys() - seen):
        if len(key) == 1 and ord(key) < 0x1f000:
            symbols[symbol_group(key)].append(key)
    for group in ["arrows", "maths", "currency", "shapes", "marks"]:
        for glyph in symbols[group]:
            emit(glyph, group, "0.0", en[glyph])


if __name__ == "__main__":
    main()
