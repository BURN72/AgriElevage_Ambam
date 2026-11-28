#!/usr/bin/env python3
"""Point d'entrée de la ligne de commande Django."""

import os
import sys


def main() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:  # pragma: no cover - environnement mal installé
        raise ImportError(
            "Django est introuvable. Avez-vous activé le virtualenv "
            "et installé requirements-dev.txt ?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
