import unittest

from atlas_tools import secrets


class UrlPlaceholderTests(unittest.TestCase):
    def test_a_template_is_not_a_password(self):
        for value in ("%(password)s", "#{ENV['REDIS_PASSWORD']}"):
            line = "url = postgresql" + "://app:" + value + "@cache.acme.net/db"
            self.assertEqual(list(secrets.find(line)), [], value)


if __name__ == "__main__":
    unittest.main()
