"""The whole story of the build specification, through the addresses only."""

import subprocess
import sys

import pytest
from django.core import mail
from django.core.management import CommandError, call_command
from django.utils import timezone

from cases.models import Case
from custody.models import CustodyEntry
from export.checkpoints import check_record
from notifications.models import Notification

from .conftest import PHONE, PNG, TEXT, Browser, make_user, upload
from .test_verifier import CHECKER


@pytest.mark.django_db
def test_stolen_phone_story(tmp_path):
    sana_user = make_user("Sana", can_create_cases=True)
    ali_user, bilal_user, hina_user = (make_user(name) for name in ("Ali", "Bilal", "Hina"))
    sana, ali, bilal, hina = map(Browser, (sana_user, ali_user, bilal_user, hina_user))

    def ok(answer):
        assert answer.status_code in (200, 201), answer.content
        return answer.json()

    # Sana opens a case for a stolen phone.
    data = {"title": "Stolen phone", "authority": "Letter 12", "analysts": [str(hina_user.pk)]}
    data["investigators"] = [str(ali_user.pk), str(bilal_user.pk)]
    case = ok(sana.send("POST", "cases", data))["id"]

    # Ali registers the phone with a photo and hands it to Hina, the analyst, who accepts.
    form = PHONE | {"photo": upload(PNG, "phone.png")}
    phone = ok(ali.post(f"/api/cases/{case}/exhibits", form))["id"]
    data = {"receiver": str(hina_user.pk), "purpose": "Make a copy"}
    ok(ali.send("POST", f"exhibits/{phone}/handovers", data))
    [handover] = hina.get("/api/handovers").json()
    assert ok(hina.send("POST", f"handovers/{handover['id']}/accept"))["entry"] == 4

    # Hina records findings and writes a report. Sana returns it once, then approves it.
    ok(hina.send("POST", f"cases/{case}/notes", {"text": "One photo is new", "exhibit": phone}))
    for decision in ("return", "approve"):
        report = ok(hina.send("POST", f"cases/{case}/reports"))["id"]
        ok(hina.send("PUT", f"reports/{report}", TEXT))
        ok(hina.send("POST", f"reports/{report}/send"))
        ok(sana.send("POST", f"reports/{report}/{decision}", {"comment": "Explain the method"}))

    # Hina records the outcome, and Sana closes the case.
    data = {"outcome": "RETURNED", "note": "the hostel office"}
    ok(hina.send("POST", f"exhibits/{phone}/outcome", data))
    ok(sana.send("POST", f"cases/{case}/close"))
    assert list(CustodyEntry.objects.order_by("sequence").values_list("action", flat=True)) == [
        "CASE_OPENED",
        "EXHIBIT_REGISTERED",
        "FILE_ADDED",
        "HANDOVER_ACCEPTED",
        "REPORT_APPROVED",
        "OUTCOME_RECORDED",
        "CASE_CLOSED",
    ]

    # A lawyer checks the signed file.
    path = tmp_path / "case.zip"
    path.write_bytes(sana.get(f"/api/cases/{case}/export").content)
    fingerprint = sana.get(f"/api/cases/{case}/closing").json()["fingerprint"]

    def check():
        command = [sys.executable, str(CHECKER), str(path), "--fingerprint", fingerprint]
        return subprocess.run(command, capture_output=True, text=True).stdout

    assert "The record is unchanged" in check()


@pytest.mark.django_db
def test_seed_demo_makes_three_correct_cases(settings, capsys):
    settings.DEBUG = True
    call_command("seed_demo")
    states = Case.objects.order_by("pk").values_list("state", flat=True)
    assert list(states) == ["OPEN", "IN_REVIEW", "CLOSED"]
    assert all(check_record(case.pk)["valid"] for case in Case.objects.all())
    with pytest.raises(CommandError):
        call_command("seed_demo")


# transaction=True, because notices are emailed only when the command's transaction really commits.
@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("options", [[], ["--many"]])
def test_seed_demo_emails_nobody(settings, options):
    settings.DEBUG = True
    call_command("seed_demo", *options)
    assert Notification.objects.exists()
    assert mail.outbox == []


@pytest.mark.django_db
def test_seed_demo_many_spreads_valid_cases_over_a_year(settings):
    settings.DEBUG = True
    call_command("seed_demo", "--many")
    cases = Case.objects.all()
    assert cases.count() == 32
    assert all(check_record(case.pk)["valid"] for case in cases)
    months = {case.created_at.strftime("%Y-%m") for case in cases}
    assert len(months) >= 6
    assert max(case.created_at for case in cases) <= timezone.now()


@pytest.mark.django_db
def test_seed_demo_many_puts_a_named_person_in_cases(settings):
    settings.DEBUG = True
    person = make_user("Asma", organization=None)
    call_command("seed_demo", "--many", "--for", person.email)
    assert person.membership.organization.name == "Lakeside Training Laboratory"
    roles = set(person.memberships.values_list("role", flat=True))
    assert roles == {"INVESTIGATOR", "ANALYST"}
    with pytest.raises(CommandError):
        call_command("seed_demo", "--many", "--for", "nobody@example.com")
    # Someone of another organization is never put into these cases.
    with pytest.raises(CommandError):
        call_command("seed_demo", "--many", "--for", make_user("Zoya").email)
