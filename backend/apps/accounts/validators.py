"""Phone number helpers (Cameroon mobile numbers)."""

import re

from django.core.exceptions import ValidationError

# 9 digits starting with 6, with an optional +237 / 237 / 00237 prefix.
_PHONE_RE = re.compile(r"^(?:\+?237|00237)?(6\d{8})$")


def normalize_phone(value):
    """Return the number as +2376XXXXXXXX or raise a French ValidationError."""
    cleaned = re.sub(r"[\s.\-]", "", str(value or ""))
    match = _PHONE_RE.match(cleaned)
    if not match:
        raise ValidationError(
            "Numéro de téléphone invalide. Exemple : 6 77 12 34 56.", code="invalid_phone"
        )
    return f"+237{match.group(1)}"
