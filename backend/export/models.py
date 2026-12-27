from django.db import models

from cases.models import Case


class Checkpoint(models.Model):
    """A signed note of how many entries a chain had, and the hash of the last one."""

    case = models.ForeignKey(Case, models.PROTECT, related_name="checkpoints")
    reason = models.CharField(max_length=20)
    entry_count = models.PositiveIntegerField()
    last_hash = models.CharField(max_length=64)
    made_at = models.DateTimeField()
    signature = models.CharField(max_length=128)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["case", "entry_count"], name="one_checkpoint_per_entry")
        ]
