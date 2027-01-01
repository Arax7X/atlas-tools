import unittest

from atlas_tools import secrets

MADE_UP = "wJalrXUtnFEMI/K7MDENG/bPxRfiCY" + "Zq81LmNop2"


def kinds(line):
    return [kind for _, kind in secrets.find(line)]


class AwsSecretTests(unittest.TestCase):
    def test_in_the_usual_files(self):
        for line in ("aws_secret_access_key = " + MADE_UP, "AWS_SECRET_ACCESS_KEY=" + MADE_UP,
                     '"AwsSecretAccessKey": "' + MADE_UP + '"'):
            self.assertEqual(kinds(line), ["AWS secret access key"], line)

    def test_documentation_and_variables_pass(self):
        for line in ("aws_secret_access_key = wJalrXUtnFEMI/K7MDENG/bPxRfiCY" + "EXAMPLEKEY",
                     "AWS_SECRET_ACCESS_KEY=${{ secrets.AWS_SECRET_ACCESS_KEY }}"):
            self.assertEqual(kinds(line), [], line)


if __name__ == "__main__":
    unittest.main()
