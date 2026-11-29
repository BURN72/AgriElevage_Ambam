"""Environnement de production (Render + Neon)."""

from decouple import Csv, config

from .base import *  # noqa: F403
from .base import SECRET_KEY

DEBUG = False

# Refuse de démarrer avec une clé secrète absente ou faible.
if len(SECRET_KEY) < 32 or SECRET_KEY.startswith("changez"):
    raise RuntimeError("SECRET_KEY de production absente ou trop faible (32 caractères minimum).")

CSRF_TRUSTED_ORIGINS = config("CSRF_TRUSTED_ORIGINS", default="", cast=Csv())

# Neon impose TLS.
DATABASES["default"].setdefault("OPTIONS", {}).setdefault("sslmode", "require")  # noqa: F405

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
# La sonde de santé de Render appelle en HTTP simple : on la laisse joignable.
SECURE_REDIRECT_EXEMPT = [r"^api/health/$"]
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
