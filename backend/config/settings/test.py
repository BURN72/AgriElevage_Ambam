"""Environnement des tests automatisés (pytest, local et CI).

Base SQLite en mémoire : aucune base PostgreSQL n'est nécessaire pour la
suite de tests. Pour tester le comportement réel de PostgreSQL, renseigner
``TEST_DATABASE_URL``.
"""

# ruff: noqa: F405
from .base import *  # noqa: F403

DEBUG = False

DATABASES = {
    "default": dj_database_url.config(  # noqa: F405
        default=config(
            "TEST_DATABASE_URL", default=f"sqlite:///{BASE_DIR / 'test_db.sqlite3'}"
        ),  # noqa: F405
        conn_max_age=0,
    )
}

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# WhiteNoise est inutile en test (pas de collecte de fichiers statiques).
MIDDLEWARE = [m for m in MIDDLEWARE if "whitenoise" not in m]

# Les limitations de débit restent actives mais avec des seuils élevés,
# pour tester leur déclenchement sans ralentir la suite.
REST_FRAMEWORK = {  # noqa: F405
    **REST_FRAMEWORK,  # noqa: F405
    "DEFAULT_THROTTLE_RATES": {
        "anon": "1000/min",
        "user": "1000/min",
        "login": "1000/min",
        "register": "1000/hour",
    },
}

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

MEDIA_ROOT = BASE_DIR / "test_media"  # noqa: F405
