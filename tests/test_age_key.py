import unittest

from atlas_tools.secrets import find


class VendorKeyTest(unittest.TestCase):
    def test_it_is_found_and_a_short_stub_is_not(self):
        # Built from parts so that this file holds no real-looking key.
        sample = "AGE-SECRET-KEY-1" + "QPZRY9X8GF" * 5 + "2TVDW0S3"
        self.assertIn((1, "age secret key"), list(find("x = " + sample)))
        self.assertEqual(list(find("x = " + sample[:12])), [])


if __name__ == "__main__":
    unittest.main()
