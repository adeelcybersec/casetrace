"""Addresses for organizations. Nobody can read another organization's people or requests."""

from rest_framework.decorators import api_view
from rest_framework.response import Response

from config.inputs import checked

from . import services
from .models import JoinRequest, Organization
from .serializers import (
    InviteInput,
    JoinInput,
    OrganizationInput,
    RoleInput,
    member_data,
    organization_data,
    request_data,
)


@api_view(["GET", "POST"])
def my_organization(request):
    """Mine, if I have one. Without one: my waiting requests, so the screen can show them."""
    if request.method == "POST":
        services.create_organization(request.user, checked(OrganizationInput, request)["name"])
    member = services.membership_of(request.user)
    if member:
        data = organization_data(member.organization, member)
        return Response(
            {"organization": data, "my_requests": [], "invitations": []},
            status=201 if request.method == "POST" else 200,
        )
    waiting = request.user.join_requests.filter(state=JoinRequest.State.PENDING)
    waiting = [request_data(one) for one in waiting.select_related("organization", "user")]
    return Response(
        {
            "organization": None,
            "my_requests": [one for one in waiting if one["kind"] == JoinRequest.Kind.REQUEST],
            "invitations": [one for one in waiting if one["kind"] == JoinRequest.Kind.INVITE],
        }
    )


@api_view(["GET"])
def organizations(request):
    """Only names, so that a new person can choose where to ask. Never members or cases."""
    found = Organization.objects.order_by("name").values("id", "name")
    return Response(list(found))


@api_view(["POST"])
def join(request, organization_id):
    message = checked(JoinInput, request)["message"]
    join_request = services.request_to_join(request.user, organization_id, message)
    return Response(request_data(join_request), status=201)


@api_view(["POST"])
def accept(request, request_id):
    role = checked(RoleInput, request)["role"]
    return Response(member_data(services.accept_request(request_id, request.user, role), True))


@api_view(["POST"])
def refuse(request, request_id):
    services.refuse_request(request_id, request.user)
    return Response(status=204)


@api_view(["PATCH"])
def member(request, user_id):
    role = checked(RoleInput, request)["role"]
    return Response(member_data(services.change_role(request.user, user_id, role), True))


@api_view(["POST"])
def invitations(request):
    fields = checked(InviteInput, request)
    invitation = services.invite(request.user, fields["email"], fields["role"])
    return Response(request_data(invitation), status=201)


@api_view(["POST"])
def answer_invitation(request, invitation_id, answer):
    member = services.answer_invitation(invitation_id, request.user, answer == "accept")
    return Response(member_data(member) if member else None)
