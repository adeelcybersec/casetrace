"""Opening cases, adding people, searching and reopening."""

import pytest

from cases.models import Case
from cases.services import move_case
from custody.models import CustodyEntry

from .conftest import Browser, make_user

pytestmark = pytest.mark.django_db
NEW_CASE = {"title": "Lost laptop", "authority": "Letter 7", "investigators": [], "analysts": []}


def open_new_case(user, **changes):
    return Browser(user).send("POST", "cases", NEW_CASE | changes)


def test_creator_becomes_manager():
    sana = make_user("Sana", can_create_cases=True)
    case = open_new_case(sana).json()
    assert case["my_role"] == "MANAGER"
    assert case["state"] == "DRAFT"
    row = Case.objects.get()
    assert case["number"] == f"CT-{row.created_at.year}-{row.pk:04d}"
    entry = CustodyEntry.objects.get()
    assert (entry.sequence, entry.action) == (1, "CASE_OPENED")
    assert entry.details["people"] == [{"id": str(sana.pk), "name": "Sana", "role": "MANAGER"}]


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
    answer = open_new_case(sana, investigators=[str(ali.pk)], analysts=[str(ali.pk)])
    assert answer.status_code == 400


def test_first_investigator_opens_the_case():
    sana, ali = make_user("Sana", can_create_cases=True), make_user("Ali")
    case = open_new_case(sana).json()
    address = f"cases/{case['id']}/members"
    member = {"user": str(ali.pk), "role": "INVESTIGATOR"}
    assert Browser(sana).send("POST", address, member).status_code == 201
    assert Case.objects.get().state == Case.State.OPEN
    assert Browser(sana).send("POST", address, member).status_code == 409


def test_only_manager_adds_people(team):
    member = {"user": str(team.outsider.pk), "role": "ANALYST"}
    address = f"cases/{team.case.pk}/members"
    assert Browser(team.ali).send("POST", address, member).status_code == 403
    assert Browser(team.sana).send("POST", address, member).status_code == 201


def test_list_shows_only_my_cases(team):
    assert [one["title"] for one in Browser(team.ali).get("/api/cases").json()["results"]] == [
        "Stolen phone"
    ]
    assert Browser(team.outsider).get("/api/cases").json()["results"] == []


def test_search_finds_number_and_title(team):
    browser = Browser(team.ali)
    for text, found in [("PHONE", 1), (team.case.number, 1), ("laptop", 0)]:
        assert len(browser.get("/api/cases", {"search": text}).json()["results"]) == found


def test_search_treats_sql_as_text(team):
    answer = Browser(team.outsider).get("/api/cases", {"search": "' OR 1=1 --"})
    assert answer.status_code == 200
    assert answer.json()["results"] == []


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
    member = {"user": str(team.outsider.pk), "role": "ANALYST"}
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


def test_analyst_can_add_note(team):
    address = f"cases/{team.case.pk}/notes"
    assert Browser(team.hina).send("POST", address, {"text": "Copy made"}).status_code == 201


def test_new_case_keeps_description_category_and_priority():
    sana = make_user("Sana", can_create_cases=True)
    data = {"description": "A laptop went missing.", "category": "DATA_THEFT", "priority": "HIGH"}
    case = open_new_case(sana, **data).json()
    assert {name: case[name] for name in data} == data


def test_wrong_category_or_priority_is_refused():
    sana = make_user("Sana", can_create_cases=True)
    assert open_new_case(sana, category="SPYING").status_code == 400
    assert open_new_case(sana, priority="URGENT").status_code == 400


def test_cases_can_be_filtered(team):
    sana = team.sana
    open_new_case(sana, title="Phishing mail", category="FRAUD", priority="CRITICAL")
    browser = Browser(sana)
    found = browser.get("/api/cases", {"priority": "CRITICAL"}).json()["results"]
    assert [one["title"] for one in found] == ["Phishing mail"]
    assert len(browser.get("/api/cases", {"state": "OPEN"}).json()["results"]) == 1
    assert (
        len(browser.get("/api/cases", {"category": "FRAUD", "state": "OPEN"}).json()["results"])
        == 0
    )
    assert browser.get("/api/cases", {"priority": "SOON"}).status_code == 400


def test_dashboard_counts_only_my_cases(team, phone):
    open_new_case(make_user("Noor", can_create_cases=True), title="Not mine")
    figures = Browser(team.ali).get("/api/dashboard").json()
    assert figures["case_count"] == 1
    assert figures["by_state"]["OPEN"] == 1
    assert figures["exhibit_count"] == figures["held_by_me"] == 1
    assert len(figures["months"]) == len(figures["cases_per_month"]) == 12
    assert figures["cases_per_month"][-1] == figures["exhibits_per_month"][-1] == 1
    newest_first = ["FILE_ADDED", "EXHIBIT_REGISTERED", "CASE_OPENED"]
    assert [one["action"] for one in figures["activity"]] == newest_first
