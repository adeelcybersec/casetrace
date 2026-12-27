"""What a person sees first: their open cases and what is waiting for them."""

from django.db.models import Q

from custody.handovers import waiting_for

from .models import Case


def cases_of(user):
    """Only the cases this person belongs to, newest first."""
    mine = Case.objects.filter(members__user=user)
    return mine.prefetch_related("members__user", "exhibits").order_by("-pk")


def search_cases(user, search: str):
    matches = Q(number__icontains=search) | Q(title__icontains=search)
    matches |= Q(exhibits__serial_number__icontains=search)
    return cases_of(user).filter(matches).distinct()


def task(kind: str, text: str, case: Case, since, *, exhibit_number=None, report_id=None) -> dict:
    return {
        "kind": kind,
        "text": text,
        "exhibit_number": exhibit_number,
        "case_id": case.pk,
        "case_number": case.number,
        "since": since,
        "report_id": report_id,
    }


def handover_tasks(user) -> list[dict]:
    text = "Confirm that you received"
    return [
        task("HANDOVER", text, one.exhibit.case, one.sent_at, exhibit_number=one.exhibit.number)
        for one in waiting_for(user)
    ]


def tasks_of(user) -> list[dict]:
    return handover_tasks(user)
