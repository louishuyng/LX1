"""Reads the Markdown that our docs use and writes HTML. Anything else stops the build with file and line.
A text by a stranger, such as an extension's README, is read `loose`: what is not understood stays plain text."""
import html
import json
import re

LANGUAGES = {"": "Text", "text": "Files", "sh": "Shell", "bash": "Bash", "zsh": "Zsh", "fish": "Fish",
             "json": "JSON", "python": "Python", "ruby": "Ruby", "js": "JavaScript", "jsx": "JavaScript", "ts": "TypeScript",
             "tsx": "TypeScript", "blood": "Blood", "go": "Go", "rust": "Rust", "swift": "Swift",
             "java": "Java", "c": "C", "cpp": "C++", "cs": "C#", "kotlin": "Kotlin", "sql": "SQL"}
ALIASES = {"shell": "sh", "py": "python", "python3": "python", "javascript": "js", "typescript": "ts",
           "golang": "go", "rs": "rust", "c++": "cpp", "csharp": "cs", "c#": "cs", "kt": "kotlin"}
SHELLS = {"sh", "bash", "zsh", "fish"}
SCRIPTS = {"js", "jsx", "ts", "tsx"}
BRACES = {"blood", "go", "rust", "swift", "java", "c", "cpp", "cs", "kotlin"}
KEYWORDS = {
    "common": "if else for in while return break continue try import as async await class yield match case",
    "python": "from finally def with except raise pass elif lambda and or not is assert",
    "ruby": "require do end when then elsif def unless begin rescue ensure module",
    "shell": "if then else elif fi for in do done while case esac function return export local end set",
    "braces": "const let var function fn func mut pub struct enum type interface export switch default new public private static catch throw extends guard impl use package namespace defer",
    "sql": "select from where join on insert into values update delete set order group by limit as and or not is in create table distinct left inner desc asc",
}
TYPES = {
    "common": "int float str bool String Int Bool Double Float u8 u32 u64 i32 i64 f32 f64",
    "python": "dict list",
    "braces": "number string boolean void char double long any unknown",
    "sql": "int text varchar",
}
ITEM = re.compile(r"([-*]|\d+\.) +(?=\S)")
BLOCK = re.compile(r"```|#{1,6} |\||> ?|[-*] |\d+\. |:::")
CALL_NEXT = re.compile(r"[ \t]*\(")


class Stop(Exception):
    pass


def esc(text):
    return html.escape(text, quote=True)


