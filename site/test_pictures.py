import hashlib
import importlib.util
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
PICTURES = ROOT / "site/pictures"
spec = importlib.util.spec_from_file_location("picture_draw", PICTURES / "draw.py")
draw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(draw)

OUTPUTS = {
    feature: {f"docs/media/steps/{name}{suffix}.webp" for name in stills for suffix in ("", "-s")}
    | {f"site/clips/{feature}{suffix}.{ext}" for suffix in ("", "-s") for ext in ("mp4", "webp")}
    for feature, stills in (
        ("clipboard", ("clipboard-" + step for step in ("start", "list", "search", "access", "images", "menu"))),
        ("open", ("list-find", "list-actions")),
        ("search", ("files-results", "files-filters")),
        ("monitor", ("monitor-list", "monitor-confirm")),
    )
}

for feature, stills, clip in (
    ("notes", ("notes-list", "notes-write"), "notes"),
    ("import", ("import-kind", "import-review"), "import"),
    ("quick-links", ("quick-links-form", "quick-links-saved"), "quick-links"),
    ("calculator", ("calculator-sum", "calculator-convert"), "calculator"),
    ("emoji-still", ("emoji-search",), None),
    ("emoji-demo", (), "emoji"),
    ("google", ("google-query",), None),
    ("system-commands", ("system-commands-trash", "system-commands-confirm"), None),
    ("settings", ("settings-index", "settings-shortcuts", "updates-check"), None),
    ("functions-still", ("make-your-own-choose", "function-make", "function-find"), None),
    ("extension-reference", ("extension-list", "extension-page", "extension-form", "extension-type"), None),
    ("functions-pages", ("function-made", "function-answer", "function-output"), None),
    ("extension-hello", ("extension-hello-trust", "extension-hello-page"), None),
    ("extension-examples", ("blood-rush-result", "homebrew-list", "ports-confirm"), None),
    ("extension-find", ("extension-find",), None),
    ("extensions-demo", (), "extensions"),
    ("extension-first", (), "extension-first"),
    ("first-function", (), "first-function"),
    ("ask-still", ("ask-answer",), None),
    ("notes-float", ("notes-float",), None),
    ("release", ("release-1-4-1-files", "release-1-4-1-functions", "release-1-4-1-empty", "release-1-4-1-update", "release-1-5-0-background", "release-1-5-0-background-list", "release-1-5-0-mask", "release-1-5-0-cut-short", "release-1-5-1-empty", "release-1-5-1-checking"), None),
    ("snippets-still", ("snippets-form", "snippets-find"), None),
):
    OUTPUTS[feature] = {f"docs/media/steps/{name}{suffix}.webp" for name in stills for suffix in ("", "-s")}
    if clip:
        OUTPUTS[feature].update(f"site/clips/{clip}{suffix}.{ext}" for suffix in ("", "-s") for ext in ("mp4", "webp"))


class PictureInputTest(unittest.TestCase):
    def test_sunset_is_a_repeatable_png_with_the_recorded_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            first = Path(directory) / "first.png"
            second = Path(directory) / "second.png"
            draw.sunset(first)
            draw.sunset(second)
            data = first.read_bytes()
            self.assertEqual(data, second.read_bytes())
            self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II", data[16:24]), (1600, 1000))
            self.assertIn("width: 1600, height: 1000", (PICTURES / "clipboard.blood").read_text())

    def test_drawn_pictures_match_the_manifest(self):
        pictures = json.loads((PICTURES / "drawn.json").read_text())["pictures"]
        self.assertEqual(set.union(*OUTPUTS.values()) - pictures.keys(), set())
        for name, expected in pictures.items():
            with self.subTest(picture=name):
                path = ROOT / name
                self.assertTrue(path.is_file(), name)
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, name)

    def test_redrawing_one_feature_keeps_the_rest_of_the_manifest(self):
        original = json.loads((PICTURES / "drawn.json").read_text())

        def run(args, **kwargs):
            if args[:2] == ["git", "rev-parse"]:
                return SimpleNamespace(stdout=original["source"]["commit"] + "\n")
            if args[:2] == ["git", "clone"]:
                (Path(args[-1]) / "src").mkdir(parents=True)

        def render(raw, name, out, *, video=False):
            out.write_text(name)
            if video:
                movie = raw / (name + ".mp4")
                movie.write_text(name + " movie")
                return movie

        for feature, outputs in OUTPUTS.items():
            with self.subTest(feature=feature), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                pictures = root / "site/pictures"
                pictures.mkdir(parents=True)
                manifest = pictures / "drawn.json"
                manifest.write_text(json.dumps(original))
                for name in ("stage.blood", feature + ".blood"):
                    (pictures / name).write_text("invented fixture")
                args = ["draw.py"] if feature == "clipboard" else ["draw.py", feature]
                with patch.object(sys, "argv", args), patch.multiple(
                    draw, ROOT=root, PICTURES=pictures, run=run, render=render,
                    require_build_slot=lambda: None, sunset=lambda p: p.write_bytes(b"sunset"),
                ), patch("builtins.print"):
                    draw.main()
                after = json.loads(manifest.read_text())
                expected = original["pictures"] | {name: draw.digest(root / name) for name in outputs}
                self.assertEqual(after, original | {"pictures": expected})

    def test_search_stops_when_the_mac_is_reserved(self):
        busy = Path("/private/tmp/muoi-mac-busy")
        with patch.object(sys, "argv", ["draw.py", "search"]), patch.object(
            Path, "exists", autospec=True, side_effect=lambda p: p == busy,
        ), patch.object(draw, "run") as run:
            with self.assertRaisesRegex(SystemExit, "The Mac is reserved"):
                draw.main()
            run.assert_not_called()

    def test_search_requires_the_exact_release_before_cloning(self):
        near_miss = draw.RELEASE[:-1] + "0"
        with patch.object(sys, "argv", ["draw.py", "search"]), patch.object(
            draw, "require_build_slot",
        ), patch.object(draw, "run", return_value=SimpleNamespace(stdout=near_miss)) as run:
            with self.assertRaisesRegex(SystemExit, "expected release"):
                draw.main()
            run.assert_called_once_with(["git", "rev-parse", draw.VERSION + "^{commit}"], cwd=draw.ROOT, capture_output=True, text=True)

if __name__ == "__main__":
    unittest.main()
