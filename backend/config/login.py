"""How a request proves who sent it."""

from rest_framework.authentication import SessionAuthentication


class SessionLogin(SessionAuthentication):
    """Django's session login. With this header Django REST Framework answers 401, not 403."""

    def authenticate_header(self, request):
        return "Session"
