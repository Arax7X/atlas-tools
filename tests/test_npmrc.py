import unittest

from atlas_tools import secrets


def kinds(line):
    return [kind for _, kind in secrets.find(line)]


class NpmrcTests(unittest.TestCase):
    def test_a_token_for_a_registry(self):
        line = "//registry.acme.net/npm/:_authToken" + "=" + "made-up-" * 3
        self.assertEqual(kinds(line), ["npm auth token"])

    def test_a_variable_passes(self):
        self.assertEqual(kinds("//registry.npmjs.org/:_authToken" + "=${NPM_TOKEN}"), [])


if __name__ == "__main__":
    unittest.main()
