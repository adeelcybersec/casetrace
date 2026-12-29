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
    analysts = ids(child=serializers.UUIDField(), max_length=50, default=list)
    description = serializers.CharField(max_length=5000, allow_blank=True, default="")
    category = serializers.ChoiceField(choices=Case.Category.choices, default=Case.Category.OTHER)
    priority = serializers.ChoiceField(choices=Case.Priority.choices, default=Case.Priority.MEDIUM)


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
        "description": case.description,
        "category": case.category,
        "priority": case.priority,
        "created_at": case.created_at,
        "people": [member_data(member) for member in people],
        "my_role": case.my_role,
    }


class CaseSummarySerializer(serializers.ModelSerializer):
    """One row of the case list. Needs the request in the context, for what the person holds."""

    manager = serializers.SerializerMethodField()
    exhibit_count = serializers.SerializerMethodField()
    held_by_me = serializers.SerializerMethodField()
    my_role = serializers.SerializerMethodField()

    class Meta:
        model = Case
        fields = ["id", "number", "title", "state", "category", "priority", "created_at"]
        fields += ["manager", "exhibit_count", "held_by_me", "my_role"]

    # Members and items are prefetched, so these read memory, not the database.
    def get_manager(self, case) -> str:
        return next(one.user.name for one in case.members.all() if one.role == Role.MANAGER)

    def get_exhibit_count(self, case) -> int:
        return len(case.exhibits.all())

    def get_held_by_me(self, case) -> int:
        user = self.context["request"].user
        return sum(1 for one in case.exhibits.all() if one.holder_id == user.pk and not one.outcome)

    def get_my_role(self, case) -> str:
        user = self.context["request"].user
        return next(one.role for one in case.members.all() if one.user_id == user.pk)
