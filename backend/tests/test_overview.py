"""CR-06: the page "Examine" and the demo cases."""

import pytest

from custody.models import CustodyEntry
from evidence.services import add_file
from export.checkpoints import check_record

from .conftest import Browser, upload

pytestmark = pytest.mark.django_db


def overview(user) -> dict:
    return Browser(user).get("/api/examinations").json()


def test_new_file_is_listed_without_a_result(team, phone):
    file = add_file(phone, team.ali, upload(b"hello", "note.txt"))
    [line] = overview(team.hina)["files"]
    assert (line["id"], line["examined"]) == (str(file.pk), False)
    assert line["case_number"] == team.case.number


def test_result_is_listed(team, phone):
    file = add_file(phone, team.ali, upload(b"MZ program", "photo.jpg"))
    Browser(team.ali).send("POST", f"files/{file.pk}/examination")
    [line] = overview(team.ali)["files"]
    assert (line["examined"], line["alert_count"]) == (True, 1)


def test_only_own_cases_and_only_items_where_work_is_allowed(team, phone):
    add_file(phone, team.ali, upload(b"hello", "note.txt"))
    assert [one["id"] for one in overview(team.ali)["items"]] == [str(phone.pk)]
    assert overview(team.hina)["items"] == []  # a reviewer adds nothing
    other = overview(team.outsider)
    assert (other["items"], other["files"]) == ([], [])


def test_demo_shows_findings_and_a_link_between_two_cases(team):
    browser = Browser(team.sana)
    answer = browser.send("POST", "demo", {"investigator": str(team.bilal.pk)})
    assert answer.status_code == 201
    case_id = answer.json()["case_id"]
    assert all(line["examined"] for line in overview(team.sana)["files"])
    found = browser.get(f"/api/cases/{case_id}/indicators").json()
    assert any(one["cases"] for one in found)
    assert CustodyEntry.objects.filter(case_id=case_id, action="FILE_EXAMINED").count() == 2
    assert check_record(case_id)["valid"]


def test_demo_needs_the_right_to_open_cases_and_a_person(team):
    other = {"investigator": str(team.bilal.pk)}
    assert Browser(team.ali).send("POST", "demo", other).status_code == 403
    assert Browser(team.sana).send("POST", "demo").status_code == 400
