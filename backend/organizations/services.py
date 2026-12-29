"""Rules for organizations. Each person sees and works only with people of their own one."""

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from audit.services import record
from config.errors import Conflict
from notifications.services import notify

from .models import JoinRequest, Membership, Organization, OrgRole

OPENERS = (OrgRole.OWNER, OrgRole.MANAGER)


def owner_of(organization):
    return organization.memberships.select_related("user").get(role=OrgRole.OWNER).user


def membership_of(user):
    """The person's membership, or None. Read from the database each time, never cached."""
    return Membership.objects.select_related("organization").filter(user=user).first()


def organization_id_of(user):
    found = membership_of(user)
    return found.organization_id if found else None


def can_open_cases(user) -> bool:
    found = membership_of(user)
    return bool(found and found.role in OPENERS)


def require_owner(user) -> Membership:
    found = membership_of(user)
    if not found or found.role != OrgRole.OWNER:
        raise PermissionDenied("Only the owner of the organization can do this.")
    return found


def require_no_organization(user) -> None:
    """Lock the person, so two answers at once cannot put them into two organizations."""
    get_user_model().objects.select_for_update().filter(pk=user.pk).first()
    if user.is_staff:
        raise Conflict("Site administrators stay outside organizations.")
    if membership_of(user):
        raise Conflict("You already belong to an organization.")


@transaction.atomic
def create_organization(user, name: str) -> Organization:
    if not user.name:
        raise Conflict("Give your name before you make an organization.")
    require_no_organization(user)
    if Organization.objects.filter(name__iexact=name).exists():
        raise ValidationError({"name": "An organization with this name exists. Choose another."})
    organization = Organization.objects.create(name=name, created_by=user)
    Membership.objects.create(user=user, organization=organization, role=OrgRole.OWNER)
    withdraw_requests(user)
    record(user, "ORG_CREATED", f"Organization {name} made")
    return organization


def withdraw_requests(user) -> None:
    """Once a person is in an organization, their other requests are no longer needed."""
    waiting = JoinRequest.objects.filter(user=user, state=JoinRequest.State.PENDING)
    waiting.update(state=JoinRequest.State.WITHDRAWN, decided_at=timezone.now())


@transaction.atomic
def request_to_join(user, organization_id, message: str = "") -> JoinRequest:
    if not user.name:
        raise Conflict("Give your name before you ask to join.")
    require_no_organization(user)
    organization = Organization.objects.filter(pk=organization_id).first()
    if not organization:
        raise NotFound()
    try:
        with transaction.atomic():
            request = JoinRequest.objects.create(
                organization=organization, user=user, message=message
            )
    except IntegrityError:
        raise Conflict("You already asked to join this organization.") from None
    record(user, "JOIN_REQUESTED", f"{user.name} asked to join {organization.name}")
    notify(
        owner_of(organization),
        "JOIN_ASKED",
        f"{user.name} asks to join {organization.name}.",
        "/organization",
    )
    return request


def lock_waiting_request(request_id, owner) -> JoinRequest:
    """Lock the request, and only if it is for the owner's own organization (else 404)."""
    mine = require_owner(owner)
    found = JoinRequest.objects.select_for_update().filter(
        pk=request_id, organization_id=mine.organization_id, kind=JoinRequest.Kind.REQUEST
    )
    request = found.select_related("user", "organization").first()
    if not request:
        raise NotFound()
    if request.state != JoinRequest.State.PENDING:
        raise Conflict("This request has already been answered.")
    return request


@transaction.atomic
def accept_request(request_id, owner, role: str) -> Membership:
    request = lock_waiting_request(request_id, owner)
    if role == OrgRole.OWNER:
        raise ValidationError({"role": "An organization has one owner."})
    require_no_organization(request.user)
    member = Membership.objects.create(
        user=request.user, organization=request.organization, role=role
    )
    finish(request, owner, JoinRequest.State.ACCEPTED)
    withdraw_requests(request.user)
    record(owner, "JOIN_ACCEPTED", f"{request.user.name} joined as {member.get_role_display()}")
    notify(request.user, "JOIN_ACCEPTED", f"You are now in {request.organization.name}", "/")
    return member


@transaction.atomic
def refuse_request(request_id, owner) -> None:
    request = lock_waiting_request(request_id, owner)
    finish(request, owner, JoinRequest.State.REFUSED)
    record(owner, "JOIN_REFUSED", f"Request of {request.user.name} refused")
    notify(
        request.user,
        "JOIN_REFUSED",
        f"{request.organization.name} did not accept your request.",
        "/organization",
    )


def finish(request: JoinRequest, owner, state: str) -> None:
    request.state, request.decided_by, request.decided_at = state, owner, timezone.now()
    request.save()


@transaction.atomic
def change_role(owner, user_id, role: str) -> Membership:
    mine = require_owner(owner)
    found = Membership.objects.select_for_update().select_related("user")
    member = found.filter(user_id=user_id, organization_id=mine.organization_id).first()
    if not member:
        raise NotFound()
    if member.user_id == owner.pk or role == OrgRole.OWNER:
        raise Conflict("The owner stays the owner. An organization has one owner.")
    member.role = role
    member.save()
    record(owner, "ROLE_CHANGED", f"{member.user.name} is now {member.get_role_display()}")
    return member


@transaction.atomic
def invite(owner, email: str, role: str) -> JoinRequest:
    """The owner invites a person who has an account. They accept or decline on their dashboard."""
    mine = require_owner(owner)
    person = get_user_model().objects.filter(email__iexact=email, is_active=True).first()
    if not person or not person.name:
        raise ValidationError(
            {"email": "No account has this email. Ask the site administrator to add one."}
        )
    require_no_organization(person)
    try:
        with transaction.atomic():
            invitation = JoinRequest.objects.create(
                kind=JoinRequest.Kind.INVITE,
                organization=mine.organization,
                user=person,
                role=role,
            )
    except IntegrityError:
        raise Conflict("This person already has a waiting invitation or request.") from None
    record(owner, "INVITED", f"{person.name} invited to {mine.organization.name}")
    text = f"{owner.name} invites you to join {mine.organization.name}"
    notify(person, "INVITED", text, "/organization")
    return invitation


def lock_invitation(invitation_id, person) -> JoinRequest:
    """Only the invited person can answer, and only while it waits. Others get 404."""
    found = JoinRequest.objects.select_for_update().filter(
        pk=invitation_id, user=person, kind=JoinRequest.Kind.INVITE
    )
    invitation = found.select_related("organization").first()
    if not invitation:
        raise NotFound()
    if invitation.state != JoinRequest.State.PENDING:
        raise Conflict("This invitation has already been answered.")
    return invitation


@transaction.atomic
def answer_invitation(invitation_id, person, accepted: bool):
    invitation = lock_invitation(invitation_id, person)
    organization = invitation.organization
    if not accepted:
        finish(invitation, person, JoinRequest.State.REFUSED)
        record(person, "INVITE_DECLINED", f"{person.name} declined {organization.name}")
        text = f"{person.name} declined the invitation"
        notify(owner_of(organization), "INVITE_DECLINED", text, "/organization")
        return None
    require_no_organization(person)
    member = Membership.objects.create(user=person, organization=organization, role=invitation.role)
    finish(invitation, person, JoinRequest.State.ACCEPTED)
    withdraw_requests(person)
    record(person, "INVITE_ACCEPTED", f"{person.name} joined {organization.name}")
    notify(owner_of(organization), "INVITE_ACCEPTED", f"{person.name} joined", "/organization")
    return member
