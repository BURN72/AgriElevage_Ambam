"""Uniform error format: {"error": {"code", "message", "details"}}."""

from rest_framework import exceptions
from rest_framework.views import exception_handler

_CODES = {
    exceptions.ValidationError: ("validation_error", "Les données envoyées sont invalides."),
    exceptions.NotAuthenticated: ("not_authenticated", "Vous devez vous connecter."),
    exceptions.AuthenticationFailed: ("authentication_failed", None),
    exceptions.PermissionDenied: ("permission_denied", "Vous n'avez pas le droit de faire cela."),
    exceptions.NotFound: ("not_found", "Élément introuvable."),
    exceptions.Throttled: ("throttled", "Trop de tentatives. Réessayez dans quelques instants."),
}


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    code, message = "error", "Une erreur est survenue."
    for exc_class, (exc_code, exc_message) in _CODES.items():
        if isinstance(exc, exc_class):
            code, message = exc_code, exc_message
            break

    details = {}
    if isinstance(exc, exceptions.ValidationError):
        details = (
            response.data
            if isinstance(response.data, dict)
            else {"non_field_errors": response.data}
        )
    elif message is None or code == "error":
        message = str(getattr(exc, "detail", message))
    if message is None:
        message = "Authentification impossible."

    response.data = {"error": {"code": code, "message": message, "details": details}}
    return response
