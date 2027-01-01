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


@unittest.skipIf(os.name == "nt", "Windows reports a closed pipe differently")
class ClosedPipeTests(unittest.TestCase):
    def test_a_reader_that_stops_early_is_not_an_error(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.py").write_text("x = 1   \\n")
            read, write = os.pipe()
            os.close(read)
            try:
                done = atlas(folder, "check", ".", stdout=write)
            finally:
                os.close(write)
        self.assertEqual((done.returncode, done.stderr), (141, b""))


if __name__ == "__main__":
    unittest.main()