def plain(text):
    """The words of a heading, without marks."""
    text = re.sub(r"</?(kbd|sub)>", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[`*]", "", text).strip()


def slug(text):
    """The anchor that GitHub gives a heading, so that a link works in both places."""
    return re.sub(r"[^\w\- ]", "", plain(text).lower()).replace(" ", "-")


def headings(lines):
    """[(index, level, words, anchor)] of a file, without looking into code."""
    found, seen, fenced = [], {}, False
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        m = None if fenced else re.match(r"(#{1,6}) +(.+?) *$", line)
        if m:
            name = slug(m[2])
            seen[name] = seen.get(name, -1) + 1
            found.append((i, len(m[1]), plain(m[2]), name if not seen[name] else "%s-%d" % (name, seen[name])))
    return found


def paint(code, lang):
    """Add token spans to escaped code without changing the clipboard text."""
    if lang not in LANGUAGES or lang in ("", "text"):
        return esc(code)
    strings = r'"(?:\\[^\n]|[^"\\\n])*"?'
    if lang != "json":
        strings += r"|'(?:\\[^\n]|[^'\\\n])*'?"
    if lang in SCRIPTS:
        strings += r'|\x60(?:\\[\s\S]|[^\x60\\])*\x60?'
    comments = (r"\#[^\n]*" if lang in SHELLS | {"python", "ruby"} else r"--[^\n]*|/\*[\s\S]*?(?:\*/|\Z)" if lang == "sql"
                else r"//[^\n]*|/\*[\s\S]*?(?:\*/|\Z)" if lang in BRACES | SCRIPTS else r"(?!)")
    family = ("shell" if lang in SHELLS else "braces" if lang in BRACES | SCRIPTS else lang)
    common = family not in ("shell", "sql", "json")
    keywords = set(KEYWORDS.get(family, "").split())
    types = set(TYPES.get(family, "").split())
    if common:
        keywords.update(KEYWORDS["common"].split())
        types.update(TYPES["common"].split())
    if lang in SCRIPTS:
        keywords.update(("from", "finally"))
    values = {"true", "false", "null"}
    values.update({"True", "False", "None"} if lang == "python" else {"undefined", "nil"} if common else set())
    out, at = [], 0
    pattern = r"(?P<string>%s)|(?P<comment>%s)|(?P<number>[0-9][\w$]*(?:\.[0-9]+)?)|(?P<word>[\w$]+)" % (strings, comments)
    for m in re.finditer(pattern, code):
        out.append(esc(code[at:m.start()]))
        at, value, tone = m.end(), m[0], m.lastgroup
        if tone == "word":
            word = value.lower() if lang == "sql" else value
            tone = ("keyword" if word in keywords else "number" if word in values else
                    "type" if word in types else "call" if family not in ("shell", "json") and CALL_NEXT.match(code, at) else
                    "type" if common and "A" <= value[0] <= "Z" else "")
        words = esc(value)
        out.append('<span class="syntax-%s">%s</span>' % (tone, words) if tone else words)
    return "".join(out) + esc(code[at:])


def code_block(code, lang, line=None):
    """One code block for docs, release notes, and samples from extensions."""
    lang = ALIASES.get(lang.lower(), lang.lower())
    copy_line = ' data-line="%s"' % esc(line) if line is not None else ""
    return ('<div class="code"><div class="cap"><span class="file">%s</span><button type="button" class="wrap" '
            'aria-pressed="false" hidden>Wrap</button><button type="button" class="copy"%s>%s</button></div>'
            '<pre><code>%s</code></pre></div>') % (LANGUAGES.get(lang, "Text"), copy_line,
                                                "Copy line" if copy_line else "Copy", paint(code, lang))


class Reader:
    """One text on one page. `link(address, line, words)` gives the HTML of a link and `picture(...)` that of a picture."""

    def __init__(self, file, link, picture=None, screen=None, ways=None, loose=False, shift=0, still=False, names=None):
        self.file, self.link, self.picture, self.screen, self.ways = file, link, picture, screen, ways
        self.loose, self.shift, self.still = loose, shift, still
        self.names = names or {}  # line number: the anchor of the heading there
        self.heads = []

    def stop(self, line, why):
        raise Stop("%s:%d: %s" % (self.file, line, why))

    # ---- Blocks. A line is (its number in the file, its text).
    def read(self, lines, sections=False):
        out, i = [], 0
        in_section = False
        while i < len(lines):
            n, s = lines[i]
            if not s.strip():
                i += 1
            elif s.startswith("```"):
                i = self.code(lines, i, out)
            elif s.startswith("#") and re.match(r"#{1,6} ", s):
                if sections and len(s.split(" ", 1)[0]) + self.shift == 2:
                    if in_section:
                        out.append("</section>")
                    out.append("<section>")
                    in_section = True
                out.append(self.heading(n, s))
                i += 1
            elif s.startswith("|"):
                i = self.table(lines, i, out)
            elif s.startswith(">"):
                i = self.quote(lines, i, out)
            elif ITEM.match(s):
                i = self.items(lines, i, out)
            elif self.picture and self.alone(s):
                address, words, caption = self.alone(s).group(2, 1, 3)
                out.append('<figure class="pic">%s%s</figure>' % (
                    self.picture(address, n, words), "<figcaption>%s</figcaption>" % self.inline(caption, n) if caption else ""))
                i += 1
            elif s.startswith(":::") and self.ways:
                out.append(self.ways(s[3:].split(), n))
                i += 1
            elif self.loose:
                i = self.paragraph(lines, i, out)
            elif s[0] in " \t":
                self.stop(n, "text that starts with a space belongs to nothing above it")
            elif re.match(r"(-{3,}|={3,}|\*{3,}|_{3,}) *$", s):
                self.stop(n, "a line of %s is not used in our docs" % s[:3])
            elif s.startswith("<") and not re.match(r"<(kbd|sub)>", s):
                self.stop(n, "raw HTML is not used in our docs, apart from <kbd> and <sub>")
            else:
                i = self.paragraph(lines, i, out)
        if in_section:
            out.append("</section>")
        return "\n".join(out)

    def paragraph(self, lines, i, out):
        n, text = lines[i][0], [lines[i][1].strip()]
        i += 1
        while i < len(lines) and lines[i][1].strip() and not BLOCK.match(lines[i][1]) and not self.alone(lines[i][1]):
            text.append(lines[i][1].strip())
            i += 1
        out.append("<p>%s</p>" % self.inline(" ".join(text), n))
        return i

    def heading(self, n, s):
        mark, words = s.split(" ", 1)
        level = len(mark) + self.shift
        inner = self.inline(words.strip(), n)
        if self.still:
            return "<h4>%s</h4>" % inner
        if not 2 <= level <= 6:
            if not self.loose:
                self.stop(n, "a heading of this size does not fit here")
            level = min(6, max(2, level))
        if self.loose:
            return "<h%d>%s</h%d>" % (level, inner, level)
        name = self.names.get(n) or slug(words)
        self.heads.append((level, name, plain(words)))
        return '<h%d id="%s" tabindex="-1">%s<a class="anchor" href="#%s" aria-label="Link to this heading">#</a></h%d>' % (
            level, name, inner, name, level)

    def code(self, lines, i, out):
        n, lang = lines[i][0], lines[i][1][3:].strip().lower()
        lang = ALIASES.get(lang, lang)
        body, i = [], i + 1
        while i < len(lines) and not lines[i][1].startswith("```"):
            body.append(lines[i][1])
            i += 1
        if i == len(lines) and not self.loose:
            self.stop(n, "this code has no end")
        code = "\n".join(body)
        if lang not in LANGUAGES:
            if not self.loose:
                self.stop(n, "code in “%s”: known are %s" % (lang, ", ".join(k for k in LANGUAGES if k)))
            lang = ""
        line = None
        if lang == "json" and not self.loose:
            value = self.json(code, n)
            if isinstance(value, dict) and ("show" in value or "on" in value):
                # The extension protocol reads one object per line, even for nested screens.
                line = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
                if self.screen and "show" in value:
                    out.append('<figure class="shot">%s<figcaption>Drawn from the JSON below.</figcaption></figure>' % self.screen(value))
            if "\n" not in code:
                code = json.dumps(value, ensure_ascii=False, indent=2)
        out.append(code_block(code, lang, line))
        return i + 1

    def json(self, code, n):
        """Every JSON example in our docs has to be valid."""
        try:
            return json.loads(code)
        except ValueError as e:
            self.stop(n, "this JSON is wrong: %s" % e)

    def table(self, lines, i, out):
        rows = []
        while i < len(lines) and lines[i][1].startswith("|"):
            n, s = lines[i]
            cells = re.split(r"(?<!\\)\|", s.strip().strip("|") if self.loose else s.strip()[1:-1])
            rows.append((n, [c.strip().replace("\\|", "|") for c in cells]))
            i += 1
        n, head = rows[0]
        good = len(rows) > 2 and all(re.match(r":?-+:?$", c) for c in rows[1][1]) and all(len(r) == len(head) for _, r in rows)
        if not good:
            if not self.loose:
                self.stop(next((k for k, r in rows if len(r) != len(head)), n), "this table needs a line of dashes and the same number of cells in each row")
            out.append("<p>%s</p>" % "<br>".join(self.inline(" | ".join(r), k) for k, r in rows))
            return i
        o = ['<table role="table" class="%s"><thead role="rowgroup"><tr role="row">' % ("fields" if len(head) > 2 else "two")]
        o += ['<th role="columnheader" scope="col">%s</th>' % self.inline(c, n) for c in head]
        o.append('</tr></thead><tbody role="rowgroup">')
        for n, row in rows[2:]:
            o.append('<tr role="row"><th role="rowheader" scope="row">%s</th>' % self.inline(row[0], n))
            for name, c in zip(head[1:], row[1:]):
                o.append('<td role="cell" data-of="%s"%s><div>%s</div></td>' % (
                    esc(plain(name)), "" if c else ' class="nil"', self.inline(c, n) or "none"))
            o.append("</tr>")
        out.append("".join(o) + "</tbody></table>")
        return i

    def quote(self, lines, i, out):
        inner, start = [], lines[i][0]
        while i < len(lines) and lines[i][1].startswith(">"):
            inner.append((lines[i][0], re.sub(r"^> ?", "", lines[i][1])))
            i += 1
        kind = re.match(r"\[!(\w+)\] *$", inner[0][1])
        if not kind:
            out.append("<blockquote>%s</blockquote>" % self.read(inner))
            return i
        name = {"NOTE": "note", "TIP": "tip", "WARNING": "careful"}.get(kind[1])
        if not name:
            if not self.loose:
                self.stop(start, "[!%s]: known are [!NOTE], [!TIP] and [!WARNING]" % kind[1])
            name = "note"
        label = "Warning" if name == "careful" else name.title()
        out.append('<aside class="%s"><b>%s</b>%s</aside>' % (name, label, self.read(inner[1:])))
        return i

    def items(self, lines, i, out):
        tag = "ul" if lines[i][1][0] in "-*" else "ol"
        first = re.match(r"\d+", lines[i][1])
        o = ["<ol start=\"%s\">" % first[0] if first and first[0] != "1" else "<%s>" % tag]
        while i < len(lines):
            m = ITEM.match(lines[i][1])
            if not m or ("ul" if m[1] in "-*" else "ol") != tag:
                break
            wide, inner = len(m[0]), [(lines[i][0], lines[i][1][len(m[0]):])]
            i += 1
            while i < len(lines):
                n, s = lines[i]
                if not s.strip():
                    after = next((t for _, t in lines[i:] if t.strip()), "")
                    if not after.startswith(" " * wide):
                        break
                    inner.append((n, ""))
                elif s.startswith(" " * wide):
                    inner.append((n, s[wide:]))
                elif ITEM.match(s) or BLOCK.match(s):
                    break
                elif self.loose:
                    inner.append((n, s.strip()))
                else:
                    self.stop(n, "start this line with %d spaces, so that it belongs to the item above" % wide)
                i += 1
            one = not any(BLOCK.match(s) or not s.strip() for _, s in inner[1:]) and not any(self.alone(s) for _, s in inner)
            text = " ".join(s.strip() for _, s in inner)
            o.append("<li>%s</li>" % (self.inline(text, inner[0][0]) if one else self.read(inner)))
            while i < len(lines) and not lines[i][1].strip() and ITEM.match(next((t for _, t in lines[i:] if t.strip()), "")):
                i += 1
        out.append("".join(o) + "</%s>" % tag)
        return i

    # ---- Inside a line
    TOKEN = re.compile(r"\\(?P<esc>[\\`*_\[\]<>|#~.!-])|(?P<tick>`+)|<(?P<tag>kbd|sub)>|(?P<html></?[A-Za-z!][^>]*>)|(?P<pic>!\[)"
                       r"|(?P<open>\[)|(?P<star>\*\*|\*)|(?P<bare>https?://[^\s<>)]+)|(?P<odd>~~|(?<!\w)__?(?=[^\s_][^_]*__?(?!\w)))"
                       r"|(?P<key>[⌃⌥⇧⌘]+[A-Z0-9,.⌫↵]|[↵⇥⌫])")
    LINK = re.compile(r"\[((?:[^\[\]`]|`[^`]*`|\[[^\]]*\])*)\]\(([^()\s]*(?:\([^()\s]*\)[^()\s]*)*)\)")
    PICTURE = re.compile("!" + LINK.pattern[:-2] + r'(?: +"([^"]*)")?\)')

    def alone(self, s):
        """A picture on a line of its own."""
        return not self.loose and self.PICTURE.fullmatch(s.strip())

    def inline(self, s, n):
        out, at = [], 0
        while True:
            m = self.TOKEN.search(s, at)
            if not m:
                return "".join(out) + self.words(s[at:])
            out.append(self.words(s[at:m.start()]))
            at = m.end()
            if m["esc"]:
                out.append(esc(m["esc"]))
            elif m["tick"]:
                end = s.find(m["tick"], at)
                if end < 0:
                    out.append(self.unknown(n, m[0], "this ` has no end"))
                else:
                    out.append("<code>%s</code>" % esc(s[at:end].strip() if len(m["tick"]) > 1 else s[at:end]))
                    at = end + len(m["tick"])
            elif m["tag"]:
                close = "</%s>" % m["tag"]
                end = s.find(close, at)
                if end < 0:
                    out.append(self.unknown(n, m[0], "%s has no end" % m[0]))
                else:
                    inner = esc(s[at:end].replace("⇥", "Tab")) if m["tag"] == "kbd" else self.inline(s[at:end], n)
                    out.append("<kbd>%s</kbd>" % inner if m["tag"] == "kbd" else '<span class="small">%s</span>' % inner)
                    at = end + len(close)
            elif m["key"]:
                out.append("<kbd>%s</kbd>" % m["key"].replace("⇥", "Tab"))
            elif m["pic"]:
                hit = self.PICTURE.match(s, m.start())
                if not hit:
                    out.append(self.unknown(n, m[0], "write a picture as ![what it shows](file.webp \"The caption\")"))
                    continue
                at = hit.end()
                if hit[3] and not self.loose:
                    self.stop(n, "a picture with a caption stands on a line of its own")
                out.append(self.picture(hit[2], n, hit[1]) if self.picture else esc(hit[1]))
            elif m["open"]:
                hit = self.LINK.match(s, m.end() - 1)
                if not hit:
                    if s[at:at + 1] == "^" or re.match(r"\[[^\]]*\](\[|:)", s[m.start():]):
                        out.append(self.unknown(n, m[0], "write a link as [words](address)"))
                    else:
                        out.append(esc(m[0]))
                    continue
                at = hit.end()
                out.append("<u>%s</u>" % self.inline(hit[1], n) if self.still else self.link(hit[2], n, self.inline(hit[1], n)))
            elif m["star"]:
                end = self.close(s, at, m["star"])
                if end is None:
                    lonely = s[at:at + 1].isspace() or at == len(s)
                    out.append(esc(m[0]) if lonely else self.unknown(n, m[0], "this %s has no end" % m["star"]))
                else:
                    tag = "strong" if m["star"] == "**" else "em"
                    out.append("<%s>%s</%s>" % (tag, self.inline(s[at:end], n), tag))
                    at = end + len(m["star"])
            elif m["bare"]:
                out.append(self.unknown(n, m[0], "write a link as [words](address)"))
            elif m["html"]:
                out.append(self.unknown(n, m[0], "raw HTML is not used in our docs, apart from <kbd> and <sub>"))
            else:
                out.append(self.unknown(n, m[0], "“%s” is not used in our docs: write *this* or **this**" % m[0]))

    def unknown(self, n, text, why):
        if not self.loose:
            self.stop(n, why)
        return esc(text)

    @staticmethod
    def words(s):
        return esc(s.replace("'", "’"))

    @staticmethod
    def close(s, at, star):
        """Where the emphasis ends, not counting stars in code."""
        if s[at:at + 1].isspace():
            return None
        i = at
        while i < len(s):
            if s[i] == "`":
                end = s.find("`", i + 1)
                i = end + 1 if end > 0 else i + 1
            elif s[i] == "\\":
                i += 2
            elif star == "*" and s.startswith("**", i):
                i = s.find("**", i + 2) + 2
                if i == 1:
                    return None
            elif s.startswith(star, i) and i > at and not s[i - 1].isspace():
                return i
            else:
                i += 1
        return None
