"""Compare the tables with the custody record. A technician could change only a table."""

from cases.models import Case
from custody.models import CustodyEntry
from custody.services import person
from evidence.examination import changed_examination
from evidence.models import Exhibit
from evidence.services import EXHIBIT_FIELDS

FILE_FIELDS = ("file_id", "file", "kind", "name", "size", "sha256")


def exhibit_record(exhibit: Exhibit) -> dict:
    """One item as the tables describe it. The export uses the same form."""
    files = [
        {
            "file_id": str(file.pk),
            "file": file.number,
            "kind": file.kind,
            "name": file.name,
            "size": file.size,
            "sha256": file.sha256,
        }
        for file in exhibit.files.order_by("created_at")
    ]
    return {field: getattr(exhibit, field) for field in EXHIBIT_FIELDS} | {
        "exhibit_id": str(exhibit.pk),
        "exhibit": exhibit.number,
        "holder": person(exhibit.holder),
        "outcome": exhibit.outcome,
        "outcome_note": exhibit.outcome_note,
        "files": files,
    }


def records_from_entries(case_id) -> dict[str, dict]:
    """Every item as the custody entries describe it."""
    records = {}
    for entry in CustodyEntry.objects.filter(case_id=case_id).order_by("sequence"):
        details = entry.details
        if "exhibit_id" not in details:
            continue
        empty = {"outcome": "", "outcome_note": "", "files": []}
        record = records.setdefault(str(details["exhibit_id"]), empty)
        if entry.action == "EXHIBIT_REGISTERED":
            record |= details
        elif entry.action == "FILE_ADDED":
            record["files"].append({name: details.get(name) for name in FILE_FIELDS})
        elif entry.action == "HANDOVER_ACCEPTED":
            record["holder"] = details.get("to")
        elif entry.action == "OUTCOME_RECORDED":
            record |= {"outcome": details.get("outcome"), "outcome_note": details.get("note")}
    return records


def without_name(record: dict) -> dict:
    """Only the holder's ID must fit, because a person may have changed their name since then."""
    holder = record.get("holder")
    return record | {"holder": holder.get("id") if isinstance(holder, dict) else None}


def case_changed(case_id) -> bool:
    """True when the number, title or authority differs from the entry that opened the case."""
    case = Case.objects.get(pk=case_id)
    opened = CustodyEntry.objects.filter(case_id=case_id, action="CASE_OPENED").first()
    fields = ("number", "title", "authority")
    return not opened or any(getattr(case, one) != opened.details.get(one) for one in fields)


def changed_item(case_id) -> str | None:
    """Name the first thing whose tables and entries differ, or return None."""
    if case_changed(case_id):
        return "The number, title or authority of the case"
    expected = records_from_entries(case_id)
    for exhibit in Exhibit.objects.filter(case_id=case_id).order_by("created_at"):
        real = expected.pop(str(exhibit.pk), None)
        if real is None or without_name(real) != without_name(exhibit_record(exhibit)):
            return exhibit.number
    for missing in expected.values():
        return missing.get("exhibit") or "An item"
    return changed_examination(case_id, CustodyEntry.objects.filter(case_id=case_id))
