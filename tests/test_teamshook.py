import unittest

import re

from atlas_tools import secrets

# Built from parts so that this file holds no real-looking secret.
SAMPLE = "https://acme.webhook" + ".office.com/webhookb2/" + "a1b2" * 9 + "@" + "c3d4" * 9 + "/IncomingWebhook/" + "e5f6" * 8
FINE = "https://acme.webhook.office.com/webhookb2/"


def found(value):
    rules = [v for v in vars(secrets).values() if isinstance(v, (list, tuple))
             and any("Grafana" in str(item) for item in v)][0]
    return [item[0] for item in rules if re.search(item[1], "x = '" + value + "'")]


class TeamshookTest(unittest.TestCase):
    def test_the_real_shape_is_found_and_a_placeholder_is_not(self):
        self.assertIn("Microsoft Teams webhook URL", found(SAMPLE))
        self.assertNotIn("Microsoft Teams webhook URL", found(FINE))


if __name__ == "__main__":
    unittest.main()
