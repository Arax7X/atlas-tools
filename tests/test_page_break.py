import unittest
from pathlib import Path

from atlas_tools import whitespace


class PageBreakTests(unittest.TestCase):
    def test_a_form_feed_line_stays(self):
        text = "page one\n\f\npage two\n"
        self.assertEqual(list(whitespace.problems(Path("COPYING"), text)), [])
        self.assertEqual(whitespace.clean(Path("COPYING"), text), text)


if __name__ == "__main__":
    unittest.main()
