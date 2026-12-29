"""Every address of a case, for every role and for an outsider."""

import re
from datetime import date

import pytest

from config import urls
from custody.handovers import send_handover
from reports.services import start_version
from tasks.services import create_task

from .conftest import Browser, make_user

M, I, A = "sana", "ali", "hina"  # manager, investigator and analyst

# Method, address, and who gets past the role check. The input is empty on purpose, so an allowed
# person gets 200, 400 or 409, and nobody changes anything.
ADDRESSES = [
    ("GET", "cases/{case}", {M, I, A}),
    ("POST", "cases/{case}/members", {M}),
    ("POST", "cases/{case}/reopen", {M}),
    ("GET", "cases/{case}/custody", {M, I, A}),
    ("GET", "cases/{case}/exhibits", {M, I, A}),
    ("POST", "cases/{case}/exhibits", {M, I}),
    ("GET", "exhibits/{exhibit}", {M, I, A}),
    ("POST", "exhibits/{exhibit}/files", {M, I, A}),
    ("POST", "exhibits/{exhibit}/outside-files", {M, I, A}),
    ("POST", "files/{file}/hash-checks", {M, I, A}),
    ("GET", "files/{file}/link", {M, I, A}),
    # Being the holder, sender or receiver is a rule about one item, not about a role.
    ("POST", "exhibits/{exhibit}/outcome", {M, I, A}),
    ("POST", "exhibits/{exhibit}/handovers", {M, I, A}),
    ("POST", "handovers/{handover}/reject", {M, I, A}),
    ("POST", "handovers/{handover}/accept", {A}),
    ("POST", "handovers/{handover}/cancel", {I}),
    ("GET", "cases/{case}/notes", {M, I, A}),
    ("POST", "cases/{case}/notes", {M, I, A}),
    ("GET", "cases/{case}/tasks", {M, I, A}),
    ("POST", "cases/{case}/tasks", {M, I}),
    # Being the assignee is a rule about one task, so every role passes the role check.
    ("POST", "tasks/{task}", {M, I, A}),
    ("GET", "cases/{case}/reports", {M, I, A}),
    ("POST", "cases/{case}/reports", {I, A}),
    ("GET", "reports/{report}", {M, I, A}),
    ("PUT", "reports/{report}", {I, A}),
    ("POST", "reports/{report}/send", {I}),  # Ali wrote it, and only the author can send it
    ("POST", "reports/{report}/approve", {M}),
    ("POST", "reports/{report}/return", {M}),
    ("GET", "reports/{report}/pdf", {M, I, A}),
    ("GET", "cases/{case}/closing", {M}),
    ("POST", "cases/{case}/close", {M}),
    ("GET", "cases/{case}/export", {M}),
]
NOT_ABOUT_ONE_CASE = {
    "me",
    "people",
    "users",
    "users/{user}",
    "dashboard",
    "audit",
    "organization",
    "organization/members/{user}",
    "organizations",
    "organizations/{organization}/join",
    "join-requests/{request}/accept",
    "join-requests/{request}/refuse",
    "organization/invitations",
    "invitations/{invitation}/accept",
    "invitations/{invitation}/decline",
    "me/settings",
    "notifications",
    "notifications/read",
    "notifications/{notice}/read",
    "cases",
    "evidence",
    "handovers",
    "local-files/<str:token>",
}


@pytest.fixture
def ids(team, phone):
    handover = send_handover(phone.pk, team.ali, receiver=team.hina.pk, purpose="Review")
    file = phone.files.get()
    return {
        "case": team.case.pk,
        "exhibit": phone.pk,
        "file": file.pk,
        "handover": handover.pk,
        "report": start_version(team.case.pk, team.ali).pk,
        "task": create_task(
            team.case.pk, team.sana, assignee=team.hina.pk, title="Copy", deadline=date(2027, 1, 1)
        ).pk,
    }


def request_as(user, method, address):
    if method == "POST" and address.endswith(("/exhibits", "/files")):
        return Browser(user).post(f"/api/{address}")  # these two accept a form, not JSON
    return Browser(user).send(method, address)


@pytest.mark.parametrize(("method", "address", "allowed"), ADDRESSES)
def test_every_address_for_every_role(team, ids, method, address, allowed):
    for name in (M, I, A):
        status = request_as(getattr(team, name), method, address.format(**ids)).status_code
        assert (status != 403) == (name in allowed), f"{name} got {status}"
        assert status in {200, 201, 400, 403, 409}, f"{name} got {status}"


@pytest.mark.parametrize(("method", "address", "allowed"), ADDRESSES)
def test_outsider_gets_404(team, ids, method, address, allowed):
    admin = make_user("Omar", is_staff=True)
    for person in (team.outsider, admin):
        assert request_as(person, method, address.format(**ids)).status_code == 404
    assert request_as(None, method, address.format(**ids)).status_code == 401


def test_this_file_knows_every_address():
    """A new address without a row above makes this test fail."""
    routes = {re.sub(r"<\w+:(\w+)_id>", r"{\1}", str(one.pattern)) for one in urls.api}
    assert routes == {address for _, address, _ in ADDRESSES} | NOT_ABOUT_ONE_CASE


@pytest.mark.django_db
def test_answer_for_a_case_that_does_not_exist_is_the_same(team):
    hidden = Browser(team.outsider).get(f"/api/cases/{team.case.pk}")
    missing = Browser(team.outsider).get("/api/cases/999999")
    assert hidden.status_code == missing.status_code == 404
    assert hidden.json()["message"] == missing.json()["message"]


@pytest.mark.django_db
def test_change_without_csrf_token_is_refused(team):
    browser = Browser(team.sana)
    browser.handler.enforce_csrf_checks = True
    assert browser.send("POST", f"cases/{team.case.pk}/reopen").status_code == 403


@pytest.mark.django_db
def test_error_shows_reference_not_trace(team, monkeypatch, caplog):
    def fail(*args):
        raise RuntimeError("private evidence text")

    monkeypatch.setattr("custody.views.check_record", fail)
    answer = Browser(team.sana).get(f"/api/cases/{team.case.pk}/custody")
    assert answer.status_code == 500
    assert set(answer.json()) == {"message", "reference"}
    assert answer.json()["reference"] in caplog.text
    assert "private" not in answer.content.decode()


def test_private_text_of_an_error_is_not_logged():
    import logging
    import sys

    from config.logs import SafeFormatter

    try:
        raise RuntimeError("private evidence text")
    except RuntimeError:
        record = logging.LogRecord("x", logging.ERROR, "", 1, "failed", None, sys.exc_info())
    line = SafeFormatter("%(message)s").format(record)
    assert "RuntimeError at" in line
    assert "private" not in line


def test_very_large_request_is_refused(client):
    answer = client.generic("POST", "/_allauth/browser/v1/auth/login", CONTENT_LENGTH=2 * 1024**2)
    assert answer.status_code == 400


@pytest.mark.django_db
def test_unknown_data_address_gets_a_plain_404(client):
    answer = client.get("/api/nothing-here")
    assert answer.status_code == 404
    assert "message" in answer.json()
