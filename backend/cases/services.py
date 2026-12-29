"""Rules for cases and their people."""

from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from accounts.models import User
from config.errors import Conflict
from custody.services import append_entry, person
from notifications.services import notify_all
from organizations.services import can_open_cases, organization_id_of

from .models import Case, CaseMember, Note, Role
from .permissions import ACTIVE_STATES, lock_case, require_state


def people_to_add(ids, organization_id) -> list[User]:
    """Only active, named people of the case's own organization can join a case.

    Names, because custody entries keep them for ever. The organization, because one
    organization must never see or reach another one's cases.
    """
    if organization_id is None:
        raise PermissionDenied("Join an organization first.")
    found = User.objects.filter(
        pk__in=ids, is_active=True, membership__organization_id=organization_id
    )
    found = [user for user in found if user.name]
    if len(found) != len(set(ids)):
        raise ValidationError(
            {"user": "Choose active people of your organization who have a name."}
        )
    return found


def require_can_open(user: User) -> None:
    if not can_open_cases(user):
        raise PermissionDenied("Ask the owner of your organization to make you a case manager.")


@transaction.atomic
def open_case(
    manager: User, *, title, authority, investigators, analysts, description="", **choices
) -> Case:
    require_can_open(manager)
    if not manager.name:
        raise Conflict("Give your name before you open a case.")
    chosen = [manager.pk, *investigators, *analysts]
    if len(chosen) != len(set(chosen)):
        raise ValidationError("One person can have only one role in a case.")
    team = [(manager, Role.MANAGER)]
    organization_id = organization_id_of(manager)
    team += [(user, Role.INVESTIGATOR) for user in people_to_add(investigators, organization_id)]
    team += [(user, Role.ANALYST) for user in people_to_add(analysts, organization_id)]

    state = Case.State.OPEN if investigators else Case.State.DRAFT
    case = Case.objects.create(
        organization_id=organization_id,
        title=title,
        authority=authority,
        state=state,
        description=description,
        **choices,
    )
    case.number = f"CT-{case.created_at.year}-{case.pk:04d}"
    case.save()
    for user, role in team:
        CaseMember.objects.create(case=case, user=user, role=role, added_by=manager)
    people = [person(user) | {"role": role.value} for user, role in team]
    details = {"number": case.number, "title": title, "authority": authority, "people": people}
    append_entry(case_id=case.pk, action="CASE_OPENED", actor=manager, details=details)
    text = f"{manager.name} added you to case {case.number}: {title}"
    notify_all([user for user, _ in team], manager, "ADDED_TO_CASE", text, f"/cases/{case.pk}")
    return case


@transaction.atomic
def add_member(case_id, manager: User, *, user, role) -> CaseMember:
    case = lock_case(case_id)
    require_state(case, Case.State.DRAFT, *ACTIVE_STATES)
    [new_person] = people_to_add([user], case.organization_id)
    if case.members.filter(user=new_person).exists():
        raise Conflict("This person already has a role in the case.")
    member = CaseMember.objects.create(case=case, user=new_person, role=role, added_by=manager)
    if role == Role.INVESTIGATOR and case.state == Case.State.DRAFT:
        move_case(case, Case.State.OPEN)
    details = person(new_person) | {"role": role}
    append_entry(case_id=case.pk, action="MEMBER_ADDED", actor=manager, details=details)
    text = f"{manager.name} added you to case {case.number}: {case.title}"
    notify_all([new_person], manager, "ADDED_TO_CASE", text, f"/cases/{case.pk}")
    return member


def move_case(case: Case, state: str) -> None:
    """Change the state. The caller has already locked the case and checked the rule."""
    case.state = state
    case.save()


@transaction.atomic
def reopen_case(case_id, manager: User, reason: str) -> Case:
    case = lock_case(case_id)
    require_state(case, Case.State.APPROVED, Case.State.CLOSED)
    move_case(case, Case.State.OPEN)
    append_entry(case_id=case.pk, action="CASE_REOPENED", actor=manager, details={"reason": reason})
    return case


@transaction.atomic
def add_note(case_id, author: User, *, text: str, exhibit) -> Note:
    case = lock_case(case_id)
    require_state(case, Case.State.OPEN)
    if exhibit and not case.exhibits.filter(pk=exhibit).exists():
        raise ValidationError({"exhibit": "Choose evidence of this case."})
    return Note.objects.create(case=case, author=author, text=text, exhibit_id=exhibit)
