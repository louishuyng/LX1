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

    def test_a_film_of_the_store_needs_all_its_files_and_an_extension(self):
        self.assertEqual(list(media.films({"ports": "Stop it"}, {"ports": {}})), [])
        issues = list(media.films({"ports": " ", "tea": "Pour", "gone": "Nothing"}, {"ports": {}, "tea": {}}))
        self.assertEqual(issues[:2], ["a film of no extension: gone", "invalid clip or caption: /store/ports/"])
        self.assertEqual([issue.split(":")[0] for issue in issues[2:]], ["site/clips/tea" + end for end in (".mp4", ".webp", "-s.mp4", "-s.webp")])

    def test_readme_has_one_picture(self):
        current = build.read("README.md")
        self.assertEqual(list(media.readme(self.root, current)), [])
        self.assertEqual(list(media.hero(current)), [])
        self.assertIn('href="https://lx1.sh/"', current)
        # The badge stands on its own line, below the links.
        self.assertLess(current.index("[Website]"), current.index("[![BloodPkg]"))
        more = current + '\n<img src="docs/media/steps/list-find.webp" alt="Open">'
        self.assertEqual(list(media.hero(more)), ["README shows more than its one picture: docs/media/steps/list-find.webp"])
        gone = current.replace("launcher-dark.webp", "launcher-light.webp")
        self.assertEqual(list(media.hero(gone))[0], "README needs its picture: site/home/media/launcher-dark.webp")

    def test_dead_links_of_the_readme(self):
        bad = build.read("README.md") + "\n[Missing](dead.md) [Broken](#does-not-exist)"
        issues = list(media.readme(self.root, bad))
        self.assertEqual(len(issues), 2)
        self.assertTrue(any("dead.md" in msg for msg in issues))
        self.assertTrue(any("anchor" in msg for msg in issues))

    def test_still_is_not_a_movie(self):
        self.assertFalse(media.animation(build.read("site/home/media/launcher-dark.webp", raw=True)))
        frame = b"ANMF" + (18).to_bytes(4, "little") + bytes(18)
        movie = b"RIFF" + (4 + 2 * len(frame)).to_bytes(4, "little") + b"WEBP" + 2 * frame
        self.assertTrue(media.animation(movie))
        self.assertFalse(media.animation(movie[:-1]))

    def test_regression_by_identity_not_count(self):
        prior = {"groups": [{"pages": [{"at": "/docs/tea/", "clip": ["tea", "Pour"]}]}]}
        with patch.object(media.subprocess, "check_output", side_effect=[
            json.dumps(prior), "extensions/tea/lx1.json\nextensions/_template/lx1.json"
        ]):
            ui, store = media.baseline("a" * 40)
        self.assertEqual(store, {"tea"})
        self.assertIn("tea", ui)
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
        shutil.copy(self.clip.with_name("guide-events.mp4"), target)
        self.assertTrue(media.probe(target, sound=False))
        self.assertFalse(media.probe(target, sound=True))
        target.write_bytes(b"not a movie")
        self.assertIn("invalid local video", next(media.published(self.out, "/store/tea/")))
        target.unlink()
        self.assertIn("invalid local video", next(media.published(self.out, "/store/tea/")))
