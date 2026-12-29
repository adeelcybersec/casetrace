"""The input that the account addresses accept, and the data they return."""

from rest_framework import serializers

from config.inputs import required_text
from organizations.services import OPENERS, membership_of

from .models import User


class NameInput(serializers.Serializer):
    name = required_text("Enter a name.", max_length=100)


class NewUserInput(NameInput):
    email = serializers.EmailField(
        max_length=254, error_messages={"required": "Enter an email.", "blank": "Enter an email."}
    )
    # Spaces may be part of a password, so they stay.
    password = serializers.CharField(
        max_length=128,
        trim_whitespace=False,
        error_messages={"required": "Enter a password.", "blank": "Enter a password."},
    )


class ChangeUserInput(NameInput):
    is_active = serializers.BooleanField()


def person_data(user: User) -> dict:
    """Another person, as others see them: no email. Only an owner sees members' emails."""
    return {"id": str(user.pk), "name": user.name}


def me_data(user: User) -> dict:
    member = membership_of(user)
    organization = member and {"id": member.organization_id, "name": member.organization.name}
    return person_data(user) | {
        "email": user.email,
        "is_administrator": user.is_administrator,
        "can_create_cases": bool(member and member.role in OPENERS),
        "organization": organization or None,
        "org_role": member.role if member else None,
    }


def account_data(user: User) -> dict:
    return me_data(user) | {"is_active": user.is_active}
