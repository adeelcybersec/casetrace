"""The audit log: what it records, who may read it, and that nobody can change it."""

from datetime import date

import pytest

from audit.models import AuditEntry
from tasks.services import create_task

from .conftest import PASSWORD, Browser, make_user

pytestmark = pytest.mark.django_db


def actions() -> list[str]:
    return list(AuditEntry.objects.order_by("pk").values_list("action", flat=True))


def test_custody_entries_and_tasks_are_recorded(team, phone):
    create_task(team.case.pk, team.sana, assignee=team.hina.pk, title="Copy", deadline=date.today())
    assert actions() == ["CASE_OPENED", "EXHIBIT_REGISTERED", "FILE_ADDED", "TASK_CREATED"]
    last = AuditEntry.objects.last()
    assert (last.actor, last.case_id, last.summary) == (
        team.sana,
        team.case.pk,
        "Task given to Hina: Copy",
    )


def test_login_and_logout_are_recorded(client):
    make_user("Ali", password=PASSWORD)
    assert client.login(email="ali@example.com", password=PASSWORD)
    client.logout()
    assert actions() == ["LOGIN", "LOGOUT"]


def test_only_an_administrator_reads_the_log(team):
    admin = make_user("Omar", is_staff=True)
    page = Browser(admin).get("/api/audit").json()
    assert page["results"][0]["action"] == "LOGIN"  # Omar's own login comes last, so it is first
    assert page["next"] is None
    assert Browser(team.sana).get("/api/audit").status_code == 403


def test_nobody_can_change_the_log(team):
    admin = Browser(make_user("Omar", is_staff=True))
    for method in ("PUT", "PATCH", "DELETE"):
        assert admin.send(method, "audit").status_code == 405


def test_the_log_has_pages(team):
    admin = Browser(make_user("Omar", is_staff=True))
    AuditEntry.objects.bulk_create(AuditEntry(action="LOGIN", summary="x") for _ in range(60))
    assert admin.get("/api/audit").json()["next"] is not None
    assert len(admin.get("/api/audit", {"page": 2}).json()["results"]) == 12
    assert admin.get("/api/audit", {"page": 3}).status_code == 404
