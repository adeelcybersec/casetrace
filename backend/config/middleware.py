"""Refuse a request that is too large before Django reads it, and add the browser rules."""

from urllib.parse import urlsplit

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


def file_store_sources() -> str:
    """The file store's signed links, which show evidence photos. Its host and buckets below it."""
    if settings.STORAGE_BACKEND != "r2" or not settings.R2_ENDPOINT:
        return ""
    host = urlsplit(settings.R2_ENDPOINT).netloc
    return f" https://{host} https://*.{host}"


def content_policy() -> str:
    """Only CaseTrace's own scripts may run. Photos chosen on this computer are blob: or data:."""
    return "; ".join(
        [
            "default-src 'self'",
            "script-src 'self'",
            "style-src 'self'",
            "img-src 'self' data: blob:" + file_store_sources(),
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
            response.setdefault("Content-Security-Policy", content_policy())
        response.setdefault("Permissions-Policy", FEATURE_POLICY)
        return response

    return middleware
