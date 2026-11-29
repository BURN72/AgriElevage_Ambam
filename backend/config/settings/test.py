"""Test settings: fast and isolated (no external service)."""

from decouple import config

from .base import *  # noqa: F401,F403

SECRET_KEY = "test-secret-key-not-for-production"
DEBUG = False

# SQLite in memory unless TEST_DATABASE_URL is set (e.g. in CI with PostgreSQL).
import dj_database_url  # noqa: E402

DATABASES = {
    "default": dj_database_url.parse(
        config("TEST_DATABASE_URL", default="sqlite://:memory:"),
    )
}

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
