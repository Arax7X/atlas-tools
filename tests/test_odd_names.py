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


@unittest.skipUnless(sys.platform == "linux", "other systems refuse such a name")
class NameThatIsNotUtf8Tests(unittest.TestCase):
    def test_summary_still_counts_the_file(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(os.fsdecode(os.fsencode(folder) + b"/caf\\xe9.py")).write_text("x = 1\\n")
            subprocess.run(["git", "init", "-q", folder], check=True)
            subprocess.run(["git", "-C", folder, "add", "-A"], check=True)
            done = atlas(folder, "summary", ".", LC_ALL="C.UTF-8")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(b"Tracked files: 1", done.stdout)


if __name__ == "__main__":
    unittest.main()
