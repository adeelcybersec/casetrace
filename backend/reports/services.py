"""Rules for reports: versions, review and approval."""

import io

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from cases.models import Case, Role
from cases.permissions import lock_case, require_state
from cases.services import move_case
from config.errors import Conflict
from audit.services import record
from custody.services import append_entry
from evidence.models import Exhibit
from evidence.services import stored_copy
from notifications.services import notify, notify_all
from export.checkpoints import check_record, make_checkpoint, what_changed

from .models import Finding, Report, Review
from .pdf import report_pdf


@transaction.atomic
def start_version(case_id, author) -> Report:
    """Make a new draft. It begins with the text of the last version."""
    case = lock_case(case_id)
    require_state(case, Case.State.OPEN)
    last = case.reports.order_by("version").last()
    if last is None:
        report = Report.objects.create(case=case, version=1, author=author)
        Finding.objects.create(report=report, position=1)
        return report
    if last.state == Report.State.DRAFT:
        raise Conflict("There is already an unfinished version.")
    text = {name: getattr(last, name) for name in ("summary", "method", "limits")}
    report = Report.objects.create(case=case, version=last.version + 1, author=author, **text)
    findings = [{"text": one.text, "exhibit_id": one.exhibit_id} for one in last.findings.all()]
    save_findings(report, findings)
    return report


def save_findings(report: Report, findings: list[dict]) -> None:
    for position, finding in enumerate(findings, start=1):
        Finding.objects.create(report=report, position=position, **finding)


def lock_draft(report_id, user) -> Report:
    case = lock_case(Report.objects.get(pk=report_id).case_id)
    report = Report.objects.get(pk=report_id)  # read again, now that the case is locked
    if report.author != user:
        raise PermissionDenied("Only the author can change this version.")
    if report.state != Report.State.DRAFT:
        raise Conflict("This version cannot be changed any more.")
    require_state(case, Case.State.OPEN)
    return report


@transaction.atomic
def save_draft(report_id, user, *, summary, method, limits, findings) -> None:
    report = lock_draft(report_id, user)
    used = {one["exhibit_id"] for one in findings if one["exhibit_id"]}
    if Exhibit.objects.filter(pk__in=used, case_id=report.case_id).count() != len(used):
        raise ValidationError({"finding": "Choose evidence of this case."})
    report.summary, report.method, report.limits = summary, method, limits
    report.save()
    report.findings.all().delete()
    save_findings(report, findings)


@transaction.atomic
def send_for_review(report_id, user) -> None:
    report = lock_draft(report_id, user)
    findings = report.findings.all()
    missing = {
        "summary": "" if report.summary else "Write a summary.",
        "method": "" if report.method else "Write the method.",
        "limits": "" if report.limits else "Write what was not examined.",
        "finding": (
            ""
            if findings and all(one.text for one in findings)
            else "Write the finding, or remove it."
        ),
    }
    missing = {name: text for name, text in missing.items() if text}
    if missing:
        raise ValidationError(missing)
    report.state, report.sent_at = Report.State.IN_REVIEW, timezone.now()
    report.save()
    move_case(report.case, Case.State.IN_REVIEW)
    record(user, "REPORT_SENT", f"Report version {report.version} sent for review", report.case_id)
    managers = [one.user for one in report.case.members.filter(role=Role.MANAGER)]
    text = f"{user.name} sent the report of {report.case.number} for your review"
    notify_all(managers, user, "REPORT_SENT", text, f"/reports/{report.pk}/review")


def wrote_any_version(user, case_id) -> bool:
    """A new version starts as a copy, so every earlier author counts as an author."""
    return Report.objects.filter(case_id=case_id, author=user).exists()


def lock_reviewable(report_id, reviewer) -> Report:
    case = lock_case(Report.objects.get(pk=report_id).case_id)
    report = Report.objects.get(pk=report_id)  # read again, now that the case is locked
    if wrote_any_version(reviewer, case.pk):
        raise PermissionDenied("You cannot review a report that you wrote.")
    if report.state != Report.State.IN_REVIEW:
        raise Conflict("This version is not waiting for a review.")
    return report


def decide(report: Report, reviewer, decision: str, comment: str = "") -> None:
    report.state = decision
    report.save()
    Review.objects.create(report=report, reviewer=reviewer, decision=decision, comment=comment)


@transaction.atomic
def return_report(report_id, reviewer, comment: str) -> None:
    report = lock_reviewable(report_id, reviewer)
    decide(report, reviewer, Report.State.RETURNED, comment)
    move_case(report.case, Case.State.OPEN)
    summary = f"Report version {report.version} returned to its author"
    record(reviewer, "REPORT_RETURNED", summary, report.case_id)
    text = f"{reviewer.name} returned your report of {report.case.number}"
    notify(report.author, "REPORT_RETURNED", text, f"/cases/{report.case_id}/report")


@transaction.atomic
def approve_report(report_id, reviewer) -> None:
    """Approve, make the PDF, record its hash and sign a checkpoint, all together."""
    report = lock_reviewable(report_id, reviewer)
    record = check_record(report.case_id)
    if not record["valid"]:
        raise Conflict(what_changed(record))
    pdf = io.BytesIO(report_pdf(report, reviewer, timezone.now()))
    with stored_copy(report.case_id, pdf) as copy:
        report.pdf_key, report.pdf_sha256 = copy.storage_key, copy.sha256
        decide(report, reviewer, Report.State.APPROVED)
        move_case(report.case, Case.State.APPROVED)
        entry = append_entry(
            case_id=report.case_id,
            action="REPORT_APPROVED",
            actor=reviewer,
            details={"version": report.version, "sha256": copy.sha256},
        )
        make_checkpoint(entry)
    text = f"{reviewer.name} approved your report of {report.case.number}"
    notify(report.author, "REPORT_APPROVED", text, f"/cases/{report.case_id}")
