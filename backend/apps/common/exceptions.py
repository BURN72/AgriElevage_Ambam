"""Uniform error format: {"error": {"code", "message", "details"}}."""

from rest_framework import exceptions
from rest_framework.views import exception_handler

# HTTP status -> (code, French message). A None message means "use the exception detail".
_BY_STATUS = {
    400: ("validation_error", "Les données envoyées sont invalides."),
    401: ("authentication_failed", None),
    403: ("permission_denied", "Vous n'avez pas le droit de faire cela."),
    404: ("not_found", "Élément introuvable."),
    405: ("method_not_allowed", "Cette méthode n'est pas autorisée."),
    429: ("throttled", "Trop de tentatives. Réessayez dans quelques instants."),
}


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    code, message = _BY_STATUS.get(response.status_code, ("error", "Une erreur est survenue."))
    details = {}

    if isinstance(exc, exceptions.NotAuthenticated):
        code, message = "not_authenticated", "Vous devez vous connecter."
    elif isinstance(exc, exceptions.ValidationError):
        data = response.data
        details = data if isinstance(data, dict) else {"non_field_errors": data}
    elif message is None:
        message = str(getattr(exc, "detail", "Authentification impossible."))

    response.data = {"error": {"code": code, "message": message, "details": details}}
    return response
