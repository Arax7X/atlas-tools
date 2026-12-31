import unittest

from atlas_tools.secrets import find

SAMPLE = {
 "GitLab token": "glpat-" + "a1B2" * 5,
 "Discord webhook": "https://discord.com/api/webhooks/123456789012345678/" + "a1B2" * 17,
 "SendGrid key": "SG." + "a1B2c3" * 3 + "a1B2" + "." + "a1B2c3D4e" * 4 + "a1B2c3D",
 "PyPI token": "pypi-AgE" + "a1B2" * 15,
 "Shopify token": "shpat_" + "0123456789abcdef" * 2,
 "DigitalOcean token": "dop_v1_" + "0123456789abcdef" * 4,
 "Hugging Face token": "hf_" + "a1B2" * 9,
 "Telegram bot token": "123456789:AA" + "a1B2c" * 6 + "a1B",
}


class TokenTests(unittest.TestCase):
    def test_each_kind_of_token_is_named(self):
        for name, sample in SAMPLE.items():
            self.assertIn((1, name), list(find("x = " + sample)), name)
