"""The picture marks in the app changelog, and the notes for a GitHub release."""
import re
import sys
from pathlib import Path

from markdown import Stop, headings

WIDTH = "280"
PICTURE_LIMIT = 3
WEB_ONLY = re.compile(r"<!-- (!\[[^\]]+\]\(docs/media/[^)\s]+(?: \"[^\"]*\")?\)) -->")
PICTURE = re.compile(r'<img src="(docs/media/[\w./-]+)" alt="([^"]+)"(?: title="([^"]+)")? width="(\d+)" ?/?>')
IMAGE = re.compile(r"!\[|<img\b", re.I)


def web_picture(line):
    """Give the docs reader the same Markdown picture for either mark."""
    text = line.strip()
    mark = WEB_ONLY.fullmatch(text)
    if mark:
        return line.replace(text, mark[1], 1)
    mark = PICTURE.fullmatch(text)
    if not mark:
        return line
    path, alt, title, _ = mark.groups()
    caption = f' "{title}"' if title else ""
    return line.replace(text, f"![{alt}]({path}{caption})", 1)


def release_notes(changelog, version, repo):
    """Keep the release text in order, then show at most three tagged pictures."""
    lines = changelog.splitlines()
    versions = [(i, name) for i, level, name, _ in headings(lines) if level == 2]
    release = next(((i, end) for (i, name), end in zip(versions, [i for i, _ in versions[1:]] + [len(lines)])
                    if name == version), None)
    if release is None:
        raise Stop(f"CHANGELOG.md: add release notes under ## {version}")
    start, end = release
    words, pictures = [], []
    base = f"https://raw.githubusercontent.com/{repo}/v{version}/"
    has_text = False
    fenced = False
    for n, line in enumerate(lines[start + 1:end], start + 2):
        def stop(why):
            raise Stop(f"CHANGELOG.md:{n} ({version}): {why}")

        text = line.strip()
        fence = text.startswith("```")
        if fence:
            fenced = not fenced
        if fenced or fence:
            words.append(line)
            continue
        if re.match(r"^[-+*](?:\s|$)", line):
            description = line[1:].strip()
            if not re.search(r"\w", description) or description.startswith("<!--") or IMAGE.search(description):
                stop("write a text description in the bullet and put the picture on its own line below it")
            has_text = True
        mark = PICTURE.fullmatch(text)
        if mark or WEB_ONLY.fullmatch(text):
            if not line.startswith("  ") or not has_text:
                stop("put the picture below a bullet that explains the change")
            if mark:
                if mark[4] != WIDTH:
                    stop(f'GitHub pictures need width="{WIDTH}"')
                pictures.append(text.replace('src="', f'src="{base}', 1))
                if len(pictures) > PICTURE_LIMIT:
                    stop(f"keep at most {PICTURE_LIMIT} pictures on GitHub; mark the rest as web-only")
        elif IMAGE.search(text):
            stop(f'use a web-only comment or a standalone <img> with width="{WIDTH}"')
        else:
            words.append(line.replace("](docs/media/", f"]({base}docs/media/"))
            if line and not line[0].isspace() and not re.match(r"^[-+*](?:\s|$)", line):
                has_text = False
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(words)).strip()
    if not body:
        raise Stop(f"CHANGELOG.md: write what changed under ## {version}")
    if pictures:
        body += "\n\n### Highlights in pictures\n\n" + "\n\n".join(pictures)
    return body + "\n"


if __name__ == "__main__":
    try:
        print(release_notes(Path("CHANGELOG.md").read_text(encoding="utf-8"), *sys.argv[1:]), end="")
    except Stop as error:
        sys.exit(str(error))
