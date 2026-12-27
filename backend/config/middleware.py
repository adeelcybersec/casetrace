"""Refuse a request that is too large before Django reads it."""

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
