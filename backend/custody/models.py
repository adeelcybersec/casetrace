from django.conf import settings
from django.db import models
from django.db.models import Q

from cases.models import Case
from evidence.models import Exhibit


class CustodyEntry(models.Model):
    """One line in the record of a case. Only append_entry() in services.py makes one."""

    case = models.ForeignKey(Case, models.PROTECT, related_name="entries")
    sequence = models.PositiveIntegerField()
    action = models.CharField(max_length=20)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    occurred_at = models.DateTimeField()
    details = models.JSONField()
    prev_hash = models.CharField(max_length=64)
    entry_hash = models.CharField(max_length=64)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["case", "sequence"], name="one_entry_per_number")
        ]


class Handover(models.Model):
    """A request to move an exhibit. The holder changes only when the receiver accepts."""

    class State(models.TextChoices):
        PENDING = "PENDING"
        ACCEPTED = "ACCEPTED"
        REJECTED = "REJECTED"
        CANCELLED = "CANCELLED"

    exhibit = models.ForeignKey(Exhibit, models.PROTECT, related_name="handovers")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="sent")
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="received")
    purpose = models.CharField(max_length=200)
    state = models.CharField(max_length=10, choices=State, default=State.PENDING)
    reason = models.CharField(max_length=500, blank=True)
    sent_at = models.DateTimeField(auto_now_add=True)
    answered_at = models.DateTimeField(null=True)
    reminded_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["exhibit"], condition=Q(state="PENDING"), name="one_pending_handover"
            )
        ]
