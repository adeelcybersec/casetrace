"""The only place that makes notices. Other apps call notify; nothing here imports them."""

import logging
from smtplib import SMTPException

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import Notification

logger = logging.getLogger(__name__)


def notify(person, kind: str, text: str, link: str = "") -> Notification | None:
    """Save a notice for the person, and email it if they allow it.

    The text holds names and numbers only, never note, report or evidence content.
    A failed email is logged; the notice stays.
    """
    if person is None:
        return None
    notice = Notification.objects.create(recipient=person, kind=kind, text=text, link=link)
    if person.email_notifications and person.is_active:
        transaction.on_commit(lambda: email(person, text, link))
    return notice


def notify_all(people, actor, kind: str, text: str, link: str = "") -> None:
    """Everyone in people except the actor, who knows what they did."""
    for person in {one.pk: one for one in people}.values():
        if person.pk != actor.pk:
            notify(person, kind, text, link)


def email(person, text: str, link: str) -> None:
    try:
        send_mail(
            f"CaseTrace: {text}",
            f"{text}\n\n{settings.FRONTEND_URL}{link or '/'}\n",
            None,
            [person.email],
        )
    except (SMTPException, OSError):
        logger.error("A notice to user %s could not be emailed", person.pk)


def notices_of(user):
    return user.notifications.order_by("-created_at", "-pk")


def unread_count(user) -> int:
    return user.notifications.filter(read_at=None).count()


def mark_read(user, ids=None) -> None:
    """The chosen notices, or all of them. Only the person's own notices can be touched."""
    found = user.notifications.filter(read_at=None)
    if ids is not None:
        found = found.filter(pk__in=ids)
    found.update(read_at=timezone.now())
