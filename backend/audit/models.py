from django.conf import settings
from django.db import models


class AuditEntry(models.Model):
    """One thing a person did. No address changes or deletes an entry."""

    actor = models.ForeignKey(settings.AUTH_USER_MODEL, models.PROTECT, related_name="+", null=True)
    action = models.CharField(max_length=30)
    summary = models.CharField(max_length=300)
    case = models.ForeignKey("cases.Case", models.PROTECT, related_name="+", null=True)
    at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["-at"]), models.Index(fields=["case", "-at"])]
