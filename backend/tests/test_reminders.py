"""CR-01: remind the receiver when a handover has waited 24 hours."""

from datetime import timedelta

import pytest
from django.core.management import call_command
from django.utils import timezone

from custody.handovers import cancel_handover, send_handover
from custody.models import Handover

from .conftest import Browser

pytestmark = pytest.mark.django_db


@pytest.fixture
def waiting(team, phone):
    return send_handover(phone.pk, team.ali, receiver=team.bilal.pk, purpose="Make a copy")


def make_older(hours: float) -> None:
    Handover.objects.update(sent_at=timezone.now() - timedelta(hours=hours))


@pytest.mark.parametrize(("hours", "emails"), [(23.9, 0), (24.1, 1)])
def test_reminder_is_sent_after_24_hours(waiting, mailoutbox, hours, emails):
    make_older(hours)
    call_command("send_reminders")
    assert len(mailoutbox) == emails


def test_reminder_is_sent_once_and_only_to_the_receiver(waiting, mailoutbox):
    make_older(30)
    call_command("send_reminders")
    call_command("send_reminders")
    [email] = mailoutbox
    assert email.to == ["bilal@example.com"]


def test_reminder_names_no_private_details(team, waiting, mailoutbox):
    make_older(30)
    call_command("send_reminders")
    text = mailoutbox[0].subject + mailoutbox[0].body
    assert team.case.number in text
    for private in ("Stolen phone", "Samsung", "S-1042", "Ali"):
        assert private not in text


def test_answered_handover_gets_no_reminder(team, waiting, mailoutbox):
    make_older(30)
    cancel_handover(waiting.pk, team.ali)
    call_command("send_reminders")
    assert mailoutbox == []


def test_dashboard_says_that_a_handover_waits_too_long(team, waiting):
    make_older(30)
    [task] = Browser(team.bilal).get("/api/dashboard").json()["tasks"]
    assert task["text"] == "Waiting more than 24 hours: confirm that you received"
