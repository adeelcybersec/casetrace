"""Refuse a request that is too large before Django reads it, and add the browser rules."""

from django.conf import settings

from .errors import error_response

MAX_SMALL_REQUEST = 1024 * 1024
# An upload also carries its form fields, so it may be a little larger than the file.
UPLOAD_MARGIN = 1024 * 1024


def limit_request_size(get_response):
    def middleware(request):
        is_api = request.path.startswith("/api/")
        limit = settings.MAX_FILE_BYTES + UPLOAD_MARGIN if is_api else MAX_SMALL_REQUEST
        if int(request.META.get("CONTENT_LENGTH") or 0) > limit:
            return error_response(400, "The file is too large.", {"file": "The file is too large."})
        return get_response(request)

    return middleware


# Only CaseTrace's own scripts may run. Images may also come from the file store's signed links
# (https:) and from photos chosen on this computer (blob:, data:).
CONTENT_POLICY = "; ".join(
    [
        "default-src 'self'",
        "script-src 'self'",
        "style-src 'self'",
        "img-src 'self' data: blob: https:",
        "connect-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ]
)
# CaseTrace never needs the camera, microphone, location or payment features.
FEATURE_POLICY = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"


def security_headers(get_response):
    def middleware(request):
        response = get_response(request)
        # The Swagger page, only for administrators while developing, needs its own script.
        if not request.path.startswith("/api/docs"):
            response.setdefault("Content-Security-Policy", CONTENT_POLICY)
        response.setdefault("Permissions-Policy", FEATURE_POLICY)
        return response

    return middleware
