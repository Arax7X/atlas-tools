import unittest

from atlas_tools import secrets


class UrlAtSignTests(unittest.TestCase):
    def test_a_password_with_an_at_sign(self):
        line = "mongodb" + "://admin:P@ssw0rd123@cluster0.acme.net/db"
        self.assertEqual([kind for _, kind in secrets.find(line)], ["database password"])

    def test_a_local_database_still_passes(self):
        for password in ("s3cretpw", "P@ssw0rd123"):
            line = "postgres" + "://u:" + password + "@localhost/x"
            self.assertEqual(list(secrets.find(line)), [], password)


if __name__ == "__main__":
    unittest.main()
