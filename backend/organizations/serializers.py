"""The input that the organization addresses accept, and the data they return."""

from rest_framework import serializers

from config.inputs import required_text

from .models import JoinRequest, Membership, Organization, OrgRole

# The owner is made with the organization and can never be given, so it is not a choice.
GIVEN_ROLES = [(OrgRole.MANAGER, "Case manager"), (OrgRole.MEMBER, "Team member")]


class OrganizationInput(serializers.Serializer):
    name = required_text("Enter a name.", max_length=100)


class JoinInput(serializers.Serializer):
    message = serializers.CharField(max_length=300, allow_blank=True, default="")


class RoleInput(serializers.Serializer):
    role = serializers.ChoiceField(
        choices=GIVEN_ROLES, error_messages={"invalid_choice": "Choose a role."}
    )


class InviteInput(RoleInput):
    email = serializers.EmailField(max_length=254, error_messages={"required": "Enter an email."})


def member_data(member: Membership, show_email: bool = False) -> dict:
    """The email is shown to the owner only, who invites and manages the members."""
    user = member.user
    data = {"id": str(user.pk), "name": user.name, "role": member.role}
    return data | ({"email": user.email} if show_email else {})


def request_data(request: JoinRequest) -> dict:
    return {
        "id": request.pk,
        "kind": request.kind,
        "role": request.role or None,
        "organization": request.organization.name,
        "name": request.user.name,
        "email": request.user.email,
        "message": request.message,
        "state": request.state,
        "created_at": request.created_at,
    }


def organization_data(organization: Organization, member: Membership) -> dict:
    members = organization.memberships.select_related("user").order_by("user__first_name")
    data = {
        "id": organization.pk,
        "name": organization.name,
        "my_role": member.role,
        "members": [member_data(one, member.role == OrgRole.OWNER) for one in members],
        "requests": [],
    }
    data["invited"] = []
    if member.role == OrgRole.OWNER:
        waiting = organization.requests.filter(state=JoinRequest.State.PENDING)
        waiting = waiting.select_related("user", "organization")
        data["requests"] = [
            request_data(one) for one in waiting if one.kind == JoinRequest.Kind.REQUEST
        ]
        data["invited"] = [
            request_data(one) for one in waiting if one.kind == JoinRequest.Kind.INVITE
        ]
    return data
