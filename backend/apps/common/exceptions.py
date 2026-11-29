"""Format d'erreur uniforme de l'API.

Toute réponse d'erreur a la forme :

{ "error": { "code": "...", "message": "...", "details": {...} } }

Voir docs/03-architecture.md, section « Format d'erreur uniforme ».
"""

from django.utils.translation import gettext as _
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler

DEFAULT_MESSAGES = {
    status.HTTP_400_BAD_REQUEST: _("Les données envoyées sont invalides."),
    status.HTTP_401_UNAUTHORIZED: _(
        "Authentification requise. Vos jetons sont expirés ou invalides."
    ),
    status.HTTP_403_FORBIDDEN: _("Vous n'avez pas les droits nécessaires pour cette action."),
    status.HTTP_404_NOT_FOUND: _("La ressource demandée est introuvable."),
    status.HTTP_405_METHOD_NOT_ALLOWED: _("Méthode non autorisée pour cette ressource."),
    status.HTTP_429_TOO_MANY_REQUESTS: _("Trop de requêtes. Réessayez plus tard."),
    status.HTTP_500_INTERNAL_SERVER_ERROR: _("Une erreur interne est survenue."),
    status.HTTP_501_NOT_IMPLEMENTED: _("Cette fonctionnalité n'est pas encore disponible."),
    status.HTTP_503_SERVICE_UNAVAILABLE: _("Service temporairement indisponible."),
}

CODE_BY_STATUS = {
    status.HTTP_400_BAD_REQUEST: "validation_error",
    status.HTTP_401_UNAUTHORIZED: "authentication_failed",
    status.HTTP_403_FORBIDDEN: "permission_denied",
    status.HTTP_404_NOT_FOUND: "not_found",
    status.HTTP_405_METHOD_NOT_ALLOWED: "method_not_allowed",
    status.HTTP_429_TOO_MANY_REQUESTS: "too_many_requests",
    status.HTTP_500_INTERNAL_SERVER_ERROR: "server_error",
    status.HTTP_501_NOT_IMPLEMENTED: "not_implemented",
    status.HTTP_503_SERVICE_UNAVAILABLE: "service_unavailable",
}


def _is_validation_error(data) -> bool:
    if not isinstance(data, dict):
        return False
    if "detail" in data and len(data) == 1:
        return False
    return True


def custom_exception_handler(exc, context):
    """Ramène toutes les erreurs au format ``{"error": {...}}`` en français."""
    response = exception_handler(exc, context)
    if response is None:
        return None

    status_code = response.status_code
    code = CODE_BY_STATUS.get(status_code, "error")
    message = DEFAULT_MESSAGES.get(status_code, _("Une erreur est survenue."))
    details = {}

    if isinstance(exc, exceptions.NotAuthenticated):
        code = "not_authenticated"
        message = _("Vous devez vous connecter.")
    elif isinstance(exc, exceptions.AuthenticationFailed):
        code = "authentication_failed"

    data = response.data
    if isinstance(data, dict):
        if "detail" in data and not isinstance(exc, exceptions.NotAuthenticated):
            message = str(data["detail"])
        elif _is_validation_error(data):
            details = data
        elif "detail" not in data:
            details = {"non_field_errors": [str(v) for v in data.values()]}
    elif isinstance(data, list):
        details = {"non_field_errors": [str(v) for v in data]}

<<<<<<< HEAD
    payload = {"code": code, "message": message, "details": details}

    return Response({"error": payload}, status=status_code)
=======
    return Response(
        {"error": {"code": code, "message": message, "details": details}},
        status=status_code,
    )
>>>>>>> 9eead0782887389d5c6c3ca962dd8abd70c1ef79
