"""The only place that makes notices. Other apps call notify; nothing here imports them."""

from django.utils import timezone

from .models import Notification


def notify(person, kind: str, text: str, link: str = "") -> Notification | None:
    """Save a notice for the person. The text never holds note, report or evidence content."""
    if person is None:
        return None
    return Notification.objects.create(recipient=person, kind=kind, text=text, link=link)


def notify_all(people, actor, kind: str, text: str, link: str = "") -> None:
    """Everyone in people except the actor, who knows what they did."""
    for person in {one.pk: one for one in people}.values():
        if person.pk != actor.pk:
            notify(person, kind, text, link)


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
