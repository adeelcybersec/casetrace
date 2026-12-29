from django.conf import settings
from django.db import models

from cases.models import Case


class Task(models.Model):
    """One piece of investigation work. It is planning, not evidence, so it can change."""

    class Status(models.TextChoices):
        TO_DO = "TO_DO"
        IN_PROGRESS = "IN_PROGRESS"
        DONE = "DONE"

    case = models.ForeignKey(Case, models.PROTECT, related_name="tasks")
    title = models.CharField(max_length=200)
    details = models.TextField(blank=True)
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="tasks")
    priority = models.CharField(max_length=10, choices=Case.Priority, default=Case.Priority.MEDIUM)
    deadline = models.DateField()
    status = models.CharField(max_length=12, choices=Status, default=Status.TO_DO)
    # The method and the tool make the work repeatable by someone else.
    method = models.TextField(blank=True)
    tool = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    done_at = models.DateTimeField(null=True)

    class Meta:
        indexes = [models.Index(fields=["assignee", "status", "deadline"])]
