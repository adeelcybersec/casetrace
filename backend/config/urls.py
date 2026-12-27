"""Every address of the application, in one place."""

from django.urls import include, path, re_path

from accounts import views as accounts
from cases import views as cases
from custody import views as custody

from . import errors, pages

api = [
    path("me", accounts.me),
    path("people", accounts.people),
    path("users", accounts.users),
    path("users/<uuid:user_id>", accounts.user_detail),
    path("dashboard", cases.dashboard),
    path("cases", cases.cases),
    path("cases/<int:case_id>", cases.case_detail),
    path("cases/<int:case_id>/members", cases.members),
    path("cases/<int:case_id>/reopen", cases.reopen),
    path("cases/<int:case_id>/custody", custody.custody_record),
]

urlpatterns = [
    path("api/", include(api)),
    path("accounts/", include("allauth.urls")),
    path("_allauth/", include("allauth.headless.urls")),
    # A mistyped data address must not receive the React page.
    re_path(r"^(api|accounts|_allauth|assets)/", errors.page_not_found),
    re_path(r"", pages.screens),
]

handler404 = errors.page_not_found
handler500 = errors.server_error
