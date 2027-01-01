import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def atlas(folder, *arguments, stdout=subprocess.PIPE, **settings):
    return subprocess.run(
        [sys.executable, "-m", "atlas_tools", *arguments], cwd=folder, stdout=stdout, stderr=subprocess.PIPE,
        env={**os.environ, "PYTHONPATH": str(ROOT), **settings}, timeout=60)


class NarrowOutputTests(unittest.TestCase):
    def test_a_file_name_the_output_cannot_hold_is_still_reported(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "\\u0141ukasz.py").write_text("x = 1   \\n")
            for extra in ([], ["--github"]):
                done = atlas(folder, "check", ".", *extra, PYTHONIOENCODING="cp1252")
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertIn(b"\\u0141ukasz.py", done.stdout)


if __name__ == "__main__":
    unittest.main()
