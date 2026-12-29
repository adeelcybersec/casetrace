"""Addresses for the logged-in person and for managing accounts."""

from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.decorators import api_view
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from cases.permissions import manages_a_case
from config.inputs import checked, search_text
from organizations.services import organization_id_of

from . import services
from .models import User
from .serializers import (
    ChangeUserInput,
    NameInput,
    NewUserInput,
    SettingsInput,
    account_data,
    me_data,
    person_data,
)


def require_administrator(user: User) -> None:
    if not user.is_administrator:
        raise PermissionDenied("Only an administrator can manage accounts.")


@ensure_csrf_cookie
@api_view(["GET", "PATCH"])
def me(request):
    user = request.user
    if request.method == "PATCH":
        user = services.give_name(user, checked(NameInput, request)["name"])
    return Response(me_data(user))


@api_view(["PATCH"])
def my_settings(request):
    """The person's own choices. Only email notifications for now."""
    allowed = checked(SettingsInput, request)["email_notifications"]
    return Response(me_data(services.set_email_notifications(request.user, allowed)))


@api_view(["GET"])
def people(request):
    """People who can be added to a case."""
    if not (request.user.can_create_cases or manages_a_case(request.user)):
        raise PermissionDenied("Only a person who can open or manage a case can see this list.")
    search = search_text(request)
    # Only my own organization: another organization's people are never shown.
    mine = organization_id_of(request.user)
    if mine is None:
        # Filtering on None would find everyone who has no organization.
        return Response([])
    found = User.objects.filter(is_active=True, membership__organization_id=mine)
    found = found.exclude(first_name="", last_name="")
    matches = Q(first_name__icontains=search) | Q(last_name__icontains=search)
    found = found.filter(matches | Q(email__icontains=search))
    return Response([person_data(user) for user in found.order_by("first_name", "email")])


@api_view(["GET", "POST"])
def users(request):
    require_administrator(request.user)
    if request.method == "POST":
        user = services.add_user(request, **checked(NewUserInput, request))
        return Response(account_data(user), status=201)
    accounts = User.objects.prefetch_related("socialaccount_set").order_by("first_name", "email")
    return Response([account_data(user) for user in accounts])


@api_view(["PATCH"])
def user_detail(request, user_id):
    require_administrator(request.user)
    user = get_object_or_404(User, pk=user_id)
    user = services.update_user(user, request.user, **checked(ChangeUserInput, request))
    return Response(account_data(user))
