"""Organizations keep teams apart. A person belongs to at most one, and sees only its people."""

from django.conf import settings
from django.db import models


class Organization(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class OrgRole(models.TextChoices):
    OWNER = "OWNER", "Owner"
    MANAGER = "MANAGER", "Case manager"
    MEMBER = "MEMBER", "Team member"


class Membership(models.Model):
    # One to one: a person is in one organization only, so data can never mix between two.
    user = models.OneToOneField(settings.AUTH_USER_MODEL, models.PROTECT, related_name="membership")
    organization = models.ForeignKey(Organization, models.PROTECT, related_name="memberships")
    role = models.CharField(max_length=10, choices=OrgRole)
    joined_at = models.DateTimeField(auto_now_add=True)


class JoinRequest(models.Model):
    """A person asks to join (REQUEST), or the owner invites a person (INVITE)."""

    class Kind(models.TextChoices):
        REQUEST = "REQUEST", "Asked to join"
        INVITE = "INVITE", "Invited"

    class State(models.TextChoices):
        PENDING = "PENDING", "Waiting"
        ACCEPTED = "ACCEPTED", "Accepted"
        REFUSED = "REFUSED", "Refused"
        WITHDRAWN = "WITHDRAWN", "No longer needed"

    kind = models.CharField(max_length=10, choices=Kind, default=Kind.REQUEST)
    organization = models.ForeignKey(Organization, models.PROTECT, related_name="requests")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="join_requests")
    # The role an invited person gets on accepting. A request gets its role from the owner.
    role = models.CharField(max_length=10, choices=OrgRole, blank=True)
    message = models.CharField(max_length=300, blank=True)
    state = models.CharField(max_length=10, choices=State, default=State.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, models.PROTECT, null=True, related_name="+"
    )
    decided_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "user"],
                condition=models.Q(state="PENDING"),
                name="one_waiting_request",
            )
        ]
