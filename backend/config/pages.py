"""Send the built React page for every address that is not data."""

from django.conf import settings
from django.http import FileResponse
from django.views.decorators.csrf import ensure_csrf_cookie

from .errors import page_not_found


@ensure_csrf_cookie
def screens(request):
    page = settings.FRONTEND_DIST / "index.html"
    return FileResponse(page.open("rb")) if page.exists() else page_not_found(request)
