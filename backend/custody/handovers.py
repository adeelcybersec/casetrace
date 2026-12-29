"""Rules for handing an item from one person to another. The receiver must agree."""

import logging
from datetime import timedelta
from smtplib import SMTPException

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from cases.permissions import ACTIVE_STATES, lock_case, require_state
from config.errors import Conflict
from evidence.models import Exhibit
from evidence.services import require_free, require_holder, set_holder
from notifications.services import notify

from .models import CustodyEntry, Handover
from .services import append_entry, person

REMIND_AFTER = timedelta(hours=24)
logger = logging.getLogger("casetrace")


def waiting_for(user):
    """Handovers that this person must answer, oldest first."""
    waiting = Handover.objects.filter(receiver=user, state=Handover.State.PENDING)
    return waiting.select_related("exhibit__case", "sender", "receiver").order_by("sent_at")


@transaction.atomic
def send_handover(exhibit_id, sender, *, receiver, purpose) -> Handover:
    case = lock_case(Exhibit.objects.get(pk=exhibit_id).case_id)
    exhibit = Exhibit.objects.get(pk=exhibit_id)  # read again, now that the case is locked
    require_holder(exhibit, sender)
    require_state(case, *ACTIVE_STATES)
    require_free(exhibit)
    others = case.members.filter(user__is_active=True).exclude(user=sender)
    member = others.filter(user=receiver).first()
    if member is None:
        raise ValidationError({"receiver": "Choose another active member of this case."})
    handover = Handover.objects.create(
        exhibit=exhibit, sender=sender, receiver=member.user, purpose=purpose
    )
    text = f"{sender.name} is handing you item {exhibit.number} of {case.number}"
    notify(member.user, "HANDOVER_SENT", text, "/handovers")
    return handover


def lock_pending(handover_id, user, who: str) -> Handover:
    """Lock the case, then check that this person may answer and that nobody has answered yet."""
    case = lock_case(Handover.objects.get(pk=handover_id).exhibit.case_id)
    handover = Handover.objects.get(pk=handover_id)  # read again, now that the case is locked
    if getattr(handover, who) != user:
        raise PermissionDenied(f"Only the {who} can do this.")
    require_state(case, *ACTIVE_STATES)
    if handover.state != Handover.State.PENDING:
        raise Conflict("This handover was already answered.")
    return handover


def finish(handover: Handover, state: str, reason: str = "") -> None:
    handover.state, handover.reason = state, reason
    handover.answered_at = timezone.now()
    handover.save()


@transaction.atomic
def accept_handover(handover_id, user) -> CustodyEntry:
    """Change the holder and add the custody entry together, or change nothing at all."""
    handover = lock_pending(handover_id, user, "receiver")
    exhibit = handover.exhibit
    finish(handover, Handover.State.ACCEPTED)
    set_holder(exhibit, user)
    details = {
        "exhibit_id": str(exhibit.pk),
        "exhibit": exhibit.number,
        "from": person(handover.sender),
        "to": person(user),
        "purpose": handover.purpose,
    }
    return append_entry(
        case_id=exhibit.case_id, action="HANDOVER_ACCEPTED", actor=user, details=details
    )


@transaction.atomic
def reject_handover(handover_id, user, reason: str) -> None:
    finish(lock_pending(handover_id, user, "receiver"), Handover.State.REJECTED, reason)


@transaction.atomic
def cancel_handover(handover_id, user) -> None:
    finish(lock_pending(handover_id, user, "sender"), Handover.State.CANCELLED)


def waits_too_long(handover: Handover) -> bool:
    return timezone.now() - handover.sent_at >= REMIND_AFTER


def send_reminder(handover: Handover) -> None:
    """The email holds no private details."""
    number = handover.exhibit.case.number
    send_mail(
        f"CaseTrace: an item in {number} is waiting for you",
        f"Someone sent you an item in case {number} more than 24 hours ago.\n"
        f"Accept or reject it here: {settings.FRONTEND_URL}/handovers\n",
        None,
        [handover.receiver.email],
    )


def send_reminders() -> int:
    """Email each receiver once. If one email fails, the next run tries it again."""
    late = timezone.now() - REMIND_AFTER
    waiting = Handover.objects.filter(
        state=Handover.State.PENDING,
        sent_at__lte=late,
        reminded_at=None,
        receiver__is_active=True,
        # The person turned email notices off in their profile.
        receiver__email_notifications=True,
    )
    count = 0
    for handover in waiting.select_related("exhibit__case", "receiver"):
        try:
            send_reminder(handover)
        except (SMTPException, OSError):
            logger.error("The reminder for handover %s could not be sent", handover.pk)
            continue
        Handover.objects.filter(pk=handover.pk).update(reminded_at=timezone.now())
        count += 1
    return count
