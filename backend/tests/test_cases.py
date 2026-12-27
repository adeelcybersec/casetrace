"""Opening cases, adding people, searching and reopening."""

import pytest

from cases.models import Case
from cases.services import move_case
from custody.models import CustodyEntry

from .conftest import Browser, make_user

pytestmark = pytest.mark.django_db
NEW_CASE = {"title": "Lost laptop", "authority": "Letter 7", "investigators": [], "reviewers": []}


def open_new_case(user, **changes):
    return Browser(user).send("POST", "cases", NEW_CASE | changes)


def test_creator_becomes_lead():
    sana = make_user("Sana", can_create_cases=True)
    case = open_new_case(sana).json()
    assert case["my_role"] == "LEAD"
    assert case["state"] == "DRAFT"
    row = Case.objects.get()
    assert case["number"] == f"CT-{row.created_at.year}-{row.pk:04d}"
    entry = CustodyEntry.objects.get()
    assert (entry.sequence, entry.action) == (1, "CASE_OPENED")
    assert entry.details["people"] == [{"id": str(sana.pk), "name": "Sana", "role": "LEAD"}]


def test_user_without_permission_cannot_open_case():
    assert open_new_case(make_user("Ali")).status_code == 403
    assert not Case.objects.exists()


@pytest.mark.parametrize("title", ["", "   ", None, 5 * ["x"], "x" * 201])
def test_wrong_title_is_refused(title):
    answer = open_new_case(make_user("Sana", can_create_cases=True), title=title)
    assert answer.status_code == 400
    assert "title" in answer.json()["fields"]


def test_one_person_cannot_have_two_roles():
    sana, ali = make_user("Sana", can_create_cases=True), make_user("Ali")
    answer = open_new_case(sana, investigators=[str(ali.pk)], reviewers=[str(ali.pk)])
    assert answer.status_code == 400


def test_first_investigator_opens_the_case():
    sana, ali = make_user("Sana", can_create_cases=True), make_user("Ali")
    case = open_new_case(sana).json()
    address = f"cases/{case['id']}/members"
    member = {"user": str(ali.pk), "role": "INVESTIGATOR"}
    assert Browser(sana).send("POST", address, member).status_code == 201
    assert Case.objects.get().state == Case.State.OPEN
    assert Browser(sana).send("POST", address, member).status_code == 409


def test_only_lead_adds_people(team):
    member = {"user": str(team.outsider.pk), "role": "REVIEWER"}
    address = f"cases/{team.case.pk}/members"
    assert Browser(team.ali).send("POST", address, member).status_code == 403
    assert Browser(team.sana).send("POST", address, member).status_code == 201


def test_list_shows_only_my_cases(team):
    assert [one["title"] for one in Browser(team.ali).get("/api/cases").json()] == ["Stolen phone"]
    assert Browser(team.outsider).get("/api/cases").json() == []


def test_search_finds_number_and_title(team):
    browser = Browser(team.ali)
    for text, found in [("PHONE", 1), (team.case.number, 1), ("laptop", 0)]:
        assert len(browser.get("/api/cases", {"search": text}).json()) == found


def test_search_treats_sql_as_text(team):
    answer = Browser(team.outsider).get("/api/cases", {"search": "' OR 1=1 --"})
    assert answer.status_code == 200
    assert answer.json() == []


def test_reopen_needs_a_reason(team):
    move_case(team.case, Case.State.CLOSED)
    browser, address = Browser(team.sana), f"cases/{team.case.pk}/reopen"
    assert browser.send("POST", address, {"reason": " "}).status_code == 400
    answer = browser.send("POST", address, {"reason": "New evidence"})
    assert answer.json()["state"] == "OPEN"
    assert CustodyEntry.objects.last().details == {"reason": "New evidence"}
    assert browser.send("POST", address, {"reason": "Again"}).status_code == 409


def test_closed_case_accepts_no_more_people(team):
    move_case(team.case, Case.State.CLOSED)
    member = {"user": str(team.outsider.pk), "role": "REVIEWER"}
    answer = Browser(team.sana).send("POST", f"cases/{team.case.pk}/members", member)
    assert answer.status_code == 409


def test_note_shows_writer_and_cannot_be_edited(team, phone):
    address = f"cases/{team.case.pk}/notes"
    data = {"text": "The SIM card is missing.", "exhibit": str(phone.pk)}
    assert Browser(team.ali).send("POST", address, data).status_code == 201
    [note] = Browser(team.hina).get(f"/api/{address}").json()
    assert (note["author"], note["exhibit_number"]) == ("Ali", "E01")
    for method in ("PUT", "PATCH", "DELETE"):
        assert Browser(team.ali).send(method, address, data).status_code == 405


def test_reviewer_cannot_add_note(team):
    address = f"cases/{team.case.pk}/notes"
    assert Browser(team.hina).send("POST", address, {"text": "Hello"}).status_code == 403
