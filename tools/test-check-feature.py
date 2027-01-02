"""Tests of tools/check-feature.py, with invented files. They start no compiler."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

# Leave no tools/__pycache__ behind.
sys.dont_write_bytecode = True
import door_trace

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_feature", ROOT / "tools/check-feature.py")
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def a_test(name, depth, cone="1"):
    return {"name": name, "depth": depth, "cone": cone}


class CheckFeature(unittest.TestCase):
    def setUp(self):
        os.chdir(ROOT)
        made = tempfile.TemporaryDirectory()
        self.addCleanup(made.cleanup)
        self.place = Path(made.name) / "proven"

    def test_a_scoped_run_takes_its_own_tests_the_near_ones_and_the_rules_of_every_screen(self):
        files = {"m.own": "src/notes/a.blood", "m.near": "src/panel/b.blood", "m.far": "src/links/c.blood", "m.rule": "src/panel/leave_tests.blood"}
        tests = [a_test("m.own", 4), a_test("m.near", 1), a_test("m.far", 2), a_test("m.rule", 3), a_test("m.unknown", 3)]
        ledger = tool.Ledger("w" * 64, self.place)
        run, picked, groups, far = tool.choose(tests, files, {"notes"}, False, ledger)
        self.assertEqual([t["name"] for t in picked], ["m.own", "m.near", "m.rule", "m.unknown"])
        self.assertEqual((len(run), far), (4, 1))
        self.assertEqual(len(tool.choose(tests, files, {"notes"}, True, ledger)[1]), 5)

    def test_a_test_that_passed_is_skipped_until_its_code_or_the_world_changes(self):
        tool.Ledger("w" * 64, self.place).add([tool.line_of(a_test("m.a", 0, "old"))])
        def left(world, cone): return len(tool.choose([a_test("m.a", 0, cone)], {"m.a": "src/notes/a.blood"}, {"notes"}, False, tool.Ledger(world, self.place))[0])
        self.assertEqual((left("w" * 64, "old"), left("w" * 64, "new"), left("v" * 64, "old")), (0, 1, 1))

    def test_a_shared_file_widens_until_everything_passed_with_it(self):
        ledger = tool.Ledger("w" * 64, self.place)
        tree = {"notes": "1", "panel": "1", "links": "1"}
        self.assertFalse(ledger.knows_around({"notes"}, tree))
        ledger.add(["tree " + tool.json.dumps(tree)])
        self.assertTrue(ledger.knows_around({"notes"}, {**tree, "notes": "2"}))
        self.assertFalse(ledger.knows_around({"notes"}, {**tree, "notes": "2", "panel": "2"}))
        self.assertFalse(ledger.knows_around({"notes"}, {**tree, "extra": "1"}))

    def test_what_passed_is_kept_in_a_folder_that_only_this_user_can_open(self):
        self.place.mkdir(mode=0o777)
        self.place.chmod(0o777)
        self.assertRaises(tool.Stop, tool.Ledger, "w" * 64, self.place)

    def test_what_passed_is_forgotten_after_a_week(self):
        ledger = tool.Ledger("w" * 64, self.place)
        old = self.place / ("w" * 24 + "-2026-01-01.txt")
        old.write_text("1 m.a\n")
        self.assertEqual(tool.Ledger("w" * 64, self.place).lines, ledger.lines)
        self.assertFalse(old.exists())

    def test_a_run_over_the_memory_limit_is_stopped_with_all_it_started(self):
        big = "x = bytearray(300 * 2**20); import time; time.sleep(60)"
        limits = tool.Limits(most=150)
        with self.assertRaises(tool.Stop) as stop:
            limits.run("sh", "-c", f"{sys.executable} -c '{big}'; true")
        self.assertEqual(stop.exception.code, 2)
        self.assertGreater(limits.peak, 150)
        self.assertEqual(subprocess.run(["pgrep", "-f", big[:30]], capture_output=True).stdout, b"")

    def test_the_lock_is_the_one_that_lockf_takes(self):
        path = str(self.place.parent / "lock")
        tool.take(path)
        self.assertNotEqual(subprocess.run(["lockf", "-k", "-s", "-t", "0", path, "true"]).returncode, 0)
        inside = f"import importlib.util as u; s = u.spec_from_file_location('t', 'tools/check-feature.py'); t = u.module_from_spec(s); s.loader.exec_module(t); raise SystemExit(0 if t.holds_lock() else 1)"
        self.assertEqual(subprocess.run(["lockf", "-k", path + "2", "sh", "-c", f'{sys.executable} -B -c "{inside}"; exit $?']).returncode, 0)
        # Its parents end first, so it is outside also when `lockf … make check` runs this test.
        said = self.place.parent / "said"
        subprocess.run(["sh", "-c", f'(sleep 0.3; {sys.executable} -B -c "{inside}"; echo $? > {said}.new; mv {said}.new {said}) &'])
        for _ in range(100):
            if said.exists():
                break
            time.sleep(0.1)
        self.assertEqual(said.read_text(), "1\n")

    def test_a_changed_part_of_app_names_its_check_or_says_that_there_is_none(self):
        self.assertEqual(set(tool.native_checks({"app/Storage.swift"})[0]), {"check-storage", "check-uninstall"})
        self.assertEqual(set(tool.native_checks({"app/LX1Notify.m"})[0]), {"check-windows"})
        self.assertEqual(tool.native_checks({"app/RowGlass.m", "docs/notes.md"}), ({}, ["app/RowGlass.m"]))

    def test_only_simple_changes_inside_the_door_can_use_a_trace(self):
        sample = "pub const N: u64 = 3\npub fn rows(a: A) {\n    if a.n >= 2 { return }\n}\ntest \"t\" {\n    assert 4 > 1\n}"
        old = door_trace.surface(sample)
        self.assertEqual(old, door_trace.surface(sample.replace(">= 2", "> 8")))
        for before, after in [("3", "5"), ("a: A", "a: B"), ("4", "6"), ("return", "call()"),
                              ("fn rows", "fn new"), ("pub const", "const")]:
            self.assertNotEqual(old, door_trace.surface(sample.replace(before, after)))

    def test_three_runs_must_agree_and_processes_need_review(self):
        root = self.place.parent
        (root / "src/panel").mkdir(parents=True)
        (root / "build").mkdir()
        for name in ("package.lock", "package.blood", "src/panel/moves.blood"):
            (root / name).write_text("original")
        test = dict(name="t", process=True)
        row = dict(passed=True, cached=False, process=True, entries=[])
        path = root / "build/monitor-doors.json"
        self.assertEqual(door_trace.absent([test], root), set())
        runs = [dict(jobs=j, tests={"t": row.copy()}) for j in (4, 2, 4)]
        trace = dict(context=door_trace.context(root), runs=runs, reviewed=[])
        def check(expected):
            path.write_text(json.dumps(trace))
            self.assertEqual(door_trace.absent([test], root), expected)
        check(set())
        trace["reviewed"] = ["t"]
        check({"t"})
        for field, value in [("cached", True), ("passed", False), ("entries", ["DOOR:monitor:on"]), ("entries", ["DOOR:notes:note_list"])]:
            runs[1]["tests"]["t"][field] = value
            check(set())
            runs[1]["tests"]["t"] = row.copy()
        runs[1]["jobs"] = 4
        check(set())
        runs[1]["jobs"] = 2
        check({"t"})
        self.assertEqual(door_trace.absent([test], root), {"t"})
        self.assertEqual(door_trace.absent([test, {**test, "name": "new"}], root), set())
        (root / "src/panel/moves.blood").write_text("changed")
        self.assertEqual(door_trace.absent([test], root), set())
        path.write_text("{")
        self.assertEqual(door_trace.absent([test], root), set())

    def test_every_native_test_belongs_to_a_target(self):
        known = {t for tests in tool.NATIVE.values() for t in tests}
        found = {f"tools/{p.name}" for p in (ROOT / "tools").glob("test-*") if p.suffix in (".m", ".py") and p.name != "test-check-feature.py"}
        self.assertEqual(found - known, set())

    def test_every_test_of_the_app_has_a_file(self):
        sources = {str(p): p.read_text() for p in Path("src").rglob("*.blood")}
        names = tool.tests_in(sources)
        self.assertEqual(len(names), sum(line.startswith(("test ", "@tag")) for text in sources.values() for line in text.splitlines()))
        self.assertTrue(tool.CONTRACTS <= set(names.values()))
        self.assertIn("app/emoji.tsv", tool.read_by_tests(sources))


if __name__ == "__main__":
    unittest.main()
