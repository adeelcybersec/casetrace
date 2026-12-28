"""Every error leaves the server in one shape: a plain message, a reference and the wrong fields."""

import logging
import secrets

from django.core.exceptions import SuspiciousOperation
from django.http import Http404, JsonResponse
from rest_framework.exceptions import APIException, Throttled, ValidationError
from rest_framework.views import set_rollback

logger = logging.getLogger("casetrace")

SERVER_ERROR = "Something went wrong. Please try again."
MESSAGES = {
    401: "Please log in.",
    403: "Your role does not allow this.",
    404: "This page does not exist.",
    405: "This is not possible at this address.",
}


class Conflict(APIException):
    """The request is correct, but the present state does not allow it."""

    status_code = 409


class SaveFailed(APIException):
    """Something outside our rules failed, such as the file storage."""

    status_code = 500


def new_reference() -> str:
    return secrets.token_hex(3).upper()


def error_response(status: int, message: str, fields=None, reference=None) -> JsonResponse:
    body = {"message": message, "reference": reference or new_reference()}
    if fields:
        body["fields"] = fields
    return JsonResponse(body, status=status)


def first_messages(detail) -> dict:
    """Keep one plain message for each wrong field."""
    if not isinstance(detail, dict):
        return {}
    return {name: first_text(value) for name, value in detail.items()}


def first_text(value) -> str:
    while isinstance(value, list | dict):
        value = next((one for one in (value.values() if isinstance(value, dict) else value) if one))
    return str(value)


def answer_error(error: Exception, context) -> JsonResponse:
    """Django REST Framework calls this for every exception in a view."""
    set_rollback()
    if isinstance(error, Http404):
        return error_response(404, MESSAGES[404])
    if isinstance(error, ValidationError):
        fields = first_messages(error.detail)
        message = "Please correct the marked fields." if fields else first_text(error.detail)
        return error_response(400, message, fields)
    if isinstance(error, Throttled):
        return error_response(429, "Too many checks in a short time. Try again in a minute.")
    if isinstance(error, SuspiciousOperation):  # too much text or too many fields
        return error_response(400, "The request is too large or has a wrong form.")
    if isinstance(error, APIException):
        # A rule gives its own sentence. Otherwise the standard one for this code is used.
        own_text = error.detail != error.default_detail
        message = str(error.detail) if own_text else MESSAGES.get(error.status_code, SERVER_ERROR)
        response = error_response(error.status_code, message)
        if error.status_code == 401:
            response["WWW-Authenticate"] = "Session"
        return response
    reference = new_reference()
    logger.error("Unexpected error, reference %s", reference, exc_info=error)
    return error_response(500, SERVER_ERROR, reference=reference)


def page_not_found(request, exception=None):
    return error_response(404, MESSAGES[404])


def server_error(request):
    return error_response(500, SERVER_ERROR)
