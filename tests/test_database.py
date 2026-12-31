import unittest

from atlas_tools.secrets import find


class DatabasePasswordTests(unittest.TestCase):
    def test_a_password_in_a_connection_address_is_reported(self):
        url = "DATABASE_URL=postgres://admin:" + "S3cretPass9" + "@db.internal:5432/prod"
        self.assertEqual(list(find(url)), [(1, "database password")])

    def test_driver_tls_and_password_only_addresses_are_reported(self):
        for start in ("postgresql+psycopg2://admin:", "mysql+pymysql://admin:", "mariadb://admin:",
                      "rediss://admin:", "amqps://admin:", "redis://:"):
            url = start + "S3cretPass9" + "@db.internal:6379/0"
            self.assertEqual(list(find(url)), [(1, "database password")], start)

    def test_local_development_addresses_are_left_alone(self):
        for host in ("localhost", "127.0.0.1", "db"):
            url = "postgres://admin:" + "S3cretPass9" + f"@{host}:5432/app"
            self.assertEqual(list(find(url)), [], host)
