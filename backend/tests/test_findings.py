"""CR-05: what emails, browser histories, Windows logs and Office documents tell."""

import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

import pytest

from cases.services import open_case
from evidence.examination import EXAMINER
from evidence.services import add_file, register_exhibit

from .conftest import PHONE, PNG, Browser, upload

sys.path.append(str(EXAMINER.parent))
import read_browser  # noqa: E402
import read_email  # noqa: E402
import read_events  # noqa: E402
import run_tools  # noqa: E402

SAMPLES = Path(__file__).parent / "samples"
MAIL = (SAMPLES / "phishing.eml").read_bytes()
HISTORY = (SAMPLES / "History").read_bytes()


@pytest.fixture(autouse=True)
def new_start(monkeypatch):
    """The examiner is a new program each time, but here it stays loaded for all tests."""
    monkeypatch.setattr(run_tools, "STARTED", time.monotonic())


def sentences(report: dict) -> str:
    return "\n".join(text for text, _ in report["alerts"])


def test_phishing_signs_are_named():
    alerts = sentences(read_email.read(MAIL))
    for text in (
        "The sender is not confirmed: SPF, DMARC failed",
        "Answers go to collect.example.info, not to example.net",
        "The name shows bank.example.org, but the sender is example.net",
        "A link shows www.bank.example.org but opens bank-secure.example.net",
        "The attachment statement.pdf.js can run as a program",
    ):
        assert text in alerts


def test_normal_email_gives_no_alert():
    mail = b"From: Ali <ali@example.com>\nReply-To: ali@mail.example.com\nSubject: Hi\n\nHello\n"
    assert read_email.read(mail)["alerts"] == []


def test_email_shows_its_way_in_utc():
    report = read_email.read(MAIL.replace(b"08:58:09 +0000", b"13:58:09 +0500"))
    assert report["events"][0] == {
        "time": "2026-11-28T08:58:09+00:00",
        "text": "Email passed mx.example.com from 203.0.113.77",
    }


@pytest.mark.parametrize(
    ("host", "owner"),
    [("www.bank.com", "bank.com"), ("mail.bank.com.pk", "bank.com.pk"), ("x", "x"), ("", "")],
)
def test_owner_of_a_site(host, owner):
    assert read_email.owner_of(host) == owner


def test_browser_history_is_read():
    report = read_browser.read(HISTORY)
    texts = [one["text"] for one in report["events"]]
    assert "Searched for: how to clear event log" in texts
    assert "Downloaded viewer.exe from https://files.example.net/viewer" in texts
    assert report["events"][-3]["time"].startswith("2026-11-28T")
    assert sentences(report) == "A program was downloaded: viewer.exe"


def test_history_in_the_two_file_mode_is_read():
    assert read_browser.read(HISTORY[:18] + b"\x02\x02" + HISTORY[20:])["events"]


def event(number: int, **values):
    return number, "2026-11-28T09:00:00+00:00", "PC-1", read_events.Values(values)


def login(number: int, times: int = 1):
    return [event(number, TargetUserName="ali", IpAddress="203.0.113.77", LogonType="3")] * times


@pytest.mark.parametrize(("failures", "alerts"), [(4, 0), (5, 1)])
def test_password_guessing_needs_five_failures(failures, alerts):
    assert len(read_events.explain(login(4625, failures))["alerts"]) == alerts


def test_login_after_guessing_is_one_alert():
    report = read_events.explain(login(4625, 6) + login(4624))
    text = "ali logged in from 203.0.113.77 after 6 wrong passwords"
    assert report["alerts"] == [(text, "T1110")]


def test_erased_log_is_an_alert():
    report = read_events.explain([event(1102, SubjectUserName="ali")])
    assert report["alerts"] == [("The security log was erased by ali", "T1070.001")]


def test_real_windows_log_is_read():
    alerts = sentences(read_events.read((SAMPLES / "new-user.evtx").read_bytes()))
    assert "A new user was made: IEUser" in alerts
    assert "IEUser became an administrator" in alerts


def finding(level, title="User Added To Local Admin Grp"):
    time = "2013-10-23T16:22:40.004750Z"
    return {"Timestamp": time, "RuleTitle": title, "Level": level, "MitreTags": "T1098"}


def test_hayabusa_findings_become_alerts():
    empty = read_events.explain([])
    report = run_tools.add_hayabusa(empty, [finding("high")] * 2 + [finding("low", "Small")])
    assert report["alerts"] == [("User Added To Local Admin Grp (high, 2 times)", "T1098")]


