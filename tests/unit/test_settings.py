import unittest
from unittest.mock import patch
import pytest
from app.settings import DatabaseSettings


@pytest.mark.unit
class DatabaseSettingsTestCases(unittest.TestCase):

    def test_db_url_is_built_from_environment_variables(self):
        env = {"DB_HOST": "db.example", "DB_PORT": "6543", "DB_USERNAME": "svc", "DB_PASSWORD": "secret",
               "DB_NAME": "smsdb"}
        with patch.dict("os.environ", env):
            settings = DatabaseSettings()

        self.assertEqual("postgresql+psycopg2://svc:secret@db.example:6543/smsdb", settings.db_url)

    def test_explicit_db_url_is_used_as_is(self):
        with patch.dict("os.environ", {"DB_URL": "postgresql://u:p@h:1/d", "DB_HOST": "ignored"}):
            settings = DatabaseSettings()

        self.assertEqual("postgresql://u:p@h:1/d", settings.db_url)
