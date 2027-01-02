import unittest

from atlas_tools.secrets import find


def address(user, password, host):
    return "postgresql" + f"://{user}:{password}@{host}:5432/app"


class ExamplePasswords(unittest.TestCase):
    def test_a_word_standing_in_for_a_password_is_left_alone(self):
        for word in ("password", "PASSWORD", "changeme", "xxxx"):
            self.assertEqual(list(find(address("user", word, "db.acme.net"))), [], word)

    def test_a_default_login_of_a_container_is_left_alone(self):
        self.assertEqual(list(find(address("postgres", "postgres", "postgres"))), [])

    def test_the_same_login_on_a_real_server_is_reported(self):
        self.assertEqual(list(find(address("postgres", "postgres", "db.acme.net"))),
                         [(1, "database password")])

    def test_another_password_on_a_service_name_is_reported(self):
        self.assertEqual(list(find(address("admin", "Zk3vQ9aLm", "postgres"))),
                         [(1, "database password")])


if __name__ == "__main__":
    unittest.main()
