"""Rules for accounts. Login itself belongs to django-allauth."""

from allauth.account.forms import default_token_generator
from allauth.account.internal.flows.password_reset import request_password_reset
from allauth.account.models import EmailAddress
from django.db import transaction
from rest_framework.exceptions import ValidationError

from audit.services import record
from config.errors import Conflict

from .models import User


@transaction.atomic
def add_user(request, *, name: str, email: str) -> User:
    """Make an account without a password, and email a link to set one."""
    if User.objects.filter(email=email.strip().lower()).exists():
        raise ValidationError({"email": "This email already has an account."})
    user = User.objects.create_user(email, first_name=name)
    # Nobody knows a password for this account yet, so marking the email as verified is safe.
    EmailAddress.objects.create(user=user, email=user.email, verified=True, primary=True)
    request_password_reset(request, user.email, [user], default_token_generator)
    record(request.user, "USER_ADDED", f"Account made for {name}")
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


def set_email_notifications(user: User, allowed: bool) -> User:
    user.email_notifications = allowed
    user.save(update_fields=["email_notifications"])
    return user
