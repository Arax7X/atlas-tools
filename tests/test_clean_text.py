import importlib.util
from pathlib import Path
import unittest

module_path = Path(__file__).parents[1] / "python" / "clean_text.py"
spec = importlib.util.spec_from_file_location("clean_text", module_path)
clean_text = importlib.util.module_from_spec(spec)
spec.loader.exec_module(clean_text)


class CleanTextTests(unittest.TestCase):
    def test_normalizes_line_endings(self):
        self.assertEqual(
            clean_text.clean_text("one\r\ntwo\rthree\r\n"),
            "one\ntwo\nthree\n",
        )

    def test_removes_trailing_whitespace(self):
        self.assertEqual(clean_text.clean_text("one  \ntwo\t\n"), "one\ntwo\n")


if __name__ == "__main__":
    unittest.main()
