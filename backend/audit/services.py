"""The audit log. Every app calls record(), and nothing else writes to the table.

The summary never holds a password, a note, report text or file content: only who, what and which.
"""

from .models import AuditEntry


def record(actor, action: str, summary: str, case_id=None) -> AuditEntry:
    return AuditEntry.objects.create(actor=actor, action=action, summary=summary, case_id=case_id)


def entries(case_ids=None):
    """The newest first. With case_ids, only entries of those cases."""
    found = AuditEntry.objects.select_related("actor", "case").order_by("-at", "-pk")
    return found if case_ids is None else found.filter(case_id__in=case_ids)
