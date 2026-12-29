"""Every address of the application, in one place."""

from django.conf import settings
from django.urls import include, path, re_path

from accounts import views as accounts
from audit import views as audit
from cases import views as cases
from custody import views as custody
from evidence import views as evidence
from export import views as export
from notifications import views as notifications
from organizations import views as organizations
from reports import views as reports
from tasks import views as tasks

from . import errors, pages

api = [
    path("me", accounts.me),
    path("people", accounts.people),
    path("users", accounts.users),
    path("users/<uuid:user_id>", accounts.user_detail),
    path("organization", organizations.my_organization),
    path("organization/members/<uuid:user_id>", organizations.member),
    path("organizations", organizations.organizations),
    path("organizations/<int:organization_id>/join", organizations.join),
    path("join-requests/<int:request_id>/accept", organizations.accept),
    path("join-requests/<int:request_id>/refuse", organizations.refuse),
    path("organization/invitations", organizations.invitations),
    path(
        "invitations/<int:invitation_id>/accept",
        organizations.answer_invitation,
        {"answer": "accept"},
    ),
    path(
        "invitations/<int:invitation_id>/decline",
        organizations.answer_invitation,
        {"answer": "decline"},
    ),
    path("me/settings", accounts.my_settings),
    path("notifications", notifications.NotificationList.as_view()),
    path("notifications/read", notifications.read_many),
    path("notifications/<int:notice_id>/read", notifications.read),
    path("dashboard", cases.dashboard),
    path("audit", audit.AuditLog.as_view()),
    path("cases", cases.CaseList.as_view()),
    path("cases/<int:case_id>", cases.case_detail),
    path("cases/<int:case_id>/members", cases.members),
    path("cases/<int:case_id>/reopen", cases.reopen),
    path("cases/<int:case_id>/custody", custody.custody_record),
    path("cases/<int:case_id>/exhibits", evidence.exhibits),
    path("evidence", evidence.EvidenceList.as_view()),
    path("exhibits/<uuid:exhibit_id>", evidence.exhibit_detail),
    path("exhibits/<uuid:exhibit_id>/files", evidence.files),
    path("exhibits/<uuid:exhibit_id>/outside-files", evidence.outside_files),
    path("exhibits/<uuid:exhibit_id>/outcome", evidence.outcome),
    path("exhibits/<uuid:exhibit_id>/handovers", custody.send),
    path("handovers", custody.my_handovers),
    path("handovers/<int:handover_id>/accept", custody.accept),
    path("handovers/<int:handover_id>/reject", custody.reject),
    path("handovers/<int:handover_id>/cancel", custody.cancel),
    path("cases/<int:case_id>/notes", cases.notes),
    path("cases/<int:case_id>/tasks", tasks.tasks),
    path("tasks/<int:task_id>", tasks.task_detail),
    path("cases/<int:case_id>/reports", reports.reports),
    path("reports/<int:report_id>", reports.report_detail),
    path("reports/<int:report_id>/send", reports.send),
    path("reports/<int:report_id>/approve", reports.approve),
    path("reports/<int:report_id>/return", reports.return_to_author),
    path("reports/<int:report_id>/pdf", reports.pdf),
    path("cases/<int:case_id>/closing", export.closing),
    path("cases/<int:case_id>/close", export.close),
    path("cases/<int:case_id>/export", export.export),
    path("files/<uuid:file_id>/hash-checks", evidence.hash_checks),
    path("files/<uuid:file_id>/link", evidence.file_link),
    path("local-files/<str:token>", evidence.local_file),
]

urlpatterns = [
    path("api/", include(api)),
    path("accounts/", include("allauth.urls")),
    # We do not use these. One of them sets a password without an emailed link.
    re_path(r"^_allauth/browser/v1/account/", errors.page_not_found),
    path("_allauth/", include("allauth.headless.urls")),
    # A mistyped data address must not receive the React page.
    re_path(r"^(api|accounts|_allauth|assets)/", errors.page_not_found),
    re_path(r"", pages.screens),
]

if settings.API_DOCS:
    from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

    from .api_docs import describe

    describe()

    # Before the rule that refuses unknown api/ addresses.
    urlpatterns[:0] = [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="api-docs"),
    ]

handler404 = errors.page_not_found
handler500 = errors.server_error
