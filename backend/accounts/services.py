"""Rules for accounts. Login itself belongs to django-allauth."""

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as WeakPassword
from django.db import transaction
from rest_framework.exceptions import ValidationError

from audit.services import record
from config.errors import Conflict

from .models import User


@transaction.atomic
def add_user(administrator: User, *, name: str, email: str, password: str) -> User:
    """Make an account with a first password. The person changes it in their profile."""
    if User.objects.filter(email=email.strip().lower()).exists():
        raise ValidationError({"email": "This email already has an account."})
    try:
        validate_password(password, User(email=email, first_name=name))
    except WeakPassword as error:
        raise ValidationError({"password": error.messages}) from error
    user = User.objects.create_user(email, password, first_name=name)
    record(administrator, "USER_ADDED", f"Account made for {name}")
    return user


def update_user(user: User, administrator: User, *, name, is_active) -> User:
    if user == administrator and not is_active:
        raise Conflict("You cannot disable your own account.")
    user.first_name, user.last_name = name, ""
    user.is_active = is_active
    user.save()
    state = "active" if is_active else "disabled"
    record(administrator, "USER_CHANGED", f"Account of {name} changed: {state}")
    return user


@transaction.atomic
def give_name(user: User, name: str) -> User:
    """Save a person's own name, once. Only an administrator can correct it later."""
    user = User.objects.select_for_update().get(pk=user.pk)
    if user.name:
        raise Conflict("Your name is already saved.")
    user.first_name = name
    user.save()
    return user
