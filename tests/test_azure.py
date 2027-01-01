import unittest

import re

from atlas_tools import secrets

# Built from parts so that this file holds no real-looking secret.
SAMPLE = "AccountKey" + "=" + "a1B2" * 21 + "=="
FINE = "AccountKey=$KEY"


def found(value):
    rules = [v for v in vars(secrets).values() if isinstance(v, (list, tuple))
             and any("Grafana" in str(item) for item in v)][0]
    return [item[0] for item in rules if re.search(item[1], "x = '" + value + "'")]


class AzureTest(unittest.TestCase):
    def test_the_real_shape_is_found_and_a_placeholder_is_not(self):
        self.assertIn("Azure storage account key", found(SAMPLE))
        self.assertNotIn("Azure storage account key", found(FINE))


if __name__ == "__main__":
    unittest.main()
