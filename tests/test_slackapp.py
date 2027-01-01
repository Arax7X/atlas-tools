import unittest

import re

from atlas_tools import secrets

# Built from parts so that this file holds no real-looking secret.
SAMPLE = "xapp" + "-1-A0B1C2D3E4-1234567890123-" + "a1b2" * 16
FINE = "xapp-1-example"


def found(value):
    rules = [v for v in vars(secrets).values() if isinstance(v, (list, tuple))
             and any("Grafana" in str(item) for item in v)][0]
    return [item[0] for item in rules if re.search(item[1], "x = '" + value + "'")]


class SlackappTest(unittest.TestCase):
    def test_the_real_shape_is_found_and_a_placeholder_is_not(self):
        self.assertIn("Slack app token", found(SAMPLE))
        self.assertNotIn("Slack app token", found(FINE))


if __name__ == "__main__":
    unittest.main()
