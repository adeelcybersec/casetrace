"""What a person sees first: their open cases and what is waiting for them."""

from django.db.models import Q

from custody.handovers import waiting_for, waits_too_long

from reports.models import Report

from .models import Case, Role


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
    tasks = []
    for one in waiting_for(user):
        text = "Confirm that you received"
        if waits_too_long(one):
            text = "Waiting more than 24 hours: confirm that you received"
        number = one.exhibit.number
        tasks.append(task("HANDOVER", text, one.exhibit.case, one.sent_at, exhibit_number=number))
    return tasks


def report_tasks(user) -> list[dict]:
    """Reports this person must review, and their own reports that came back."""
    tasks = []
    for case in Case.objects.filter(members__user=user, reports__isnull=False).distinct():
        last = case.reports.select_related("author").order_by("version").last()
        is_reviewer = case.members.filter(user=user, role=Role.REVIEWER).exists()
        if last.state == Report.State.IN_REVIEW and is_reviewer:
            text = f"Review the report by {last.author.name}"
            tasks.append(task("REVIEW", text, case, last.sent_at, report_id=last.pk))
        if last.state == Report.State.RETURNED and last.author == user:
            text = f"Correct the report returned by {last.review.reviewer.name}"
            since = last.review.decided_at
            tasks.append(task("RETURNED_REPORT", text, case, since, report_id=last.pk))
    return tasks


def tasks_of(user) -> list[dict]:
    return handover_tasks(user) + report_tasks(user)
