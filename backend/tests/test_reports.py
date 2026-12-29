"""Writing and reviewing reports. The approval tests were written before the code."""

import hashlib

import pytest

from cases.models import CaseMember
from custody.models import CustodyEntry
from evidence import storage
from export.models import Checkpoint
from reports.models import Report

from .conftest import TEXT, Browser
from .test_custody import change_in_database

pytestmark = pytest.mark.django_db


def act(user, report, action, **data):
    return Browser(user).send("POST", f"reports/{report.pk}/{action}", data)


def state_of(case) -> str:
    case.refresh_from_db()
    return case.state


def test_author_cannot_approve_own_report(team, sent_report):
    assert act(team.bilal, sent_report, "approve").status_code == 403
    assert act(team.bilal, sent_report, "return", comment="Fine").status_code == 403
    # Even if the database gives the author the manager's role, the author's name still counts.
    CaseMember.objects.filter(user=team.bilal).update(role="MANAGER")
    reply = act(team.bilal, sent_report, "approve")
    assert reply.status_code == 403
    assert "wrote" in reply.json()["message"]
    assert state_of(team.case) == "IN_REVIEW"


def test_only_manager_approves(team, sent_report):
    for person in (team.hina, team.ali):
        assert act(person, sent_report, "approve").status_code == 403
    assert act(team.sana, sent_report, "approve").json()["state"] == "APPROVED"
    assert state_of(team.case) == "APPROVED"
    assert act(team.sana, sent_report, "approve").status_code == 409


def test_return_needs_a_comment(team, sent_report):
    assert act(team.sana, sent_report, "return", comment=" ").status_code == 400
    assert state_of(team.case) == "IN_REVIEW"


def test_returned_report_reopens_the_case(team, sent_report):
    reply = act(team.sana, sent_report, "return", comment="Explain the method").json()
    assert reply["review"]["comment"] == "Explain the method"
    assert state_of(team.case) == "OPEN"
    [task] = Browser(team.bilal).get("/api/dashboard").json()["tasks"]
    assert task["kind"] == "RETURNED_REPORT"


def test_manager_sees_a_review_task(team, sent_report):
    [task] = Browser(team.sana).get("/api/dashboard").json()["tasks"]
    assert (task["kind"], task["report_id"]) == ("REVIEW", sent_report.pk)
    assert Browser(team.ali).get("/api/dashboard").json()["tasks"] == []


def test_pdf_hash_is_in_custody_entry(team, sent_report):
    act(team.sana, sent_report, "approve")
    report = Report.objects.get()
    entry = CustodyEntry.objects.last()
    assert (entry.action, entry.details["version"]) == ("REPORT_APPROVED", 1)
    with storage.open_file(report.pdf_key) as pdf:
        content = pdf.read()
    assert content.startswith(b"%PDF")
    assert hashlib.sha256(content).hexdigest() == entry.details["sha256"] == report.pdf_sha256
    checkpoint = Checkpoint.objects.get()
    assert (checkpoint.entry_count, checkpoint.last_hash) == (entry.sequence, entry.entry_hash)


def test_changed_record_stops_approval(team, sent_report):
    change_in_database("UPDATE custody_custodyentry SET details = %s WHERE sequence = 2", ["{}"])
    assert (
        not Browser(team.hina)
        .get(f"/api/reports/{sent_report.pk}")
        .json()["checks"]["custody_unchanged"]
    )
    assert act(team.sana, sent_report, "approve").status_code == 409
    assert state_of(team.case) == "IN_REVIEW"


@pytest.mark.parametrize("missing", ["summary", "method", "limits", "findings"])
def test_empty_report_cannot_be_sent(team, draft, missing):
    text = TEXT | {missing: [] if missing == "findings" else " "}
    assert Browser(team.bilal).send("PUT", f"reports/{draft.pk}", text).status_code == 200
    reply = act(team.bilal, draft, "send")
    assert reply.status_code == 400
    assert set(reply.json()["fields"]) == {"finding" if missing == "findings" else missing}


def test_only_author_changes_and_sends_a_draft(team, draft):
    for person in (team.ali, team.sana):
        assert Browser(person).send("PUT", f"reports/{draft.pk}", TEXT).status_code == 403
        assert act(person, draft, "send").status_code == 403


def test_case_has_one_unfinished_version(team, draft):
    address = f"cases/{team.case.pk}/reports"
    assert Browser(team.ali).send("POST", address).status_code == 409


def test_approved_report_cannot_change(team, sent_report):
    act(team.sana, sent_report, "approve")
    assert Browser(team.bilal).send("PUT", f"reports/{sent_report.pk}", TEXT).status_code == 409
    Browser(team.sana).send("POST", f"cases/{team.case.pk}/reopen", {"reason": "New phone"})
    assert Browser(team.bilal).send("PUT", f"reports/{sent_report.pk}", TEXT).status_code == 409
    second = Browser(team.bilal).send("POST", f"cases/{team.case.pk}/reports").json()
    assert (second["version"], second["summary"]) == (2, TEXT["summary"])
    assert second["findings"][0]["text"] == TEXT["findings"][0]["text"]


def test_finding_uses_only_evidence_of_this_case(team, draft):
    other = "00000000-0000-4000-8000-000000000000"
    text = TEXT | {"findings": [{"text": "One", "exhibit_id": other}]}
    assert Browser(team.bilal).send("PUT", f"reports/{draft.pk}", text).status_code == 400


def test_pdf_accepts_text_that_looks_like_code(team, draft):
    Browser(team.bilal).send("PUT", f"reports/{draft.pk}", TEXT | {"summary": "<b>a</i> & <x"})
    act(team.bilal, draft, "send")
    assert act(team.sana, draft, "approve").status_code == 200


def test_pdf_link_exists_only_after_approval(team, sent_report):
    address = f"/api/reports/{sent_report.pk}/pdf"
    assert Browser(team.ali).get(address).status_code == 409
    act(team.sana, sent_report, "approve")
    answer = Browser(team.ali).get(Browser(team.ali).get(address).json()["link"])
    assert b"".join(answer.streaming_content).startswith(b"%PDF")