def test_our_alert_stays_when_no_shared_rule_replaces_it():
    ours = read_events.explain([event(1102, SubjectUserName="ali")])
    for findings in ([], [finding("low", "Small")], [finding("high")]):
        alerts = sentences(run_tools.add_hayabusa(ours, findings))
        assert "The security log was erased by ali" in alerts
    guessed = read_events.explain([event(4720, TargetUserName="eve"), event(1102)])
    replaced = run_tools.add_hayabusa(guessed, [finding("high") | {"MitreTags": "T1136.001"}])
    assert "A new user was made" not in sentences(replaced)


def test_hayabusa_events_have_a_time():
    report = run_tools.add_hayabusa(read_events.explain([]), [finding("high")] * 3)
    assert Counter(one["time"] for one in report["events"]) == {"2013-10-23T16:22:40+00:00": 3}


def test_failure_of_hayabusa_is_said_and_keeps_our_reading(monkeypatch):
    def fail(content):
        raise subprocess.TimeoutExpired("hayabusa", 120)

    monkeypatch.setattr(run_tools, "run_hayabusa", fail)
    report = run_tools.with_hayabusa(read_events.explain([event(1102)]), b"")
    assert ["Hayabusa", "It did not finish this log."] in report["facts"]
    assert sentences(report) == "The security log was erased by unknown"


@pytest.mark.skipif(not run_tools.has_hayabusa(), reason="Only the Docker image has Hayabusa")
def test_real_hayabusa_finds_the_new_administrator():
    found = run_tools.run_hayabusa((SAMPLES / "new-user.evtx").read_bytes())
    assert "User Added To Local Admin Grp" in {one["RuleTitle"] for one in found}


def test_macro_that_starts_by_itself_is_the_stronger_alert():
    found = [("AutoExec", "AutoOpen", "Runs when opened"), ("Suspicious", "Shell", "May run")]
    assert "starts by itself" in sentences(run_tools.explain_macros(found))
    assert sentences(run_tools.explain_macros(found[:1])) == "The document contains a macro"


@pytest.fixture
def laptop(team, phone):
    file = add_file(phone, team.ali, upload((SAMPLES / "laptop.dd").read_bytes(), "laptop.dd"))
    assert Browser(team.ali).send("POST", f"files/{file.pk}/examination").status_code == 201
    return file


@pytest.mark.django_db
def test_timeline_joins_all_files_in_order(team, laptop):
    lines = Browser(team.hina).get(f"/api/cases/{team.case.pk}/timeline").json()["lines"]
    times = [line["time"] for line in lines]
    assert times == sorted(times)
    assert {"UTC", "disk time"} == {line["clock"] for line in lines}
    text = [line["text"] for line in lines]
    passed = text.index("Email passed mx.example.com from 203.0.113.77")
    assert passed < text.index("Searched for: how to clear event log")


@pytest.mark.django_db
def test_indicator_links_only_cases_of_this_person(team, laptop):
    people = {"investigators": [team.ali.pk], "reviewers": [team.hina.pk]}
    second = open_case(team.sana, title="Second", authority="Letter 13", **people)
    item = register_exhibit(second.pk, team.ali, photo=upload(PNG, "a.png"), **PHONE)
    mail = add_file(item, team.ali, upload(MAIL, "mail.eml"))
    Browser(team.ali).send("POST", f"files/{mail.pk}/examination")

    def linked(user):
        found = Browser(user).get(f"/api/cases/{team.case.pk}/indicators").json()
        return next(one for one in found if one["value"] == "203.0.113.77")["cases"]

    assert linked(team.ali) == [{"id": second.pk, "number": second.number}]
    assert linked(team.bilal) == []  # Bilal is not in the second case


@pytest.mark.django_db
def test_damaged_files_do_not_stop_the_examination(team, phone):
    for name, content in (
        ("a.evtx", b"ElfFile\x00" + b"\xff" * 5000),
        ("History", HISTORY[:3000]),
        ("b.eml", b"From: \xff\xfe\nDate: x\nReceived: ;\n\n"),
        ("c.docx", b"PK\x03\x04" + b"\x00" * 100),
    ):
        file = add_file(phone, team.ali, upload(content, name))
        answer = Browser(team.ali).send("POST", f"files/{file.pk}/examination")
        assert answer.status_code == 201, name
