import hashlib
import json

from django.db import transaction
from django.utils import timezone

from audit.services import record

from .models import Case, CustodyEntry
from .summaries import summary

GENESIS = "0" * 64


def canonical(payload: dict) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def entry_payload(entry) -> dict:
    return {
        "v": 1,
        "case": str(entry.case_id),
        "sequence": entry.sequence,
        "action": entry.action,
        "actor": str(entry.actor_id),
        "occurred_at": entry.occurred_at.isoformat(timespec="microseconds"),
        "details": entry.details,
        "prev_hash": entry.prev_hash,
    }


def person(user) -> dict:
    """The name is stored with the ID, so a later change of name does not alter the record."""
    return {"id": str(user.pk), "name": user.name}


@transaction.atomic
def append_entry(*, case_id, action, actor, details=None) -> CustodyEntry:
    # Locking the case row serialises writers, so a chain can never fork.
    Case.objects.select_for_update().get(pk=case_id)
    last = CustodyEntry.objects.filter(case_id=case_id).order_by("-sequence").first()
    entry = CustodyEntry(
        case_id=case_id,
        sequence=last.sequence + 1 if last else 1,
        action=action,
        actor=actor,
        occurred_at=timezone.now(),
        details=details or {},
        prev_hash=last.entry_hash if last else GENESIS,
    )
    entry.entry_hash = hashlib.sha256(canonical(entry_payload(entry))).hexdigest()
    entry.save(force_insert=True)
    record(actor, action, summary(entry), case_id)
    return entry


def verify_chain(case_id) -> dict:
    prev, expected = GENESIS, 1
    for e in CustodyEntry.objects.filter(case_id=case_id).order_by("sequence"):
        digest = hashlib.sha256(canonical(entry_payload(e))).hexdigest()
        if e.sequence != expected or e.prev_hash != prev or e.entry_hash != digest:
            return {"valid": False, "broken_at": e.sequence}
        prev, expected = e.entry_hash, expected + 1
    return {"valid": True, "count": expected - 1, "head": prev}
