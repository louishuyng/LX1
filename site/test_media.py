"""No network, player or renderer. Use the repository's existing media as fixtures."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build
import check_media as media


class Coverage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name).resolve()
        self.root = Path(build.ROOT)
        self.clip = self.root / "site/clips/open.mp4"

    def test_docs_only_require_ui(self):
        pages = {"list": ["open", "Open Music"], "reference/actions": None}
        self.assertEqual(list(media.docs(pages, {"list"})), [])
        pages["list"] = None
        pages["new"] = ["open", "Open Music"]
        self.assertEqual(list(media.docs(pages, {"list"})), ["missing docs video: /docs/list/"])

    def test_removed_page_and_empty_caption(self):
        issues = list(media.docs({"list": ["open", " "]}, {"list", "files"}))
        self.assertEqual(len(issues), 2)
        self.assertIn("/docs/files/", issues[0])
        self.assertIn("caption", issues[1])

    def test_missing_phone_poster_and_empty_video(self):
        folder = self.out / "site/clips"
        folder.mkdir(parents=True)
        for name in ("open.mp4", "open.webp", "open-s.mp4"):
            shutil.copy(self.clip.parent / name, folder)
        (folder / "open.mp4").write_bytes(b"")
        with patch.object(build, "ROOT", str(self.out)):
            issues = list(media.docs({"list": ["open", "Open Music"]}, {"list"}))
        self.assertEqual(len(issues), 2)
        self.assertIn("empty video", issues[0])
        self.assertIn("open-s.webp", issues[1])

    def test_readme_links_art_and_film(self):
        current = build.read("README.md")
        self.assertEqual(list(media.readme(self.root, current, set(), "site/clips/open.mp4")), [])
        self.assertIn('href="https://muoi.app/"', current)
        required = media.ART | {"notes-vim", "uninstall"}
        self.assertEqual(media.art_names(media.Look(current)), required)
        for name in required:
            self.assertIn(f'srcset="docs/media/clip-{name}-still.webp"', current)
        for name in ("crew.png", "stack.webp", "stack-s.webp"):
            path = "docs/media/" + name
            self.assertIn(path, media.Look(current).loads)
            self.assertTrue(build.read(path, raw=True))
        text = media.gallery()
        self.assertEqual(list(media.readme(self.root, text, {"open"})), [])
        bad = text.replace("clip-open-still.webp", "clip-monitor-still.webp")
        bad += "\n[Missing](dead.md) [Broken](#does-not-exist)"
        issues = list(media.readme(self.root, bad, {"open"}))
        self.assertEqual(len(issues), 3)
        self.assertTrue(any("dead.md" in msg for msg in issues))
        self.assertTrue(any("anchor" in msg for msg in issues))
        self.assertTrue(any("still: open" in msg for msg in issues))

    def test_still_is_not_a_movie(self):
        self.assertFalse(media.animation(build.read("docs/media/clip-open-still.webp", raw=True)))
        self.assertFalse(media.animation(build.read("docs/media/clip-open.webp", raw=True)[:-1]))

    def test_regression_by_identity_not_count(self):
        prior = {"groups": [{"pages": [{"at": "/docs/tea/", "clip": ["tea", "Pour"]}]}]}
        with patch.object(media.subprocess, "check_output", side_effect=[
            json.dumps(prior), "extensions/tea/muoi.json\nextensions/_template/muoi.json",
            '<img src="docs/media/clip-tea.webp">'
        ]):
            ui, art, store = media.baseline("a" * 40)
        self.assertEqual(store, {"tea"})
        self.assertIn("tea", ui)
        self.assertIn("tea", art)
        with self.assertRaises(ValueError):
            media.baseline("--help")

    def test_only_player_sources_count(self):
        folder = self.out / "store/tea"
        folder.mkdir(parents=True)
        page = folder / "index.html"
        target = self.out / "tea.mp4"
        shutil.copy(self.clip, target)
        page.write_text('<a href="/tea.mp4">See tea</a>')
        self.assertIn("missing published video", next(media.published(self.out, "/store/tea/")))
        page.write_text('<video><source src="/tea.mp4?v=2"></video>')
        self.assertEqual(list(media.published(self.out, "/store/tea/")), [])
        self.assertTrue(media.probe(target, sound=True))
        shutil.copy(self.clip.with_name("guide-changelog.mp4"), target)
        self.assertTrue(media.probe(target, sound=False))
        self.assertFalse(media.probe(target, sound=True))
        target.write_bytes(b"not a movie")
        self.assertIn("invalid local video", next(media.published(self.out, "/store/tea/")))
        target.unlink()
        self.assertIn("invalid local video", next(media.published(self.out, "/store/tea/")))
