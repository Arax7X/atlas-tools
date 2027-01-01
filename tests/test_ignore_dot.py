import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from atlas_tools.cli import main


class IgnoreDotTests(unittest.TestCase):
    def test_a_leading_dot_slash(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "vendor").mkdir()
            (Path(folder) / "vendor" / "a.py").write_text("x = 1 \n", encoding="utf-8")
            for glob in ("./vendor", "./vendor/", "./a.py"):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(main(["check", folder, "--ignore", glob]), 0, glob)


if __name__ == "__main__":
    unittest.main()
