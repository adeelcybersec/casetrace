"""The custody chain. The first tests for it are in test_core.py."""

from datetime import timedelta

import pytest
from django.db import connection
from django.utils import timezone

from custody.handovers import send_handover
from custody.models import Handover
from custody.services import append_entry, verify_chain

from .conftest import Browser

pytestmark = pytest.mark.django_db


def change_in_database(sql: str, values: list) -> None:
    """Act as a technician who can switch the trigger off."""
    with connection.cursor() as cursor:
        cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
        cursor.execute("ALTER TABLE custody_custodyentry DISABLE TRIGGER custody_append_only")
        cursor.execute(sql, values)
        cursor.execute("ALTER TABLE custody_custodyentry ENABLE TRIGGER custody_append_only")


def add_entries(team, number: int) -> None:
    for count in range(number):
        details = {"reason": f"Reason {count}"}
        append_entry(case_id=team.case.pk, action="CASE_REOPENED", actor=team.sana, details=details)


def test_changed_entry_is_named(team):
    add_entries(team, 4)
    change_in_database(
        "UPDATE custody_custodyentry SET details = %s WHERE sequence = 3",
        ['{"reason": "Reason X"}'],
    )
    assert verify_chain(team.case.pk) == {"valid": False, "broken_at": 3}
    record = Browser(team.hina).get(f"/api/cases/{team.case.pk}/custody").json()
    assert (record["valid"], record["broken_at"]) == (False, 3)


def test_deleted_entry_is_noticed(team):
    add_entries(team, 4)
    change_in_database("DELETE FROM custody_custodyentry WHERE sequence = %s", [2])
    assert verify_chain(team.case.pk) == {"valid": False, "broken_at": 3}


def test_page_opens_even_when_an_entry_cannot_be_read(team):
    change_in_database("UPDATE custody_custodyentry SET details = %s, action = 'NEW'", ["[]"])
    record = Browser(team.hina).get(f"/api/cases/{team.case.pk}/custody").json()
    assert record["entries"][0]["summary"] == "NEW (this entry cannot be read)"
    assert record["broken_at"] == 1


def test_dashboard_says_that_a_handover_waits_too_long(team, phone):
    send_handover(phone.pk, team.ali, receiver=team.bilal.pk, purpose="Make a copy")
    Handover.objects.update(sent_at=timezone.now() - timedelta(hours=30))
    [task] = Browser(team.bilal).get("/api/dashboard").json()["tasks"]
    assert task["text"] == "Waiting more than 24 hours: confirm that you received"
