"""The input that the case addresses accept, and the data they return."""

from rest_framework import serializers

from accounts.serializers import person_data
from config.inputs import required_text

from .models import Case, CaseMember, Note, Role

ids = serializers.ListField


class NewCaseInput(serializers.Serializer):
    title = required_text("Enter a title.")
    authority = required_text("Enter the letter or order that allows this case.")
    investigators = ids(child=serializers.UUIDField(), max_length=50, default=list)
    reviewers = ids(child=serializers.UUIDField(), max_length=50, default=list)


class MemberInput(serializers.Serializer):
    user = serializers.UUIDField(error_messages={"invalid": "Choose a person."})
    role = serializers.ChoiceField(choices=Role.choices)


class ReasonInput(serializers.Serializer):
    reason = required_text("Give a reason for reopening the case.", max_length=500)


class NoteInput(serializers.Serializer):
    text = required_text("Write the note first.", max_length=5000)
    exhibit = serializers.UUIDField(allow_null=True, default=None)


def note_data(note: Note) -> dict:
    return {
        "id": note.pk,
        "text": note.text,
        "exhibit_number": note.exhibit.number if note.exhibit else None,
        "author": note.author.name,
        "created_at": note.created_at,
    }


def member_data(member: CaseMember) -> dict:
    return person_data(member.user) | {"role": member.role}


def case_data(case: Case) -> dict:
    people = case.members.select_related("user").order_by("pk")
    return {
        "id": case.pk,
        "number": case.number,
        "title": case.title,
        "authority": case.authority,
        "state": case.state,
        "people": [member_data(member) for member in people],
        "my_role": case.my_role,
    }


def case_summary(case: Case, user) -> dict:
    lead = next(member for member in case.members.all() if member.role == Role.LEAD)
    held = [one for one in case.exhibits.all() if one.holder_id == user.pk and not one.outcome]
    return {
        "id": case.pk,
        "number": case.number,
        "title": case.title,
        "state": case.state,
        "lead": lead.user.name,
        "exhibit_count": len(case.exhibits.all()),
        "held_by_me": len(held),
    }
