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


# Older items may have other words, because the type was free text before CR-09.
KINDS = (
    "Computer",
    "Laptop",
    "Mobile device",
    "Hard drive",
    "USB storage",
    "Memory card",
    "Network data",
    "Digital document",
    "Image",
    "Other",
)


class ExhibitInput(serializers.Serializer):
    kind = serializers.ChoiceField(
        choices=KINDS, error_messages={"invalid_choice": "Choose the type."}
    )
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


class ListedExhibitSerializer(serializers.ModelSerializer):
    """One row of the evidence list, which shows items from many cases."""

    holder = serializers.SerializerMethodField()
    case_number = serializers.CharField(source="case.number")
    case_title = serializers.CharField(source="case.title")
    registered_at = serializers.DateTimeField(source="created_at")
    file_count = serializers.SerializerMethodField()
    pending_handover = serializers.SerializerMethodField()

    class Meta:
        model = Exhibit
        fields = ["id", "case_id", "number", "kind", "make_model", "serial_number"]
        fields += ["received_from", "condition", "seal_number", "storage_place", "holder"]
        fields += ["outcome", "outcome_note", "case_number", "case_title", "registered_at"]
        fields += ["file_count", "pending_handover"]

    def get_holder(self, exhibit) -> dict:
        return person_data(exhibit.holder)

    def get_file_count(self, exhibit) -> int:
        return len(exhibit.files.all())

    def get_pending_handover(self, exhibit) -> dict | None:
        pending = exhibit.handovers.filter(state=Handover.State.PENDING).first()
        return handover_data(pending) if pending else None
