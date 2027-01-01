import unittest

from atlas_tools import secrets


def kinds(address):
    return [kind for _, kind in secrets.find("url = " + address)]


class UrlPasswordTests(unittest.TestCase):
    def test_a_password_in_a_web_address(self):
        for scheme in ("https", "http", "ftp", "smtp"):
            address = scheme + "://deploy:" + "Sup3rS3cret@git.acme.net/x.git"
            self.assertEqual(kinds(address), ["password in a URL"], address)

    def test_examples_templates_and_ports_pass(self):
        for rest in ("user:" + "password@git.acme.net", "deploy:" + "Sup3rS3cret@example.com",
                     "deploy:" + "Sup3rS3cret@localhost:8080", "u:" + "${TOKEN_VALUE}@acme.net",
                     "acme.net:8443/a@b", "git@github.com/acme/x"):
            self.assertEqual(kinds("https://" + rest), [], rest)


if __name__ == "__main__":
    unittest.main()
