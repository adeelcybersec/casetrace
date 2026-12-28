"""One page for all examinations: where a person can add a file, and what was found so far."""

from django.db.models import Prefetch

from cases.models import Case, CaseMember
from cases.permissions import WORKERS

from .models import DigitalFile, Examination, Exhibit


def working_cases(user):
    """Open cases in which this person may add evidence."""
    mine = CaseMember.objects.filter(user=user, role__in=WORKERS)
    return Case.objects.filter(pk__in=mine.values("case"), state=Case.State.OPEN)


def open_cases(user) -> list[dict]:
    cases = working_cases(user).order_by("-pk")
    return [{"id": one.pk, "name": f"{one.number} {one.title}"} for one in cases]


def open_items(user) -> list[dict]:
    """Items to which this person can add a file."""
    items = Exhibit.objects.filter(case__in=working_cases(user), outcome="").select_related("case")
    return [
        {"id": str(one.pk), "name": f"{one.case.number} / {one.number} {one.make_model}"}
        for one in items.order_by("-created_at")
    ]


def file_line(file: DigitalFile, working: set[int]) -> dict:
    last = next(iter(file.examinations.all()), None)
    summary = last.summary if last else {}
    return {
        "id": str(file.pk),
        "name": file.name,
        "number": file.number,
        "exhibit_id": str(file.exhibit_id),
        "case_id": file.case_id,
        "case_number": file.case.number,
        "examined": last is not None,
        "can_examine": file.case_id in working,
        "alert_count": summary.get("alert_count", 0),
        "deleted": summary.get("deleted", 0),
    }


def files_to_examine(user) -> list[dict]:
    """Every stored file of this person's cases, the newest first. Photos of items are left out."""
    mine = CaseMember.objects.filter(user=user).values("case")
    files = DigitalFile.objects.filter(case__in=mine, kind=DigitalFile.Kind.UPLOADED)
    newest = Examination.objects.defer("result").order_by("-pk")
    found = files.select_related("case").prefetch_related(Prefetch("examinations", newest))
    working = set(working_cases(user).values_list("pk", flat=True))
    return [file_line(one, working) for one in found.order_by("-created_at")]
