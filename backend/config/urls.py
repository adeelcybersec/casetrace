"""Every address of the application, in one place."""

from django.urls import include, path, re_path

from accounts import views as accounts
from cases import views as cases
from custody import views as custody
from evidence import views as evidence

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
    path("cases/<int:case_id>/exhibits", evidence.exhibits),
    path("exhibits/<uuid:exhibit_id>", evidence.exhibit_detail),
    path("exhibits/<uuid:exhibit_id>/files", evidence.files),
    path("exhibits/<uuid:exhibit_id>/outside-files", evidence.outside_files),
    path("exhibits/<uuid:exhibit_id>/outcome", evidence.outcome),
    path("exhibits/<uuid:exhibit_id>/handovers", custody.send),
    path("handovers", custody.my_handovers),
    path("handovers/<int:handover_id>/accept", custody.accept),
    path("handovers/<int:handover_id>/reject", custody.reject),
    path("handovers/<int:handover_id>/cancel", custody.cancel),
    path("files/<uuid:file_id>/hash-checks", evidence.hash_checks),
    path("files/<uuid:file_id>/link", evidence.file_link),
    path("local-files/<str:token>", evidence.local_file),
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
