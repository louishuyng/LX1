import contextlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
PICTURES = ROOT / "site/pictures"
spec = importlib.util.spec_from_file_location("picture_draw", PICTURES / "draw.py")
draw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(draw)
sys.path.append(str(PICTURES))
import diagrams  # noqa: E402

# Stands for Blood: it writes one frame for each picture that the scripts in its folder name, and two for a film.
FAKE = """
import os, re, sys
from pathlib import Path
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(" ".join(sys.argv[1:]) + "\\n")
if "FAKE_REFUSES" in os.environ:
    sys.exit("it does not compile")
raw = Path(re.search('SHOW: str = "(.*?)"', Path("src/show_stage.blood").read_text())[1])
for name in os.environ["FAKE_DRAWS"].split():
    (raw / (name + "-1.bgra")).write_bytes(bytes([1, 0]) + b"abcd")
    (raw / (name + ".txt")).write_text("1\\n1\\n")
failed = os.environ.get("FAKE_FAILS")
for name in sys.argv[sys.argv.index("-k") + 1:sys.argv.index("--show-output"):2]:
    print(f"app.{name} (depth 0, Direct) native\\n  {'fail' if name == failed else 'pass'} cases=1")
sys.exit(bool(failed))
"""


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
        manifest = draw.load(ROOT)
        for feature in manifest["drawn_from"]:
            self.assertEqual(set(draw.outputs(feature, draw.old_only())) - manifest["pictures"].keys(), set(), feature)
        for name, expected in manifest["pictures"].items():
            with self.subTest(picture=name):
                self.assertTrue((ROOT / name).is_file(), name)
                self.assertEqual(draw.digest(ROOT / name), expected, name)

    @unittest.skipIf((ROOT / "extensions/_template" / ("mu" + "oi.json")).exists(), "the technical names still have to change")
    def test_no_old_name_is_drawn(self):
        """A rename reaches text, not pixels. So nothing that draws may hold the old name, except the lock of the maintainer's Mac."""
        old = re.compile("mu(o|\u1ed7|o\u0303\u0302|\u00f4\u0303)i", re.I)
        drawn = [ROOT / "site" / name for name in ("scenes.py", "components.py", "screen.py", "pages.json", "start.md")]
        for folder in ("pictures", "home", "frame", "art"):
            drawn += [p for p in (ROOT / "site" / folder).rglob("*") if p.suffix in (".blood", ".py", ".js", ".rb", ".css", ".html", ".svg", ".json")]
        for path in drawn:
            with self.subTest(path=path.relative_to(ROOT)):
                text = path.read_text(encoding="utf-8").replace("/private/tmp/" + "mu" + "oi-mac-busy", "")
                self.assertEqual([m[0] for m in old.finditer(text)], [])

    def test_every_diagram_is_recorded_and_stands_on_one_page(self):
        pictures = json.loads((PICTURES / "drawn.json").read_text())["pictures"]
        clips = [page["clip"][0] for group in json.loads((ROOT / "site/pages.json").read_text())["groups"] for page in group["pages"] if page.get("clip")]
        for name in diagrams.FILMS:
            with self.subTest(film=name):
                self.assertEqual(clips.count(name), 1)
                self.assertEqual({f"site/clips/{name}{end}" for end in (".mp4", ".webp", "-s.mp4", "-s.webp")} - pictures.keys(), set())

    def test_the_list_names_every_script_and_each_picture_once(self):
        stems = {path.stem for path in PICTURES.glob("*.blood")}
        self.assertEqual(stems - {"stage"}, draw.FEATURES.keys() - {"release-fixes"})
        names = [name for feature in draw.FEATURES for name in draw.outputs(feature, set())]
        self.assertEqual(len(names), len(set(names)))
        for step, (film, _) in draw.FRAMES.items():
            self.assertTrue(any(step in stills and film in films for stills, films in draw.FEATURES.values()), step)

    def test_every_film_of_the_store_has_a_scene_and_sounds(self):
        films = json.loads((ROOT / "site/pages.json").read_text(encoding="utf-8"))["store"]["films"]
        self.assertEqual(films.keys(), set(draw.FEATURES["extension-films"][1]))
        self.assertEqual(films.keys() - draw.rail_export.CUES.keys(), set())
        self.assertIn(PICTURES / "extension-films.rb", draw.helpers("extension-films"))

    def test_the_films_take_nothing_from_this_mac(self):
        """No colour of the real screen, and no repository of the person who draws."""
        for name, text in draw.scripts("extension-films").items():
            self.assertNotRegex(text, r"provide \{[^}]*(Sampler|Board)|run_pick|start_sampler|write_board", name)
        helper = (PICTURES / "extension-films.rb").read_text(encoding="utf-8")
        self.assertIn("def Worktrees.list(_)", helper)

    def test_a_picture_of_old_releases_only_is_left_alone(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(draw, "ROOT", Path(directory)):
            (Path(directory) / "docs").mkdir()
            (Path(directory) / "docs/open.md").write_text("![x](media/steps/both.webp)")
            (Path(directory) / "CHANGELOG.md").write_text("# Changelog\n\n## 2\n![x](docs/media/steps/new.webp)\n\n## 1\n"
                                                          "![x](docs/media/steps/old.webp)\n![x](docs/media/steps/both.webp)\n![x](docs/media/steps/new.webp)\n")
            self.assertEqual(draw.old_only(), {"old"})

    def test_a_frame_says_its_width(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "x-1.bgra").write_bytes(bytes([2, 0]) + b"12345678" * 3)
            data, size = draw.frame(Path(directory), "x", 1)
            self.assertEqual((bytes(data), size), (b"12345678" * 3, (2, 3)))
            (Path(directory) / "x-2.bgra").write_bytes(bytes([2, 0]) + b"1234567")
            with self.assertRaisesRegex(ValueError, "no picture 2 wide"):
                draw.frame(Path(directory), "x", 2)
        self.assertEqual(draw.centred(b"abcd", (1, 1), (3, 3)), bytes(16) + b"abcd" + bytes(16))

    def test_a_script_passed_only_when_all_its_tests_did(self):
        said = "app.draw notes pictures (depth 0, Direct) native\n  pass cases=1\napp.draw release fixes one pictures (x)\n  pass cases=1\n"
        self.assertEqual([draw.passed(name, said) for name in ("notes", "notes-float", "release-fixes")], [True, False, True])
        self.assertFalse(draw.passed("release-fixes", said + "app.draw release fixes two pictures (x)\n  fail cases=1\n"))

    def test_it_stops_when_the_mac_is_reserved(self):
        busy = Path("/private/tmp/muoi-mac-busy")
        with patch.object(Path, "exists", autospec=True, side_effect=lambda p: p == busy), patch.object(draw.subprocess, "run") as run:
            with self.assertRaisesRegex(SystemExit, "The Mac is reserved"):
                draw.require_build_slot()
            run.assert_not_called()


class ResumeTest(unittest.TestCase):
    """Draws with a program that stands for Blood, in a small copy of the repository."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = root = Path(directory.name)
        for name, text in {"src/main.blood": "app", "package.blood": "", "package.lock": "", "app/LX1Paper.m": "", "app/LX1Paste.h": "", "app/sounds/show.wav": "",
                           "site/pictures/stage.blood": 'const SHOW: str = "__DRAW_OUTPUT__"\nfn show_stage() {}',
                           "site/pictures/one.blood": "show_stage()", "site/pictures/two.blood": "show_stage()", "fake.py": FAKE}.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text)
        self.env = {"FAKE_LOG": str(root / "log"), "FAKE_DRAWS": "first first-s film-demo film-demo-s second second-s"}
        for patched in (patch.multiple(draw, ROOT=root, PICTURES=root / "site/pictures", FRAMES={}, require_build_slot=lambda waits: None,
                                       FEATURES={"one": (["first"], ["film"]), "two": (["second"], [])},
                                       still=lambda data, size, to: to.write_bytes(bytes(data))),
                        patch.object(draw.rail_export, "movie", lambda clip, ids, frame, size, to: to.write_bytes(bytes(frame(ids[0]))))):
            patched.start()
            self.addCleanup(patched.stop)

    def run_it(self, *args, **env):
        """What it says, and the scripts that it ran."""
        log, said = self.root / "log", io.StringIO()
        log.write_text("")
        with patch.object(sys, "argv", ["draw.py", "--with", f"{shlex.quote(sys.executable)} {shlex.quote(str(self.root / 'fake.py'))}", *args]), \
                patch.dict(os.environ, self.env | env), contextlib.redirect_stdout(said):
            try:
                draw.main()
            except SystemExit as stop:
                said.write(str(stop))
        return said.getvalue(), re.findall(r"draw (\w+) pictures", log.read_text())

    def test_it_draws_only_what_is_left(self):
        self.assertEqual(self.run_it("--list")[1], [])
        self.assertEqual(self.run_it()[1], ["one", "two"])
        for name in ("docs/media/steps/first-s.webp", "site/clips/film.mp4", "site/clips/film-s.webp", "docs/media/steps/second.webp"):
            self.assertEqual((self.root / name).read_bytes(), b"abcd", name)
        said, ran = self.run_it()
        self.assertEqual((ran, "0 of 2 scripts left" in said), ([], True))

        (self.root / "site/pictures/two.blood").write_text("show_stage() // more")
        self.assertIn("two: the script changed", self.run_it("--list")[0])
        self.assertEqual(self.run_it()[1], ["two"])
        (self.root / "docs/media/steps/first.webp").unlink()
        self.assertEqual(self.run_it()[1], ["one"])
        (self.root / "src/main.blood").write_text("new app")
        self.assertIn("one: the app changed", self.run_it("--list")[0])
        self.assertEqual(self.run_it("two")[1], ["two"])
        self.assertEqual(self.run_it()[1], ["one"])

    def test_what_waits_in_redraw_is_drawn_again_and_leaves_it(self):
        self.run_it()
        old = draw.digest(self.root / "docs/media/steps/second.webp")
        stays = f"# Old pictures\n{'0' * 64}  docs/media/steps/third.webp\n"
        (self.root / "site/redraw.txt").write_text(stays + f"{old}  docs/media/steps/second.webp\n")
        # All frames of the stand-in are equal, so give the first script files of its own.
        manifest = draw.load(self.root)
        for name in draw.outputs("one", set()):
            (self.root / name).write_text("new")
            manifest["pictures"][name] = draw.digest(self.root / name)
        (self.root / "site/pictures/drawn.json").write_text(draw.json.dumps(manifest))
        self.assertIn("second.webp waits in site/redraw.txt", self.run_it("--list")[0])
        self.assertEqual(self.run_it()[1], ["two"])
        self.assertEqual((self.root / "site/redraw.txt").read_text(), stays)
        self.assertEqual(self.run_it()[1], [])

    def test_a_failure_keeps_the_old_files_and_the_other_scripts(self):
        self.run_it()
        (self.root / "src/main.blood").write_text("new app")
        before = (self.root / "site/pictures/drawn.json").read_text()
        said, _ = self.run_it(FAKE_REFUSES="1")
        self.assertIn("it does not compile", said)
        self.assertIn("2 of 2 scripts failed: one, two", said)
        self.assertEqual((self.root / "site/pictures/drawn.json").read_text(), before)
        said, _ = self.run_it(FAKE_FAILS="draw one pictures")
        self.assertIn("one: FAILED, its test did not pass", said)
        self.assertIn("1 of 2 scripts failed: one", said)
        self.assertEqual(self.run_it()[1], ["one"])

    def test_a_script_that_forgets_a_picture_fails(self):
        said, _ = self.run_it(FAKE_DRAWS="first first-s film-demo second second-s")
        self.assertIn("the script did not draw film-demo-s", said)
        self.assertFalse((self.root / "docs/media/steps/first.webp").exists())
        self.assertTrue((self.root / "docs/media/steps/second.webp").exists())

    def test_it_can_write_to_another_folder(self):
        out = self.root / "trial"
        self.run_it("--out", str(out), "two")
        self.assertTrue((out / "docs/media/steps/second.webp").is_file() and (out / "site/pictures/drawn.json").is_file())
        self.assertFalse((self.root / "docs").exists())
        said, ran = self.run_it("--out", str(out), "--sheet")
        page = Path(said.strip()).read_text()
        self.assertEqual(ran, [])
        self.assertIn("docs/media/steps/second-s.webp", page)
        self.assertNotIn("first", page)


class SoundTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_every_sound_of_the_app_comes_at_one_rate(self):
        for path in sorted(draw.rail_export.SOUNDS.glob("*.wav")):
            with self.subTest(sound=path.name), wave.open(str(path)) as sound:
                seconds = sound.getnframes() / sound.getframerate()
                self.assertAlmostEqual(len(draw.rail_export.cue(path.stem)) / 2 / draw.rail_export.RATE, seconds, places=3)

    def test_sounds_start_at_their_frame_and_stay_in_the_film(self):
        ids = ["1"] * 30
        with patch.object(draw.rail_export, "cue", lambda name: b"\1\0" * 4), patch.dict(draw.rail_export.CUES, {"x": [(10, "turn")]}):
            sound = draw.rail_export.mixed("x", ids)
            self.assertEqual(len(sound), 30 * draw.rail_export.FRAME)
            self.assertEqual([i for i in range(0, len(sound), 2) if sound[i]], [0, 2, 4, 6] + [10 * draw.rail_export.FRAME + n for n in (0, 2, 4, 6)])
            with patch.object(draw.rail_export, "cue", lambda name: bytes(40 * draw.rail_export.FRAME)), self.assertRaisesRegex(ValueError, "longer than the film"):
                draw.rail_export.mixed("x", ids)


if __name__ == "__main__":
    unittest.main()
