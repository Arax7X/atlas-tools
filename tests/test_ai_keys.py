import unittest

import re

from atlas_tools import secrets


class AiKeyTest(unittest.TestCase):
    def test_each_is_found_and_a_short_stub_is_not(self):
        # Built from parts so that this file holds no real-looking key.
        samples = [
            "gs" + "k_" + "a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2",
            "r8" + "_" + "a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a1B2a"
        ]
        names = ["Groq API key", "Replicate API token"]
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
