"""Rules for exhibits, their files and their hashes."""

import uuid
from contextlib import contextmanager
from types import SimpleNamespace

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from cases.models import Case
from cases.permissions import ACTIVE_STATES, lock_case, require_state
from config.errors import Conflict, SaveFailed
from custody.models import CustodyEntry, Handover
from custody.services import append_entry, person

from . import storage
from .models import DigitalFile, Exhibit, HashCheck

PHOTO_STARTS = (b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")  # the first bytes of JPEG and PNG files
EXHIBIT_FIELDS = (
    "kind",
    "make_model",
    "serial_number",
    "received_from",
    "condition",
    "seal_number",
    "storage_place",
)


def check_size(upload, limit: int, field: str) -> None:
    if upload.size == 0:
        raise ValidationError({field: "The file is empty."})
    if upload.size > limit:
        text = f"The file is larger than {limit // settings.MB} MB."
        raise ValidationError({field: text})


def check_photo(photo) -> None:
    check_size(photo, settings.MAX_PHOTO_BYTES, "photo")
    # The name and type sent by the browser can be false, so we look at the file itself.
    start = photo.read(8)
    if not start.startswith(PHOTO_STARTS):
        raise ValidationError({"photo": "Use a JPEG or PNG photo."})


@contextmanager
def stored_copy(case_id, upload):
    """Store a file and check the stored copy. If anything fails later, remove the copy."""
    file_id = uuid.uuid4()
    key = storage.object_key(case_id, file_id)
    upload.seek(0)
    sha256 = storage.hash_of(upload)
    try:
        storage.save(key, upload)
        if storage.stored_hash(key) != sha256:
            raise SaveFailed("The stored copy was damaged, so nothing was saved. Please try again.")
        yield SimpleNamespace(id=file_id, storage_key=key, sha256=sha256)
    except Exception:
        storage.remove(key)
        raise


def register_exhibit(case_id, user, *, photo, **fields) -> Exhibit:
    check_photo(photo)
    size, name = photo.size, photo.name
    with stored_copy(case_id, photo) as copy, transaction.atomic():
        case = lock_case(case_id)
        require_state(case, Case.State.OPEN)
        exhibit = Exhibit.objects.create(
            case=case,
            number=f"E{case.exhibits.count() + 1:02d}",
            registered_by=user,
            holder=user,
            held_since=timezone.now(),
            **fields,
        )
        details = {"exhibit_id": str(exhibit.pk), "exhibit": exhibit.number}
        details |= {field: getattr(exhibit, field) for field in EXHIBIT_FIELDS}
        details["holder"] = person(user)
        append_entry(case_id=case_id, action="EXHIBIT_REGISTERED", actor=user, details=details)
        save_file(exhibit, user, kind="PHOTO", name=name, size=size, **vars(copy))
    return exhibit


def add_file(exhibit: Exhibit, user, upload) -> DigitalFile:
    check_size(upload, settings.MAX_FILE_BYTES, "file")
    size, name = upload.size, upload.name
    with stored_copy(exhibit.case_id, upload) as copy, transaction.atomic():
        require_state(lock_case(exhibit.case_id), Case.State.OPEN)
        return save_file(exhibit, user, kind="UPLOADED", name=name, size=size, **vars(copy))


@transaction.atomic
def add_outside_file(exhibit: Exhibit, user, *, name, size, sha256, tool) -> DigitalFile:
    """Record a file that is too large to upload. A person typed its hash."""
    require_state(lock_case(exhibit.case_id), Case.State.OPEN)
    return save_file(exhibit, user, kind="OUTSIDE", name=name, size=size, sha256=sha256, tool=tool)


def save_file(exhibit: Exhibit, user, *, kind, name, **values) -> DigitalFile:
    """Save the row and its custody entry. The caller has locked the case."""
    letter = "P" if kind == "PHOTO" else "F"
    count = exhibit.files.filter(number__contains=f"-{letter}").count()
    file = DigitalFile.objects.create(
        case_id=exhibit.case_id,
        exhibit=exhibit,
        number=f"{exhibit.number}-{letter}{count + 1}",
        registered_by=user,
        kind=kind,
        name=name[:200],
        **values,
    )
    details = {
        "exhibit_id": str(exhibit.pk),
        "file_id": str(file.pk),
        "file": file.number,
        "kind": kind,
        "name": file.name,
        "size": file.size,
        "sha256": file.sha256,
        "hash_from": f"typed by {user.name} from {file.tool}" if file.tool else "CaseTrace",
    }
    append_entry(case_id=exhibit.case_id, action="FILE_ADDED", actor=user, details=details)
    return file


def first_hash(file: DigitalFile) -> str | None:
    """The hash in the file's first custody entry. It is None if the entry was changed."""
    entries = CustodyEntry.objects.filter(case_id=file.case_id, action="FILE_ADDED")
    entry = entries.filter(details__file_id=str(file.pk)).order_by("sequence").first()
    return entry.details.get("sha256") if entry else None


def check_hash(file: DigitalFile, user, *, sha256="", reason="") -> HashCheck:
    """Compare a file with its first custody entry, and record the result."""
    if file.kind != DigitalFile.Kind.OUTSIDE:
        try:
            sha256 = storage.stored_hash(file.storage_key)
        except FileNotFoundError as error:
            raise Conflict("The stored file is missing. Tell the case manager.") from error
    with transaction.atomic():
        require_state(lock_case(file.case_id), *ACTIVE_STATES)
        first = first_hash(file)
        if first is None:
            raise Conflict("The custody record has no hash for this file.")
        matches = sha256 == first
        check = HashCheck.objects.create(
            file=file, sha256=sha256, matches=matches, reason=reason, checked_by=user
        )
        details = {
            "exhibit_id": str(file.exhibit_id),
            "file_id": str(file.pk),
            "file": file.number,
            "sha256": sha256,
            "matches": matches,
            "hash_from": f"typed by {user.name}" if file.tool else "CaseTrace",
        }
        append_entry(case_id=file.case_id, action="HASH_CHECKED", actor=user, details=details)
    return check


def set_holder(exhibit: Exhibit, user) -> None:
    """Called only when a receiver accepts. The caller has locked the case."""
    exhibit.holder, exhibit.held_since = user, timezone.now()
    exhibit.save()


def require_holder(exhibit: Exhibit, user) -> None:
    if exhibit.holder_id != user.pk:
        raise PermissionDenied("Only the holder of this item can do this.")


def require_free(exhibit: Exhibit) -> None:
    """An item can move or get an outcome only when neither has happened or is waiting."""
    if exhibit.outcome:
        raise Conflict("This item already has an outcome.")
    if exhibit.handovers.filter(state=Handover.State.PENDING).exists():
        raise Conflict("A handover of this item is still waiting.")


@transaction.atomic
def record_outcome(exhibit_id, user, *, outcome, note) -> Exhibit:
    """Record what finally happened to an item. It can never be changed."""
    case_id = Exhibit.objects.get(pk=exhibit_id).case_id
    case = lock_case(case_id)
    exhibit = Exhibit.objects.get(pk=exhibit_id)  # read again, now that the case is locked
    require_holder(exhibit, user)
    require_state(case, *ACTIVE_STATES)
    require_free(exhibit)
    exhibit.outcome, exhibit.outcome_note = outcome, note
    exhibit.outcome_at = timezone.now()
    exhibit.save()
    details = {"exhibit_id": str(exhibit.pk), "exhibit": exhibit.number}
    details |= {"outcome": outcome, "note": note}
    append_entry(case_id=case_id, action="OUTCOME_RECORDED", actor=user, details=details)
    return exhibit


def hashes_match(case_id) -> bool:
    """True when every file still has its first hash and its last check agreed."""
    for file in DigitalFile.objects.filter(case_id=case_id):
        last = file.hash_checks.order_by("pk").last()
        if file.sha256 != first_hash(file) or (last and not last.matches):
            return False
    return True
