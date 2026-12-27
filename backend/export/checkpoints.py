"""Signed checkpoints. They show that a chain was rebuilt, even when every hash in it fits."""

from django.utils import timezone

from custody.models import CustodyEntry
from custody.services import canonical, verify_chain

from .comparison import changed_item
from .models import Checkpoint
from .signing import is_signed, sign

# After each of these entries a checkpoint is signed at once.
SIGNED_ACTIONS = ("REPORT_APPROVED", "CASE_CLOSED")


def checkpoint_payload(checkpoint: Checkpoint) -> dict:
    return {
        "v": 1,
        "case": str(checkpoint.case_id),
        "reason": checkpoint.reason,
        "entry_count": checkpoint.entry_count,
        "last_hash": checkpoint.last_hash,
        "made_at": checkpoint.made_at.isoformat(timespec="microseconds"),
    }


def make_checkpoint(entry: CustodyEntry) -> Checkpoint:
    """Sign the chain up to this entry, which must be the last one."""
    checkpoint = Checkpoint(
        case_id=entry.case_id,
        reason=entry.action,
        entry_count=entry.sequence,
        last_hash=entry.entry_hash,
        made_at=timezone.now(),
    )
    checkpoint.signature = sign(canonical(checkpoint_payload(checkpoint))).hex()
    checkpoint.save()
    return checkpoint


def check_checkpoints(case_id) -> dict:
    """Compare each checkpoint with the entry it was made for, in both directions."""
    entries = {one.sequence: one for one in CustodyEntry.objects.filter(case_id=case_id)}
    signed = {}
    for one in Checkpoint.objects.filter(case_id=case_id):
        real = is_signed(canonical(checkpoint_payload(one)), one.signature)
        signed[one.entry_count] = one.last_hash if real else None
    needed = {number for number, one in entries.items() if one.action in SIGNED_ACTIONS}
    for number in sorted(needed | signed.keys()):
        entry = entries.get(number)
        if entry is None or signed.get(number) != entry.entry_hash:
            return {"valid": False, "broken_at": number}
    return {"valid": True}


def check_closing(case_id) -> dict:
    """Nothing may follow the closing of a case except the entry that reopens it."""
    before = None
    for entry in CustodyEntry.objects.filter(case_id=case_id).order_by("sequence"):
        if before == "CASE_CLOSED" and entry.action != "CASE_REOPENED":
            return {"valid": False, "broken_at": entry.sequence}
        before = entry.action
    return {"valid": True}


def check_record(case_id) -> dict:
    """The full check that every screen and rule uses. It stops at the first problem."""
    for check in (verify_chain, check_checkpoints, check_closing):
        result = check(case_id)
        if not result["valid"]:
            return result
    item = changed_item(case_id)
    return {"valid": False, "changed_item": item} if item else {"valid": True}


def what_changed(record: dict) -> str:
    """One sentence about a record that did not pass check_record."""
    if "changed_item" in record:
        return f"{record['changed_item']} does not match its custody entries."
    return f"The custody record was changed at entry {record.get('broken_at')}."
