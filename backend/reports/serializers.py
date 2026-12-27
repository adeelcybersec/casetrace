"""The input that the report addresses accept, and the data they return."""

from rest_framework import serializers

from accounts.serializers import person_data
from config.inputs import required_text

from .models import Report

MAX_TEXT = 20_000


def draft_text() -> serializers.CharField:
    """A draft may be unfinished, so its text may be empty."""
    return serializers.CharField(max_length=MAX_TEXT, allow_blank=True)


class FindingInput(serializers.Serializer):
    text = draft_text()
    exhibit_id = serializers.CharField(allow_blank=True)

    def validate_exhibit_id(self, value):
        return serializers.UUIDField().run_validation(value) if value else None


class DraftInput(serializers.Serializer):
    summary = draft_text()
    method = draft_text()
    limits = draft_text()
    findings = FindingInput(many=True, max_length=50)


class CommentInput(serializers.Serializer):
    comment = required_text("Say what should be corrected.", max_length=5000)


def review_data(report: Report) -> dict | None:
    review = getattr(report, "review", None)
    if review is None:
        return None
    return {
        "reviewer": review.reviewer.name,
        "decision": review.decision,
        "comment": review.comment,
    }


def report_data(report: Report) -> dict:
    findings = [
        {"text": one.text, "exhibit_id": str(one.exhibit_id or "")} for one in report.findings.all()
    ]
    return {
        "id": report.pk,
        "case_id": report.case_id,
        "version": report.version,
        "author": person_data(report.author),
        "state": report.state,
        "summary": report.summary,
        "method": report.method,
        "limits": report.limits,
        "findings": findings,
        "review": review_data(report),
    }
