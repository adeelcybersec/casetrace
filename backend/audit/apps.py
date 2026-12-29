from django.apps import AppConfig
from django.contrib.auth.signals import user_logged_in, user_logged_out


def logged_in(sender, request, user, **kwargs):
    from .services import record

    record(user, "LOGIN", f"{user.name or user.email} logged in")


def logged_out(sender, request, user, **kwargs):
    from .services import record

    if user is not None:
        record(user, "LOGOUT", f"{user.name or user.email} logged out")


class AuditConfig(AppConfig):
    name = "audit"

    def ready(self):
        # The test client logs in with force_login, which sends this signal as well.
        user_logged_in.connect(logged_in, dispatch_uid="audit-login")
        user_logged_out.connect(logged_out, dispatch_uid="audit-logout")
