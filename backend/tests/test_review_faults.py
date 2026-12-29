"""One test for each fault that the review found. The numbers are those in docs/REVIEW.md."""

import json
from smtplib import SMTPRecipientsRefused

import pytest
from django.conf import settings as real_settings
from django.core import mail
from django.core.management import call_command

from custody.handovers import send_handover
from custody.models import CustodyEntry, Handover
from custody.services import append_entry, person
from evidence.services import add_outside_file, record_outcome, register_exhibit
from export.checkpoints import check_record
from export.services import build_export, make_package
from reports.models import Report
from reports.pdf import evidence_lines

from .conftest import PHONE, PNG, Browser, upload
from .test_custody import change_in_database
from .test_export import approved, closed  # noqa: F401
from .test_reminders import make_older
from .test_verifier import Export, export  # noqa: F401

pytestmark = pytest.mark.django_db
OTHER_SERIAL = "UPDATE evidence_exhibit SET serial_number = %s"


def insert_entry_after_closing(team, phone) -> None:
    """A technician adds an entry with a correct hash. The trigger does not stop an insert."""
    details = {"exhibit_id": str(phone.pk), "exhibit": "E01", "to": person(team.bilal)}
    append_entry(
        case_id=team.case.pk, action="HANDOVER_ACCEPTED", actor=team.bilal, details=details
    )
    change_in_database("UPDATE evidence_exhibit SET holder_id = %s", [team.bilal.pk])


def test_1_entry_after_closing_is_found_by_the_server(team, phone, closed):  # noqa: F811
    insert_entry_after_closing(team, phone)
    last = CustodyEntry.objects.filter(case=closed).count()
    assert check_record(closed.pk) == {"valid": False, "broken_at": last}
    assert Browser(team.sana).get(f"/api/cases/{closed.pk}/export").status_code == 409


def test_1_entry_after_closing_is_found_by_the_checker(team, phone, closed, tmp_path):  # noqa: F811
    insert_entry_after_closing(team, phone)
    code, text = Export(make_package(closed), tmp_path).check()
    assert code == 1
    assert "after the case was closed" in text


def test_2_checker_names_the_case_and_the_export_time(export):  # noqa: F811
    text = export.check()[1]
    package = json.loads(export.files["package.json"])
    assert package["case_number"] in text
    assert package["exported_at"] in text


@pytest.mark.parametrize(
    ("sql", "values"),
    [
        (OTHER_SERIAL, ["SN-9"]),
        ("UPDATE evidence_digitalfile SET name = %s", ["other.png"]),
        ("UPDATE evidence_digitalfile SET number = %s", ["E09-P1"]),
    ],
)
def test_3_changed_table_stops_approval(team, sent_report, sql, values):
    change_in_database(sql, values)
    answer = Browser(team.sana).send("POST", f"reports/{sent_report.pk}/approve")
    assert answer.status_code == 409
    assert "E01" in answer.json()["message"]
    checks = Browser(team.sana).get(f"/api/reports/{sent_report.pk}").json()["checks"]
    assert not checks["custody_unchanged"]


def test_3_changed_table_stops_closing(team, phone, approved):  # noqa: F811
    record_outcome(phone.pk, team.ali, outcome="KEPT", note="Locker 3")
    change_in_database(OTHER_SERIAL, ["SN-9"])
    assert Browser(team.sana).send("POST", f"cases/{approved.pk}/close").status_code == 409


def test_3_changed_table_stops_the_export(team, closed):  # noqa: F811
    change_in_database("UPDATE evidence_exhibit SET outcome_note = %s", ["someone else"])
    assert Browser(team.sana).get(f"/api/cases/{closed.pk}/export").status_code == 409


def test_3_normal_changes_do_not_stop_the_export(team, closed):  # noqa: F811
    team.ali.first_name = "Alina"  # a new name must not look like a changed record
    team.ali.save()
    assert build_export(closed.pk)


