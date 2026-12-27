from django.conf import settings
from django.db import models


class Case(models.Model):
    class State(models.TextChoices):
        DRAFT = "DRAFT"
        OPEN = "OPEN"
        IN_REVIEW = "IN_REVIEW"
        APPROVED = "APPROVED"
        CLOSED = "CLOSED"

    # Empty only for a moment: the number is made from the row's ID, which the database gives.
    number = models.CharField(max_length=20, unique=True, null=True)
    title = models.CharField(max_length=200)
    authority = models.CharField(max_length=200)
    state = models.CharField(max_length=10, choices=State, default=State.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)


class Role(models.TextChoices):
    LEAD = "LEAD"
    INVESTIGATOR = "INVESTIGATOR"
    REVIEWER = "REVIEWER"


class CaseMember(models.Model):
    case = models.ForeignKey(Case, models.PROTECT, related_name="members")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="memberships")
    role = models.CharField(max_length=12, choices=Role)
    added_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["case", "user"], name="one_role_per_person_per_case")
        ]


class Note(models.Model):
    """A note cannot be edited or deleted, so there is no address for that."""

    case = models.ForeignKey(Case, models.PROTECT, related_name="notes")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    exhibit = models.ForeignKey("evidence.Exhibit", models.PROTECT, related_name="+", null=True)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
