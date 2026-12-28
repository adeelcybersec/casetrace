"""Rules for examining an evidence file and for recovering a deleted file from it."""

import hashlib
import json
import os
import signal
import subprocess  # nosec B404
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connection, transaction
from rest_framework.exceptions import ValidationError

from cases.models import Case
from cases.permissions import lock_case, require_state
from config.errors import Conflict, SaveFailed
from custody.services import append_entry, canonical

from . import storage
from .models import DigitalFile, Examination
from .services import add_file, first_hash

EXAMINER = Path(__file__).parent / "examiner" / "examine.py"
SECONDS = 200  # shorter than the limit of the web server, so that the person gets our answer
PLACES = (1, 2)  # so many examinations at the same time, or the site would stop for everyone
LOCK_GROUP = 32
MAX_ALERTS = 50
SUMMARY_FIELDS = ("tools", "files", "deleted", "alert_count", "alerts", "result_sha256")


@contextmanager
def free_place():
    """Take one of the few places. PostgreSQL keeps them, because the server has two processes."""
    with connection.cursor() as cursor:
        for place in PLACES:
            cursor.execute("SELECT pg_try_advisory_lock(%s, %s)", [LOCK_GROUP, place])
            if cursor.fetchone()[0]:
                break
        else:
            raise Conflict("Other examinations are running. Try again in a few minutes.")
        try:
            yield
        finally:
            cursor.execute("SELECT pg_advisory_unlock(%s, %s)", [LOCK_GROUP, place])


def copy_with_hash(source, path: Path) -> str:
    """Copy a file in small pieces and return its SHA-256."""
    digest = hashlib.sha256()
    with path.open("wb") as copy:
        while piece := source.read(storage.PIECE_BYTES):
            digest.update(piece)
            copy.write(piece)
    return digest.hexdigest()


@contextmanager
def checked_copy(file: DigitalFile):
    """Give the path of a copy with the recorded hash. The original is only read, never opened
    by the examiner."""
    if not file.storage_key:
        raise Conflict("This file is kept outside CaseTrace, so it cannot be examined here.")
    with free_place(), tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "evidence"
        try:
            with storage.open_file(file.storage_key) as stored:
                sha256 = copy_with_hash(stored, path)
        except FileNotFoundError as error:
            raise Conflict("The stored file is missing. Tell the case lead.") from error
        if sha256 != first_hash(file):
            raise Conflict("This file does not match its first hash, so it was not examined.")
        yield str(path)


def stop(process: subprocess.Popen):
    """Stop the examiner and also the tools that it started."""
    if hasattr(os, "killpg"):
        os.killpg(process.pid, signal.SIGKILL)
    else:
        process.kill()  # Windows, where we only develop
    process.communicate()


def run_examiner(action: str, path: str, *words: str) -> bytes:
    """Run the examiner as a separate program, without the secrets in our environment."""
    # Disks such as USB sticks store times without a zone. UTC0 shows them exactly as stored.
    environment = {"TZ": "UTC0", "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    # Its own temporary files lie beside the copy, so they are always removed with it.
    environment |= {"TMPDIR": str(Path(path).parent), "TEMP": str(Path(path).parent)}
    process = subprocess.Popen(  # nosec B603
        [sys.executable, "-I", str(EXAMINER), action, path, *words],
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        output, _ = process.communicate(timeout=SECONDS)
    except subprocess.TimeoutExpired as error:
        stop(process)
        raise Conflict("The examination took too long and was stopped.") from error
    if process.returncode:
        raise SaveFailed("The file could not be examined. Nothing was saved.")
    return output


def alerts_of(files: list[dict]) -> list[str]:
    """One sentence for each thing that a person should look at."""
    alerts = []
    for file in files:
        if file["disguised"]:
            alerts.append(f"{file['path']} is really a {file['kind']}")
        for rule in file["rules"] + (file["report"] or {}).get("alerts", []):
            technique = f" (MITRE ATT&CK {rule['technique']})" if rule["technique"] else ""
            alerts.append(f"{file['path']}: {rule['meaning']}{technique}")
    return alerts


def result_hash(result: dict) -> str:
    return hashlib.sha256(canonical(result)).hexdigest()


def summary_of(result: dict) -> dict:
    alerts = alerts_of(result["files"])
    return {
        "tools": result["tools"],
        "files": len(result["files"]),
        "deleted": sum(one["deleted"] for one in result["files"]),
        "alert_count": len(alerts),
        "alerts": alerts[:MAX_ALERTS],
        "result_sha256": result_hash(result),
    }


def examine_file(file: DigitalFile, user) -> Examination:
    """Examine a file, save the result, and write the hash of the result in the custody record."""
    require_state(file.case, Case.State.OPEN)
    with checked_copy(file) as path:
        result = json.loads(run_examiner("list", path, file.name))
    summary = summary_of(result)
    with transaction.atomic():
        require_state(lock_case(file.case_id), Case.State.OPEN)
        examination = Examination.objects.create(
            file=file, summary=summary, result=result, examined_by=user
        )
        details = {"exhibit_id": str(file.exhibit_id), "file_id": str(file.pk)}
        details |= {"file": file.number, "examination_id": examination.pk} | summary
        append_entry(case_id=file.case_id, action="FILE_EXAMINED", actor=user, details=details)
    return examination


def search_file(file: DigitalFile, words: str) -> list[dict]:
    """Search inside a file or a disk image. This changes nothing, so it adds no entry."""
    with checked_copy(file) as path:
        return json.loads(run_examiner("search", path, file.name, words))


def recover_file(file: DigitalFile, user, *, number: int) -> DigitalFile:
    """Take one file out of an examined image, and add it to the evidence with its own hash."""
    require_state(file.case, Case.State.OPEN)
    examination = file.examinations.order_by("pk").last()
    if examination is None or not examination.result["disk_image"]:
        raise Conflict("Examine this disk image first.")
    if number >= len(examination.result["files"]):
        raise ValidationError({"number": "This file is not in the list."})
    found = examination.result["files"][number]
    with checked_copy(file) as path:
        content = run_examiner("extract", path, str(found["start"]), str(found["inode"]))
    if not content or hashlib.sha256(content).hexdigest() != found["sha256"]:
        raise Conflict("The content of this file cannot be recovered.")
    name = found["path"].rpartition("/")[2]
    name = name if name.strip(". ") else "recovered-file"  # Django refuses a name of dots
    with transaction.atomic():
        recovered = add_file(file.exhibit, user, SimpleUploadedFile(name, content))
        details = {"exhibit_id": str(file.exhibit_id), "file": recovered.number}
        details |= {"from_file": file.number, "path": found["path"], "deleted": found["deleted"]}
        append_entry(case_id=file.case_id, action="FILE_RECOVERED", actor=user, details=details)
    return recovered


def changed_examination(case_id, entries) -> str | None:
    """Name the first file whose saved result no longer fits the custody record."""
    examined = [one.details for one in entries if one.action == "FILE_EXAMINED"]
    recorded = {details.get("examination_id"): details for details in examined}
    for one in Examination.objects.filter(file__case_id=case_id).select_related("file"):
        details = recorded.pop(one.pk, {})
        expected = {name: details.get(name) for name in SUMMARY_FIELDS}
        if one.summary != expected or result_hash(one.result) != expected["result_sha256"]:
            return f"The examination of {one.file.number}"
    return "An examination" if recorded else None
