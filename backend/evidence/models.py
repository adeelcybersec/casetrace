import uuid

from django.conf import settings
from django.db import models

from cases.models import Case


class EvidenceItem(models.Model):
    """What a physical item and a digital file have in common. It has no table of its own."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    case = models.ForeignKey(Case, models.PROTECT, related_name="%(class)ss")
    number = models.CharField(max_length=20)
    registered_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        constraints = [
            models.UniqueConstraint(fields=["case", "number"], name="%(class)s_number_once")
        ]


class Exhibit(EvidenceItem):
    """One physical item, such as a phone. It has no hash."""

    class Outcome(models.TextChoices):
        RETURNED = "RETURNED"
        KEPT = "KEPT"
        DISPOSED = "DISPOSED"

    kind = models.CharField(max_length=50)
    make_model = models.CharField(max_length=200)
    serial_number = models.CharField(max_length=200)
    received_from = models.CharField(max_length=200)
    condition = models.CharField(max_length=200)
    seal_number = models.CharField(max_length=200)
    storage_place = models.CharField(max_length=200)
    holder = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="held")
    held_since = models.DateTimeField()
    outcome = models.CharField(max_length=10, choices=Outcome, blank=True)
    outcome_note = models.CharField(max_length=200, blank=True)
    outcome_at = models.DateTimeField(null=True)


class DigitalFile(EvidenceItem):
    """A file that belongs to an exhibit. Only a file has a hash."""

    class Kind(models.TextChoices):
        PHOTO = "PHOTO"
        UPLOADED = "UPLOADED"
        OUTSIDE = "OUTSIDE"

    exhibit = models.ForeignKey(Exhibit, models.PROTECT, related_name="files")
    kind = models.CharField(max_length=10, choices=Kind)
    name = models.CharField(max_length=200)
    size = models.BigIntegerField()
    sha256 = models.CharField(max_length=64)
    # Both are empty for the other kind: an outside file has a tool, a stored file has a key.
    tool = models.CharField(max_length=200, blank=True)
    storage_key = models.CharField(max_length=200, blank=True)


class HashCheck(models.Model):
    """One later comparison of a file with the hash in its first custody entry."""

    file = models.ForeignKey(DigitalFile, models.PROTECT, related_name="hash_checks")
    sha256 = models.CharField(max_length=64)
    matches = models.BooleanField()
    reason = models.CharField(max_length=200, blank=True)
    checked_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    checked_at = models.DateTimeField(auto_now_add=True)


class Examination(models.Model):
    """What the examiner found in a file. The custody record holds the hash of the result."""

    file = models.ForeignKey(DigitalFile, models.PROTECT, related_name="examinations")
    summary = models.JSONField()
    result = models.JSONField()
    examined_by = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+")
    examined_at = models.DateTimeField(auto_now_add=True)
