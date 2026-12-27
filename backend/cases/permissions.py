"""Who may use a case, and when. Every address of a case goes through get_case_for."""

from rest_framework.exceptions import NotFound, PermissionDenied

from config.errors import Conflict

from .models import Case, CaseMember, Role

EVERYONE = (Role.LEAD, Role.INVESTIGATOR, Role.REVIEWER)
WORKERS = (Role.LEAD, Role.INVESTIGATOR)
LEAD_ONLY = (Role.LEAD,)
REVIEWER_ONLY = (Role.REVIEWER,)

# The case states in which evidence can still move, although new evidence may be refused.
ACTIVE_STATES = (Case.State.OPEN, Case.State.IN_REVIEW, Case.State.APPROVED)


def get_case_for(user, case_id, roles) -> Case:
    """Return the case. An outsider gets 404, and a member with another role gets 403."""
    member = CaseMember.objects.filter(case_id=case_id, user=user).select_related("case").first()
    if member is None:
        raise NotFound("This page does not exist.")
    if member.role not in roles:
        raise PermissionDenied("Your role in this case does not allow this.")
    member.case.my_role = member.role
    return member.case


def leads_a_case(user) -> bool:
    return CaseMember.objects.filter(user=user, role=Role.LEAD).exists()


def lock_case(case_id) -> Case:
    """Lock the case until the transaction ends, so that two people cannot change it together."""
    return Case.objects.select_for_update().get(pk=case_id)


def require_state(case: Case, *states) -> None:
    if case.state not in states:
        raise Conflict("This is not possible in the present state of the case.")
