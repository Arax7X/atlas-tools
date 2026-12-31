import unittest

import re

from atlas_tools import secrets


class CloudKeyTest(unittest.TestCase):
    def test_each_is_found_and_a_short_stub_is_not(self):
        # Built from parts so that this file holds no real-looking key.
        samples = [
            "ya" + "29." + "a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2",
            "GO" + "CSPX-" + "a1B2a1B2a1B2a1B2a1B2a1B2a1B2",
            "da" + "pi" + "0a1b2c3d0a1b2c3d0a1b2c3d0a1b2c3d",
            "pu" + "l-" + "0a1b2c3d0a1b2c3d0a1b2c3d0a1b2c3d0a1b2c3d",
            "dp" + ".pt." + "a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B"
        ]
        names = ["Google OAuth access token", "Google OAuth client secret", "Databricks token", "Pulumi access token", "Doppler token"]
        rules = [value for value in vars(secrets).values() if isinstance(value, (list, tuple))
                 and any("Grafana" in str(item) for item in value)][0]

        def hits(text):
            return [item[0] for item in rules if re.search(item[1], text)]

        for sample, name in zip(samples, names):
            with self.subTest(name):
                self.assertIn(name, hits("x = " + sample))
                self.assertEqual(hits("x = " + sample[:10]), [])


if __name__ == "__main__":
    unittest.main()
