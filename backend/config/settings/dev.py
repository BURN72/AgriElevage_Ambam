"""Environnement de développement local (``python manage.py runserver``)."""

from .base import *  # noqa: F403

DEBUG = True

# WhiteNoise prévient si le dossier des fichiers statiques n'existe pas encore.
STATIC_ROOT.mkdir(parents=True, exist_ok=True)  # noqa: F405
