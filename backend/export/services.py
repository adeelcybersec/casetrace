"""Rules for closing a case, and the signed file for an outsider."""

import hashlib
import io
import json
import zipfile

from django.db import transaction
from django.utils import timezone

from cases.models import Case
from cases.permissions import lock_case, require_state
from cases.services import move_case
from config.errors import Conflict
from custody.models import Handover
from custody.services import append_entry, entry_payload
from evidence import storage
from reports.models import Report

from .checkpoints import check_record, checkpoint_payload, make_checkpoint, what_changed
from .comparison import exhibit_record
from .signing import public_key_pem, sign

FORMAT_VERSION = 1


def condition(met: bool, yes: str, no: str) -> dict:
    return {"text": yes if met else no, "met": met}


def closing_checks(case: Case) -> list[dict]:
    """Every condition for closing, each with a sentence for the screen."""
    last = case.reports.order_by("version").last()
    decided = case.state in (Case.State.APPROVED, Case.State.CLOSED)
    approved = bool(last) and last.state == Report.State.APPROVED and decided
    waiting = Handover.objects.filter(exhibit__case=case, state=Handover.State.PENDING).first()
    record = check_record(case.pk)
    yes = f"Report version {last.version} is approved" if last else ""
    late = f"{waiting.exhibit.number} has a waiting handover" if waiting else ""
    changed = "" if record["valid"] else what_changed(record).removesuffix(".")
    return [
        condition(approved, yes, "The report is not approved yet"),
        condition(not waiting, "No handover is waiting", late),
        condition(record["valid"], "The custody record is unchanged", changed),
        *[
            condition(
                bool(one.outcome),
                f"{one.number} has an outcome",
                f"{one.number} has no outcome yet",
            )
            for one in case.exhibits.order_by("created_at")
        ],
    ]


@transaction.atomic
def close_case(case_id, manager) -> Case:
    case = lock_case(case_id)
    require_state(case, Case.State.APPROVED)
    missing = [one["text"] for one in closing_checks(case) if not one["met"]]
    if missing:
        raise Conflict("The case is not ready to close. " + ". ".join(missing) + ".")
    move_case(case, Case.State.CLOSED)
    details = {"exhibits": case.exhibits.count()}
    entry = append_entry(case_id=case_id, action="CASE_CLOSED", actor=manager, details=details)
    make_checkpoint(entry)
    return case


def as_json(data) -> bytes:
    return json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")


def make_package(case: Case) -> bytes:
    """Put the record of a case into one signed ZIP file."""
    report = case.reports.filter(state=Report.State.APPROVED).order_by("version").last()
    with storage.open_file(report.pdf_key) as pdf:
        report_pdf = pdf.read()
    entries = case.entries.order_by("sequence")
    checkpoints = case.checkpoints.order_by("entry_count")
    files = {
        "custody.json": as_json(
            [entry_payload(one) | {"entry_hash": one.entry_hash} for one in entries]
        ),
        "evidence.json": as_json(
            [exhibit_record(one) for one in case.exhibits.order_by("created_at")]
        ),
        "checkpoints.json": as_json(
            [checkpoint_payload(one) | {"signature": one.signature} for one in checkpoints]
        ),
        "report.pdf": report_pdf,
        "public_key.pem": public_key_pem(),
    }
    package = {
        "format": FORMAT_VERSION,
        "case_number": case.number,
        "exported_at": timezone.now().isoformat(timespec="seconds"),
        "files": {name: hashlib.sha256(content).hexdigest() for name, content in files.items()},
    }
    # The signature covers these exact bytes, and they hold the hash of every other file.
    files["package.json"] = as_json(package)
    files["package.sig"] = sign(files["package.json"])
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return output.getvalue()


@transaction.atomic
def build_export(case_id) -> bytes:
    """Never sign a record that is already wrong."""
    case = lock_case(case_id)
    require_state(case, Case.State.CLOSED)
    record = check_record(case_id)
    if not record["valid"]:
        raise Conflict(what_changed(record))
    if case.entries.order_by("sequence").last().action != "CASE_CLOSED":
        raise Conflict("The entry that closed this case is missing.")
    return make_package(case)
