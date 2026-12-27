"""Checkpoints, closing a case and the export file."""

import pytest
from django.db import connection

from custody.handovers import send_handover
from custody.models import CustodyEntry
from custody.services import canonical, entry_payload, verify_chain
from evidence.services import record_outcome
from export import signing
from export.checkpoints import check_record
from export.models import Checkpoint
from reports.services import approve_report

from .conftest import Browser
from .test_custody import change_in_database

pytestmark = pytest.mark.django_db


@pytest.fixture
def approved(team, phone, sent_report):
    """The report is approved, and Ali still holds the phone."""
    approve_report(sent_report.pk, team.hina)
    return team.case


@pytest.fixture
def closed(team, phone, approved):
    record_outcome(phone.pk, team.ali, outcome="RETURNED", note="the hostel office")
    assert close(team).status_code == 200
    return approved


def close(team, user=None):
    return Browser(user or team.sana).send("POST", f"cases/{team.case.pk}/close")


def rebuild_chain(case_id) -> None:
    """Act as a technician who recalculates every hash after a change."""
    before = "0" * 64
    for entry in CustodyEntry.objects.filter(case_id=case_id).order_by("sequence"):
        entry.prev_hash = before
        before = signing.hashlib.sha256(canonical(entry_payload(entry))).hexdigest()
        change_in_database(
            "UPDATE custody_custodyentry SET prev_hash = %s, entry_hash = %s WHERE id = %s",
            [entry.prev_hash, before, entry.pk],
        )


def change_entry(number: int) -> None:
    sql = "UPDATE custody_custodyentry SET details = details || %s WHERE sequence = %s"
    change_in_database(sql, ['{"seal_number": "S-9999"}', number])


def test_checkpoint_finds_rebuilt_chain(team, approved):
    assert check_record(approved.pk) == {"valid": True}
    change_entry(2)
    rebuild_chain(approved.pk)
    assert verify_chain(approved.pk)["valid"]  # the chain alone looks correct
    assert check_record(approved.pk) == {"valid": False, "broken_at": 4}


def test_case_page_finds_removed_last_entry(team, closed):
    change_in_database("DELETE FROM custody_custodyentry WHERE action = %s", ["CASE_CLOSED"])
    record = Browser(team.ali).get(f"/api/cases/{closed.pk}/custody").json()
    assert (record["valid"], record["broken_at"]) == (False, 6)


@pytest.mark.parametrize("signature", ["00" * 64, "not hexadecimal"])
def test_false_checkpoint_is_found(team, approved, signature):
    Checkpoint.objects.update(signature=signature)
    assert not check_record(approved.pk)["valid"]


def test_removed_checkpoint_is_found(team, approved):
    Checkpoint.objects.all().delete()
    assert check_record(approved.pk) == {"valid": False, "broken_at": 4}


def test_signing_key_is_not_in_database(approved, settings):
    secret = settings.SIGNING_KEY_FILE.read_text().splitlines()[1]
    with connection.cursor() as cursor:
        for table in connection.introspection.table_names():
            cursor.execute(
                f'SELECT count(*) FROM "{table}" t WHERE t::text LIKE %s', [f"%{secret}%"]
            )
            assert cursor.fetchone()[0] == 0, table


def test_signing_key_is_never_replaced(settings):
    with pytest.raises(FileExistsError):
        signing.make_key_file(settings.SIGNING_KEY_FILE)


def test_missing_key_gives_a_plain_message(team, sent_report, settings, tmp_path):
    settings.SIGNING_KEY_FILE = tmp_path / "missing.pem"
    reply = Browser(team.hina).send("POST", f"reports/{sent_report.pk}/approve")
    assert reply.status_code == 409
    assert "signing key" in reply.json()["message"]


def test_case_without_approved_report_cannot_close(team, phone):
    record_outcome(phone.pk, team.ali, outcome="KEPT", note="Locker 3")
    assert close(team).status_code == 409


def test_case_with_pending_handover_cannot_close(team, phone, approved):
    send_handover(phone.pk, team.ali, receiver=team.bilal.pk, purpose="Return it")
    assert close(team).status_code == 409


def test_case_with_item_without_outcome_cannot_close(team, approved):
    closing = Browser(team.sana).get(f"/api/cases/{approved.pk}/closing").json()
    wrong = [one["text"] for one in closing["conditions"] if not one["met"]]
    assert wrong == ["E01 has no outcome yet"]
    assert close(team).status_code == 409


def test_case_with_changed_record_cannot_close(team, phone, approved):
    record_outcome(phone.pk, team.ali, outcome="KEPT", note="Locker 3")
    change_entry(2)
    assert close(team).status_code == 409


def test_closing_adds_an_entry_and_a_checkpoint(team, closed):
    closed.refresh_from_db()
    assert closed.state == "CLOSED"
    entry = CustodyEntry.objects.last()
    assert (entry.action, entry.details) == ("CASE_CLOSED", {"exhibits": 1})
    assert Checkpoint.objects.last().last_hash == entry.entry_hash
    assert close(team).status_code == 409


def test_only_lead_of_closed_case_can_export(team, approved, phone):
    address = f"/api/cases/{approved.pk}/export"
    assert Browser(team.sana).get(address).status_code == 409
    record_outcome(phone.pk, team.ali, outcome="KEPT", note="Locker 3")
    close(team)
    assert Browser(team.hina).get(address).status_code == 403
    answer = Browser(team.sana).get(address)
    assert answer.status_code == 200
    assert answer["Content-Type"] == "application/zip"
    assert answer.content[:2] == b"PK"


def test_changed_record_is_not_exported(team, closed):
    change_entry(2)
    assert Browser(team.sana).get(f"/api/cases/{closed.pk}/export").status_code == 409