@pytest.mark.parametrize("name", ["sequence", "action", "actor", "prev_hash", "entry_hash"])
def test_4_changed_name_of_a_part_names_the_entry(export, name):  # noqa: F811
    text = export.files["custody.json"].decode()
    at = text.index(f'"{name}"', text.index('"sequence": 3') + 13)
    number = 4 if name != "entry_hash" else 3
    if name in ("action", "actor", "prev_hash"):
        number = 3
    export.files["custody.json"] = (text[: at + 1] + "X" + text[at + 2 :]).encode()
    code, answer = export.check()
    assert code == 1
    assert f"Entry {number} is wrong" in answer


def test_5_changed_byte_in_the_zip_gives_a_plain_answer(export, tmp_path):  # noqa: F811
    export.check()  # writes the ZIP
    from .test_verifier import CHECKER, subprocess, sys

    content = export.path.read_bytes()
    for at in range(60, len(content), len(content) // 12):
        changed = tmp_path / "changed.zip"
        changed.write_bytes(content[:at] + bytes([content[at] ^ 0xFF]) + content[at + 1 :])
        command = [sys.executable, str(CHECKER), str(changed)]
        done = subprocess.run(command, capture_output=True, text=True)
        assert "Traceback" not in done.stderr, at
        assert done.returncode in (1, 2), at


def test_6_many_failed_logins_do_not_push_out_a_lock():
    assert real_settings.CACHES["default"]["OPTIONS"]["MAX_ENTRIES"] >= 100_000


@pytest.mark.parametrize("address", ["password/change", "email", "providers"])
def test_7_unused_account_addresses_are_closed(team, address):
    path = f"/_allauth/browser/v1/account/{address}"
    data = {"new_password": "another-long-passphrase", "email": "new@example.com"}
    answer = Browser(team.ali).post(path, data, content_type="application/json")
    assert answer.status_code == 404
    team.ali.refresh_from_db()
    assert not team.ali.has_usable_password()


@pytest.mark.parametrize("name", ["file_id", "sha256"])
def test_8_review_page_opens_when_the_record_was_changed(team, sent_report, name):
    sql = "UPDATE custody_custodyentry SET details = details - %s WHERE action = 'FILE_ADDED'"
    change_in_database(sql, [name])
    answer = Browser(team.hina).get(f"/api/reports/{sent_report.pk}")
    assert answer.status_code == 200
    checks = answer.json()["checks"]
    assert (checks["custody_unchanged"], checks["hashes_match"]) == (False, False)


def test_9_one_failed_email_does_not_stop_the_others(team, phone, monkeypatch):
    second = register_exhibit(team.case.pk, team.ali, photo=upload(PNG), **PHONE)
    send_handover(phone.pk, team.ali, receiver=team.bilal.pk, purpose="Copy")
    send_handover(second.pk, team.ali, receiver=team.hina.pk, purpose="Look")
    make_older(30)
    really_send = mail.EmailMessage.send

    def refuse_bilal(message, *args, **kwargs):
        if message.to == [team.bilal.email]:
            raise SMTPRecipientsRefused({})
        return really_send(message, *args, **kwargs)

    monkeypatch.setattr(mail.EmailMessage, "send", refuse_bilal)
    call_command("send_reminders")
    assert [one.to for one in mail.outbox] == [[team.hina.email]]
    assert Handover.objects.get(receiver=team.bilal).reminded_at is None  # tried again later


@pytest.mark.parametrize("address", ["cases", "people"])
def test_13_search_with_a_zero_byte_is_refused(team, address):
    assert Browser(team.sana).get(f"/api/{address}?search=%00").status_code == 400


def test_14_too_large_text_is_refused(team):
    answer = Browser(team.ali).send("PATCH", "me", {"name": "x" * 20_000_000})
    assert answer.status_code == 400


def test_16_pdf_says_who_calculated_a_hash(team, phone):
    values = {"name": "disk.dd", "size": 5, "sha256": "a" * 64, "tool": "FTK Imager"}
    add_outside_file(phone, team.ali, **values)
    lines = evidence_lines(Report(case=team.case))
    assert "typed by a person" in lines[-1]
    assert "typed by a person" not in lines[1]
