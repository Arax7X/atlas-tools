import unittest

import re

from atlas_tools import secrets


class PlatformKeyTest(unittest.TestCase):
    def test_each_is_found_and_a_short_stub_is_not(self):
        # Built from parts so that this file holds no real-looking key.
        samples = [
            "dc" + "kr_pat_" + "a1B2a1B2a1B2a1B2a1B2a1B2a1B",
            "ru" + "bygems_" + "0a1b2c3d0a1b2c3d0a1b2c3d0a1b2c3d0a1b2c3d0a1b2c3d",
            "gl" + "rt-" + "a1B2a1B2a1B2a1B2a1B2",
            "nf" + "p_" + "a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2",
            "sb" + "p_" + "0a1b2c3d0a1b2c3d0a1b2c3d0a1b2c3d0a1b2c3d",
            "ps" + "cale_tkn_" + "a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2"
        ]
        names = ["Docker Hub access token", "RubyGems API key", "GitLab runner token", "Netlify access token", "Supabase access token", "PlanetScale token"]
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
