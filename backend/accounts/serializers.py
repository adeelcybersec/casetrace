"""The input that the account addresses accept, and the data they return."""

from rest_framework import serializers

from config.inputs import required_text

from .models import User


class NameInput(serializers.Serializer):
    name = required_text("Enter a name.", max_length=100)


class NewUserInput(NameInput):
    email = serializers.EmailField(
        max_length=254, error_messages={"required": "Enter an email.", "blank": "Enter an email."}
    )
    can_create_cases = serializers.BooleanField()


class ChangeUserInput(NameInput):
    can_create_cases = serializers.BooleanField()
    is_active = serializers.BooleanField()


def person_data(user: User) -> dict:
    return {"id": str(user.pk), "name": user.name, "email": user.email}


def me_data(user: User) -> dict:
    return person_data(user) | {
        "is_administrator": user.is_administrator,
        "can_create_cases": user.can_create_cases,
    }


def account_data(user: User) -> dict:
    ways = ["Email"] if user.has_usable_password() else []
    ways += ["Google"] if user.socialaccount_set.all() else []
    login = " and ".join(ways) or "No password yet"
    return me_data(user) | {"is_active": user.is_active, "login": login}
