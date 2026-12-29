"""Investigation tasks: who may plan them, who may move them, and when."""

import pytest

from cases.models import Case
from cases.services import move_case
from tasks.models import Task

from .conftest import Browser

pytestmark = pytest.mark.django_db


def new_task(user, case, **changes):
    data = {"title": "Copy the phone", "assignee": "", "deadline": "2027-01-15"} | changes
    return Browser(user).send("POST", f"cases/{case.pk}/tasks", data)


def test_manager_gives_a_task_to_the_analyst(team):
    answer = new_task(team.sana, team.case, assignee=str(team.hina.pk), priority="HIGH")
    assert answer.status_code == 201
    task = answer.json()
    assert (task["assignee"]["name"], task["status"], task["priority"]) == ("Hina", "TO_DO", "HIGH")
    [listed] = Browser(team.ali).get(f"/api/cases/{team.case.pk}/tasks").json()
    assert listed["id"] == task["id"]


def test_analyst_cannot_plan_tasks(team):
    assert new_task(team.hina, team.case, assignee=str(team.ali.pk)).status_code == 403


@pytest.mark.parametrize("who", ["sana", "outsider"])
def test_task_goes_only_to_a_worker_of_the_case(team, who):
    answer = new_task(team.ali, team.case, assignee=str(getattr(team, who).pk))
    assert answer.status_code == 400
    assert "assignee" in answer.json()["fields"]


@pytest.mark.parametrize("deadline", ["", "tomorrow", "2027-13-01"])
def test_wrong_deadline_is_refused(team, deadline):
    answer = new_task(team.ali, team.case, assignee=str(team.hina.pk), deadline=deadline)
    assert answer.status_code == 400


def test_assignee_records_method_and_tool_and_finishes(team):
    task = new_task(team.sana, team.case, assignee=str(team.hina.pk)).json()
    change = {"status": "DONE", "method": "Logical copy", "tool": "FTK Imager 4.7"}
    answer = Browser(team.hina).send("POST", f"tasks/{task['id']}", change)
    assert answer.status_code == 200
    saved = Task.objects.get()
    assert (saved.status, saved.tool) == ("DONE", "FTK Imager 4.7")
    assert saved.done_at is not None


def test_only_assignee_or_manager_moves_a_task(team):
    task = new_task(team.sana, team.case, assignee=str(team.hina.pk)).json()
    address = f"tasks/{task['id']}"
    assert Browser(team.ali).send("POST", address, {"status": "DONE"}).status_code == 403
    assert Browser(team.sana).send("POST", address, {"status": "IN_PROGRESS"}).status_code == 200
    assert Browser(team.outsider).send("POST", address, {"status": "DONE"}).status_code == 404


def test_tasks_of_a_closed_case_do_not_change(team):
    task = new_task(team.sana, team.case, assignee=str(team.hina.pk)).json()
    move_case(team.case, Case.State.CLOSED)
    answer = Browser(team.hina).send("POST", f"tasks/{task['id']}", {"status": "DONE"})
    assert answer.status_code == 409
    assert new_task(team.sana, team.case, assignee=str(team.hina.pk)).status_code == 409
