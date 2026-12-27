"""The input that the evidence addresses accept, and the data they return."""

from rest_framework import serializers

from accounts.serializers import person_data
from config.inputs import required_text
from custody.models import Handover

from .models import DigitalFile, Exhibit, HashCheck

MAX_SIZE = 10**16  # far above any real disk, and still safe for the database


def hash_field() -> serializers.RegexField:
    message = "A SHA-256 hash has 64 characters, using 0 to 9 and a to f."
    names = ("required", "blank", "invalid", "null")
    return serializers.RegexField(
        r"^[0-9a-fA-F]{64}\Z", error_messages=dict.fromkeys(names, message)
    )


def lower_hash(value: str) -> str:
    return value.lower()


class ExhibitInput(serializers.Serializer):
    kind = required_text("Choose the type.", max_length=50)
    make_model = required_text("Enter the make and model.")
    serial_number = required_text("Enter the serial number.")
    received_from = required_text("Enter who gave the item.")
    condition = required_text("Enter the condition.")
    seal_number = required_text("Enter the seal number.")
    storage_place = required_text("Enter the storage place.")
    photo = serializers.FileField(
        allow_empty_file=True, error_messages={"required": "Choose a photo of the item."}
    )


class FileInput(serializers.Serializer):
    file = serializers.FileField(
        allow_empty_file=True, error_messages={"required": "Choose a file."}
    )


class OutsideFileInput(serializers.Serializer):
    name = required_text("Enter the file name.")
    size = serializers.IntegerField(
        min_value=1, max_value=MAX_SIZE, error_messages={"invalid": "Enter the size."}
    )
    sha256 = hash_field()
    tool = required_text("Enter the tool that made the hash.")

    validate_sha256 = staticmethod(lower_hash)


class TypedHashInput(serializers.Serializer):
    sha256 = hash_field()
    reason = serializers.CharField(max_length=200, allow_blank=True, default="")

    validate_sha256 = staticmethod(lower_hash)


class OutcomeInput(serializers.Serializer):
    outcome = serializers.ChoiceField(choices=Exhibit.Outcome.choices)
    note = required_text("Say where the item went, or how it was disposed of.")


def check_data(check: HashCheck) -> dict:
    return {
        "id": check.pk,
        "sha256": check.sha256,
        "reason": check.reason or "check",
        "matches": check.matches,
        "checked_by": check.checked_by.name,
        "checked_at": check.checked_at,
    }


def file_data(file: DigitalFile) -> dict:
    return {
        "id": str(file.pk),
        "number": file.number,
        "kind": file.kind,
        "name": file.name,
        "size": file.size,
        "sha256": file.sha256,
        "tool": file.tool,
        "registered_by": file.registered_by.name,
        "hash_checks": [check_data(check) for check in file.hash_checks.all()],
    }


def handover_data(handover: Handover) -> dict:
    exhibit = handover.exhibit
    return {
        "id": handover.pk,
        "exhibit_id": str(exhibit.pk),
        "exhibit_number": exhibit.number,
        "make_model": exhibit.make_model,
        "seal_number": exhibit.seal_number,
        "case_id": exhibit.case_id,
        "case_number": exhibit.case.number,
        "sender": person_data(handover.sender),
        "receiver": person_data(handover.receiver),
        "purpose": handover.purpose,
        "state": handover.state,
        "reason": handover.reason,
        "sent_at": handover.sent_at,
    }


def exhibit_data(exhibit: Exhibit) -> dict:
    pending = exhibit.handovers.filter(state=Handover.State.PENDING).first()
    fields = ("kind", "make_model", "serial_number", "received_from", "condition")
    fields += ("seal_number", "storage_place", "held_since", "outcome_note")
    return {field: getattr(exhibit, field) for field in fields} | {
        "id": str(exhibit.pk),
        "case_id": exhibit.case_id,
        "number": exhibit.number,
        "holder": person_data(exhibit.holder),
        "outcome": exhibit.outcome or None,
        "files": [file_data(file) for file in exhibit.files.all()],
        "pending_handover": handover_data(pending) if pending else None,
    }
