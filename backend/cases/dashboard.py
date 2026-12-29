"""What a person sees first: their open cases and what is waiting for them."""

from collections import Counter
from datetime import date

from django.utils import timezone

from audit.services import entries
from custody.handovers import waiting_for, waits_too_long
from evidence.models import Exhibit
from reports.models import Report
from tasks.services import open_tasks_of

from .models import Case, Role


def cases_of(user):
    """Only the cases this person belongs to, newest first."""
    mine = Case.objects.filter(members__user=user)
    return mine.prefetch_related("members__user", "exhibits").order_by("-pk")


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
        is_manager = case.members.filter(user=user, role=Role.MANAGER).exists()
        if last.state == Report.State.IN_REVIEW and is_manager:
            text = f"Review the report by {last.author.name}"
            tasks.append(task("REVIEW", text, case, last.sent_at, report_id=last.pk))
        if last.state == Report.State.RETURNED and last.author == user:
            text = f"Correct the report returned by {last.review.reviewer.name}"
            since = last.review.decided_at
            tasks.append(task("RETURNED_REPORT", text, case, since, report_id=last.pk))
    return tasks


def tasks_of(user) -> list[dict]:
    return handover_tasks(user) + report_tasks(user)


def last_months(count: int = 12) -> list[str]:
    """The names of the last months, oldest first, such as "2026-07"."""
    today = timezone.localdate()
    months = []
    for back in range(count - 1, -1, -1):
        year, month = divmod(today.year * 12 + today.month - 1 - back, 12)
        months.append(f"{year}-{month + 1:02d}")
    return months


def per_month(times, months: list[str]) -> list[int]:
    counted = Counter(timezone.localtime(one).strftime("%Y-%m") for one in times)
    return [counted[month] for month in months]


def overview(user) -> dict:
    """Figures for the charts. Every number comes from the cases this person belongs to."""
    mine = Case.objects.filter(members__user=user)
    states = Counter(mine.values_list("state", flat=True))
    exhibits = Exhibit.objects.filter(case__in=mine)
    months = last_months()
    tasks = list(open_tasks_of(user))
    return {
        "case_count": sum(states.values()),
        "by_state": {state: states[state] for state in Case.State.values},
        "by_priority": dict(Counter(mine.values_list("priority", flat=True))),
        "exhibit_count": exhibits.count(),
        "held_by_me": exhibits.filter(holder=user, outcome="").count(),
        "open_task_count": len(tasks),
        "late_task_count": sum(1 for one in tasks if one.deadline < date.today()),
        "months": months,
        "cases_per_month": per_month(mine.values_list("created_at", flat=True), months),
        "exhibits_per_month": per_month(exhibits.values_list("created_at", flat=True), months),
        "my_tasks": tasks[:6],
        "activity": list(entries(mine.values("pk"))[:8]),
    }
