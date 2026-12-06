import importlib
import os
import sys
import unittest
from unittest.mock import patch


def _reload_settings(env_overrides):
    cleaned = {
        k: v
        for k, v in os.environ.items()
        if k
        not in {
            "DATABASE_URL",
            "REDIS_URL",
            "CELERY_BROKER_URL",
            "CELERY_RESULT_BACKEND",
            "EMAIL_HOST_USER",
            "EMAIL_HOST_PASSWORD",
            "PGDATABASE",
            "PGUSER",
            "PGPASSWORD",
            "PGHOST",
            "PGPORT",
        }
    }
    cleaned.update({"SECRET_KEY": "test-secret-key-for-ci", **env_overrides})
    with patch.dict(os.environ, cleaned, clear=True):
        if "aenir_web.settings" in sys.modules:
            del sys.modules["aenir_web.settings"]
        return importlib.import_module("aenir_web.settings")


class SettingsAndCeleryConfigTests(unittest.TestCase):
    def test_missing_db_and_email_env_falls_back_safely(self):
        settings = _reload_settings({})
        self.assertIsInstance(settings.DATABASES["default"], dict)
        self.assertEqual(settings.DATABASES["default"]["ENGINE"], "django.db.backends.sqlite3")
        self.assertEqual(settings.MAILERS["default"]["OPTIONS"]["username"], "")
        self.assertEqual(settings.MAILERS["default"]["OPTIONS"]["password"], "")
        self.assertEqual(settings.CELERY_BROKER_URL, "memory://")

    def test_database_url_parses_with_encoded_credentials(self):
        settings = _reload_settings(
            {"DATABASE_URL": "postgresql://app_user:p%40ss%2Fword@postgres.railway.internal:5433/railway"}
        )
        db = settings.DATABASES["default"]
        self.assertEqual(db["ENGINE"], "django.db.backends.postgresql")
        self.assertEqual(db["NAME"], "railway")
        self.assertEqual(db["USER"], "app_user")
        self.assertEqual(db["PASSWORD"], "p@ss/word")
        self.assertEqual(db["HOST"], "postgres.railway.internal")
        self.assertEqual(db["PORT"], "5433")

    def test_celery_reads_redis_url_when_configured(self):
        settings = _reload_settings({"REDIS_URL": "redis://default:secret@redis.railway.internal:6379/0"})
        self.assertEqual(settings.CELERY_BROKER_URL, "redis://default:secret@redis.railway.internal:6379/0")
        self.assertEqual(settings.CELERY_RESULT_BACKEND, "redis://default:secret@redis.railway.internal:6379/0")
        self.assertTrue(settings.CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP)


if __name__ == "__main__":
    unittest.main()
