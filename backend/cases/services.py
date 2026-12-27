"""Rules for cases and their people."""

from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from accounts.models import User
from config.errors import Conflict
from custody.services import append_entry, person

from .models import Case, CaseMember, Note, Role
from .permissions import ACTIVE_STATES, lock_case, require_state


def people_to_add(ids) -> list[User]:
    """Only active people with a name can join, because custody entries keep names for ever."""
    found = [user for user in User.objects.filter(pk__in=ids, is_active=True) if user.name]
    if len(found) != len(set(ids)):
        raise ValidationError({"user": "Choose active people who have given their name."})
    return found


def require_can_open(user: User) -> None:
    if not user.can_create_cases:
        raise PermissionDenied("Ask an administrator to allow you to open cases.")


@transaction.atomic
def open_case(lead: User, *, title, authority, investigators, reviewers) -> Case:
    require_can_open(lead)
    if not lead.name:
        raise Conflict("Give your name before you open a case.")
    chosen = [lead.pk, *investigators, *reviewers]
    if len(chosen) != len(set(chosen)):
        raise ValidationError("One person can have only one role in a case.")
    team = [(lead, Role.LEAD)]
    team += [(user, Role.INVESTIGATOR) for user in people_to_add(investigators)]
    team += [(user, Role.REVIEWER) for user in people_to_add(reviewers)]

    state = Case.State.OPEN if investigators else Case.State.DRAFT
    case = Case.objects.create(title=title, authority=authority, state=state)
    case.number = f"CT-{case.created_at.year}-{case.pk:04d}"
    case.save()
    for user, role in team:
        CaseMember.objects.create(case=case, user=user, role=role, added_by=lead)
    people = [person(user) | {"role": role.value} for user, role in team]
    details = {"number": case.number, "title": title, "authority": authority, "people": people}
    append_entry(case_id=case.pk, action="CASE_OPENED", actor=lead, details=details)
    return case


@transaction.atomic
def add_member(case_id, lead: User, *, user, role) -> CaseMember:
    case = lock_case(case_id)
    require_state(case, Case.State.DRAFT, *ACTIVE_STATES)
    [new_person] = people_to_add([user])
    if case.members.filter(user=new_person).exists():
        raise Conflict("This person already has a role in the case.")
    member = CaseMember.objects.create(case=case, user=new_person, role=role, added_by=lead)
    if role == Role.INVESTIGATOR and case.state == Case.State.DRAFT:
        move_case(case, Case.State.OPEN)
    details = person(new_person) | {"role": role}
    append_entry(case_id=case.pk, action="MEMBER_ADDED", actor=lead, details=details)
    return member


def move_case(case: Case, state: str) -> None:
    """Change the state. The caller has already locked the case and checked the rule."""
    case.state = state
    case.save()


@transaction.atomic
def reopen_case(case_id, lead: User, reason: str) -> Case:
    case = lock_case(case_id)
    require_state(case, Case.State.APPROVED, Case.State.CLOSED)
    move_case(case, Case.State.OPEN)
    append_entry(case_id=case.pk, action="CASE_REOPENED", actor=lead, details={"reason": reason})
    return case


@transaction.atomic
def add_note(case_id, author: User, *, text: str, exhibit) -> Note:
    case = lock_case(case_id)
    require_state(case, Case.State.OPEN)
    if exhibit and not case.exhibits.filter(pk=exhibit).exists():
        raise ValidationError({"exhibit": "Choose evidence of this case."})
    return Note.objects.create(case=case, author=author, text=text, exhibit_id=exhibit)
