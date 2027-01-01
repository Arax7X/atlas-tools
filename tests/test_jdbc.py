import unittest

import re

from atlas_tools import secrets

# Built from parts so that this file holds no real-looking secret.
SAMPLE = "jdbc:postgresql://db/app?user=a&pass" + "word=hunter2x"
FINE = "jdbc:postgresql://db/app?user=a&password=${DB_PASSWORD}"


def found(value):
    rules = [v for v in vars(secrets).values() if isinstance(v, (list, tuple))
             and any("Grafana" in str(item) for item in v)][0]
    return [item[0] for item in rules if re.search(item[1], "x = '" + value + "'")]


class JdbcTest(unittest.TestCase):
    def test_the_real_shape_is_found_and_a_placeholder_is_not(self):
        self.assertIn("Password in a JDBC URL", found(SAMPLE))
        self.assertNotIn("Password in a JDBC URL", found(FINE))


if __name__ == "__main__":
    unittest.main()
