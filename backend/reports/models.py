from django.conf import settings
from django.db import models

from cases.models import Case
from evidence.models import Exhibit


class Report(models.Model):
    """One version of a case's report. An approved or returned version never changes."""

    class State(models.TextChoices):
        DRAFT = "DRAFT"
        IN_REVIEW = "IN_REVIEW"
        APPROVED = "APPROVED"
        RETURNED = "RETURNED"

    case = models.ForeignKey(Case, models.PROTECT, related_name="reports")
    version = models.PositiveIntegerField()
    author = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="reports")
    state = models.CharField(max_length=10, choices=State, default=State.DRAFT)
    summary = models.TextField(blank=True)
    method = models.TextField(blank=True)
    limits = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True)
    pdf_key = models.CharField(max_length=200, blank=True)
    pdf_sha256 = models.CharField(max_length=64, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["case", "version"], name="one_report_per_version")
        ]


class Finding(models.Model):
    report = models.ForeignKey(Report, models.PROTECT, related_name="findings")
    position = models.PositiveIntegerField()
    text = models.TextField(blank=True)
    exhibit = models.ForeignKey(Exhibit, models.PROTECT, related_name="findings", null=True)

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["report", "position"], name="one_finding_per_position")
        ]


class Review(models.Model):
    report = models.OneToOneField(Report, models.PROTECT, related_name="review")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="reviews")
    decision = models.CharField(max_length=10, choices=Report.State)
    comment = models.TextField(blank=True)
    decided_at = models.DateTimeField(auto_now_add=True)
