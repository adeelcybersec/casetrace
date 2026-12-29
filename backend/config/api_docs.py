"""Tell the Swagger page which input each address takes.

Most views are functions, so Swagger cannot guess their input. This file adds it from
outside, so the views stay unchanged. The list views are DRF classes, and Swagger reads their
serializer, filters and pages by itself. It is loaded only while developing (settings.API_DOCS).
"""

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, extend_schema_view

from accounts import views as accounts
from cases import views as cases
from custody import views as custody
from evidence import views as evidence
from export import views as export
from notifications import views as notifications
from organizations import views as organizations
from reports import views as reports
from tasks import views as tasks

# view: (method, input checked from the body)
BODIES = [
    (accounts.me, "PATCH", accounts.NameInput),
    (accounts.users, "POST", accounts.NewUserInput),
    (accounts.user_detail, "PATCH", accounts.ChangeUserInput),
    (cases.members, "POST", cases.MemberInput),
    (cases.reopen, "POST", cases.ReasonInput),
    (cases.notes, "POST", cases.NoteInput),
    (custody.send, "POST", custody.HandoverInput),
    (custody.reject, "POST", custody.RejectionInput),
    (evidence.exhibits, "POST", evidence.ExhibitInput),
    (evidence.files, "POST", evidence.FileInput),
    (evidence.outside_files, "POST", evidence.OutsideFileInput),
    (evidence.hash_checks, "POST", evidence.TypedHashInput),
    (evidence.outcome, "POST", evidence.OutcomeInput),
    (reports.report_detail, "PUT", reports.DraftInput),
    (reports.return_to_author, "POST", reports.CommentInput),
    (tasks.tasks, "POST", tasks.TaskInput),
    (tasks.task_detail, "POST", tasks.TaskUpdateInput),
    (accounts.my_settings, "PATCH", accounts.SettingsInput),
    (organizations.my_organization, "POST", organizations.OrganizationInput),
    (organizations.join, "POST", organizations.JoinInput),
    (organizations.accept, "POST", organizations.RoleInput),
    (organizations.member, "PATCH", organizations.RoleInput),
    (organizations.invitations, "POST", organizations.InviteInput),
    (notifications.read_many, "POST", notifications.ReadInput),
]

# Addresses with no input. They are listed so that Swagger shows them without a warning.
OTHERS = [
    accounts.people,
    cases.dashboard,
    cases.case_detail,
    custody.custody_record,
    custody.my_handovers,
    custody.accept,
    custody.cancel,
    evidence.exhibit_detail,
    evidence.file_link,
    evidence.local_file,
    export.closing,
    export.close,
    export.export,
    reports.reports,
    reports.send,
    reports.approve,
    reports.pdf,
    organizations.organizations,
    organizations.refuse,
    organizations.answer_invitation,
    notifications.read,
]


def describe() -> None:
    # First every address gets "no body, a JSON answer". Then the ones with input get their input.
    everyone = OTHERS + [view for view, _, _ in BODIES]
    for view in everyone:
        extend_schema(request=None, responses=OpenApiTypes.OBJECT)(view)
    for view, method, body in BODIES:
        extend_schema(methods=[method], request=body, responses=OpenApiTypes.OBJECT)(view)
    # Opening a case takes NewCaseInput, not the list's row serializer.
    opening = extend_schema(request=cases.NewCaseInput, responses=OpenApiTypes.OBJECT)
    extend_schema_view(post=opening)(cases.CaseList)
