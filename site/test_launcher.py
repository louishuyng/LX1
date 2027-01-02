"""The step that puts new pictures of the launcher on the home page."""
import os
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.join(HERE, "pictures", "launcher.py")


class Launcher(unittest.TestCase):
    def test_a_picture_of_a_different_size_changes_nothing(self):
        media = os.path.join(HERE, "home", "media")

        def now():
            return {n: os.stat(os.path.join(media, n)).st_mtime_ns for n in os.listdir(media)}
        before = now()
        with tempfile.TemporaryDirectory() as folder:
            for look, size in (("dark", (1824, 1504)), ("light", (912, 752))):
                with open(os.path.join(folder, "launcher-%s.png" % look), "wb") as f:
                    f.write(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", *size))
            ran = subprocess.run([sys.executable, STEP, folder], capture_output=True, text=True)
            self.assertEqual(ran.returncode, 1)
            self.assertIn("launcher-light.png is 912 × 752, and has to be 1824 × 1504", ran.stderr)
        with tempfile.TemporaryDirectory() as folder:
            self.assertIn("has no launcher-dark.png", subprocess.run([sys.executable, STEP, folder], capture_output=True, text=True).stderr)
        self.assertEqual(now(), before)


if __name__ == "__main__":
    unittest.main()
