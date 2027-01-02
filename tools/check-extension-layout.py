"""Check the shipped examples against docs/layout.md, not Store authors' designs."""
import json
import sys
from pathlib import Path

EXAMPLES = {"blood-rush", "case-converter", "color-picker", "git-worktrees", "homebrew",
            "json-tools", "ports", "qr-code", "time-zones", "unix-time"}


def check(parts, shot, gap=0, pad=0, row_height=None):
    def require(ok, reason):
        if not ok:
            sys.exit(f"{shot}: {reason} (docs/extensions.md: Layout in the ten LX1 examples)")

    results = 0
    for part in parts:
        kind = part["kind"]
        children = part.get("parts", [])
        require(part.get("gap", 0) in (0, 4, 8, 12, 16, 24), "use a standard gap")
        if kind == "row":
            if any(p["kind"] == "icon" for p in children):
                require(part.get("gap") == 12, "leave 12 after a drawn icon")
            if any(p.get("text") == "Information" for p in children):
                require(part.get("h") == 26, "give the Information heading a line of 26")
        if kind == "text":
            size = part.get("size", 13)
            if size == 22:
                require(shot.parents[1].name in ("blood-rush", "unix-time"), "reserve 22 for speed or time")
                require((row_height if row_height is not None else part.get("h")) == 26,
                        "give the main result a line of 26")
                results += 1
            else:
                require(size in (13, 16), "use body or title type")
        if kind == "canvas":
            labels = [s for s in part["shapes"] if s["kind"] == "text"]
            if labels:
                require(labels[0].get("x", 0) == 0, "align the first label with the detail")
                require(all(s.get("size", 13) in (13, 16) for s in labels), "use body or title type")
        results += check(children, shot, part.get("gap", 0), part.get("pad", 0),
                         part.get("h") if kind == "row" else None)
    require(results <= 1, "use 22 only once per page or list detail")

    if any(p["kind"] == "facts" for p in parts):
        for row in parts:
            if row["kind"] in ("facts", "space", "canvas"):
                continue
            cells = row.get("parts", [])
            if any(p["kind"] == "text" for p in cells):
                require(cells[:1] == [{"kind": "space", "w": "inset"}] and not row.get("gap"),
                        "start words above facts with an inset and no gap")
            require(row["kind"] == "row", "line up the text above facts in a row")
        # At 480 × 440 and 18-point text a still has 224 unscaled points.
        height = gap * (len(parts) - 1) + 2 * pad
        for part in parts:
            if part["kind"] == "facts":
                height += 26 * len(part["facts"])
            else:
                require(isinstance(part.get("h"), (int, float)), "give each row above facts a height")
                height += part["h"]
        require(height <= 224, "fit the facts in the smallest Store sample")
    return results


def main(folder):
    if folder.name not in EXAMPLES or json.loads((folder / "lx1.json").read_text()).get("author") != "louishuyng":
        return
    for shot in sorted((folder / "shots").glob("*.json")):
        screen = json.loads(shot.read_text())
        check(screen.get("parts", []), shot)
        for item in screen.get("items", []):
            check(item.get("page", {}).get("parts", []), shot)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
