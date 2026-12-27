"""Handovers. These tests were written before the code."""

import threading

import pytest
from django.db import connection

from cases.models import Case
from cases.services import move_case
from custody.models import CustodyEntry, Handover
from custody.services import verify_chain
from evidence.models import Exhibit

from .conftest import Browser, make_user


def send(sender, exhibit, receiver, purpose="Make a copy"):
    data = {"receiver": str(receiver.pk), "purpose": purpose}
    return Browser(sender).send("POST", f"exhibits/{exhibit.pk}/handovers", data)


def answer(user, handover_id, action, **data):
    return Browser(user).send("POST", f"handovers/{handover_id}/{action}", data)


@pytest.fixture
def waiting(team, phone):
    """Ali has sent the phone to Bilal, who has not answered."""
    return send(team.ali, phone, team.bilal).json()["id"]


def holder_of(exhibit) -> str:
    return Exhibit.objects.get(pk=exhibit.pk).holder.name


@pytest.mark.django_db
def test_holder_changes_only_after_accept(team, phone, waiting):
    assert holder_of(phone) == "Ali"
    reply = answer(team.bilal, waiting, "accept")
    assert reply.status_code == 200
    assert holder_of(phone) == "Bilal"
    entry = CustodyEntry.objects.last()
    assert (entry.action, entry.sequence) == ("HANDOVER_ACCEPTED", reply.json()["entry"])
    assert (entry.details["from"]["name"], entry.details["to"]["name"]) == ("Ali", "Bilal")


@pytest.mark.django_db
def test_only_holder_can_send(team, phone):
    assert send(team.sana, phone, team.bilal).status_code == 403
    assert send(team.bilal, phone, team.hina).status_code == 403


@pytest.mark.django_db
def test_second_pending_handover_is_refused(team, phone, waiting):
    assert send(team.ali, phone, team.hina).status_code == 409
    assert Handover.objects.count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize("wrong", ["ali", "outsider", "disabled"])
def test_receiver_must_be_another_active_member(team, phone, wrong):
    team.disabled = team.bilal
    team.bilal.is_active = False
    team.bilal.save()
    reply = send(team.ali, phone, getattr(team, wrong))
    assert reply.status_code == 400
    assert "receiver" in reply.json()["fields"]


@pytest.mark.django_db
def test_only_receiver_can_answer(team, phone, waiting):
    for person in (team.ali, team.sana, team.hina):
        assert answer(person, waiting, "accept").status_code == 403
        assert answer(person, waiting, "reject", reason="No").status_code == 403
    assert holder_of(phone) == "Ali"


@pytest.mark.django_db
def test_reject_needs_a_reason(team, phone, waiting):
    assert answer(team.bilal, waiting, "reject", reason=" ").status_code == 400
    entries = CustodyEntry.objects.count()
    assert answer(team.bilal, waiting, "reject", reason="Seal is broken").status_code == 200
    assert holder_of(phone) == "Ali"
    assert CustodyEntry.objects.count() == entries


@pytest.mark.django_db
def test_only_sender_can_cancel(team, phone, waiting):
    assert answer(team.bilal, waiting, "cancel").status_code == 403
    assert answer(team.ali, waiting, "cancel").status_code == 200
    assert answer(team.bilal, waiting, "accept").status_code == 409
    assert holder_of(phone) == "Ali"


@pytest.mark.django_db
def test_double_click_on_accept_makes_one_entry(team, phone, waiting):
    codes = [answer(team.bilal, waiting, "accept").status_code for _ in range(2)]
    assert codes == [200, 409]
    assert CustodyEntry.objects.filter(action="HANDOVER_ACCEPTED").count() == 1


@pytest.mark.django_db(transaction=True)
def test_two_accepts_at_once_make_one_entry(team, phone, waiting):
    codes, together = [], threading.Barrier(2)

    def accept():
        try:
            browser = Browser(team.bilal)
            together.wait()
            codes.append(browser.send("POST", f"handovers/{waiting}/accept").status_code)
        finally:
            connection.close()

    threads = [threading.Thread(target=accept) for _ in range(2)]
    [thread.start() for thread in threads]
    [thread.join() for thread in threads]
    assert sorted(codes) == [200, 409]
    assert CustodyEntry.objects.filter(action="HANDOVER_ACCEPTED").count() == 1
    assert verify_chain(team.case.pk)["valid"]


@pytest.mark.django_db
def test_holder_stays_when_the_custody_entry_fails(team, phone, waiting, monkeypatch):
    def fail(**values):
        raise RuntimeError("the disk is full")

    monkeypatch.setattr("custody.handovers.append_entry", fail)
    assert answer(team.bilal, waiting, "accept").status_code == 500
    assert holder_of(phone) == "Ali"
    assert Handover.objects.get().state == Handover.State.PENDING


@pytest.mark.django_db
def test_closed_case_allows_no_handover(team, phone):
    move_case(team.case, Case.State.CLOSED)
    assert send(team.ali, phone, team.bilal).status_code == 409


@pytest.mark.django_db
def test_list_shows_only_handovers_sent_to_me(team, phone, waiting):
    assert [one["id"] for one in Browser(team.bilal).get("/api/handovers").json()] == [waiting]
    assert Browser(team.ali).get("/api/handovers").json() == []


@pytest.mark.django_db
def test_dashboard_shows_only_my_tasks(team, phone, waiting):
    [task] = Browser(team.bilal).get("/api/dashboard").json()["tasks"]
    assert (task["kind"], task["exhibit_number"]) == ("HANDOVER", "E01")
    for person in (team.ali, team.hina, make_user("Noor")):
        assert Browser(person).get("/api/dashboard").json()["tasks"] == []


def record(user, exhibit, outcome="RETURNED", note="the hostel office"):
    data = {"outcome": outcome, "note": note}
    return Browser(user).send("POST", f"exhibits/{exhibit.pk}/outcome", data)


@pytest.mark.django_db
def test_only_holder_records_outcome(team, phone):
    assert record(team.sana, phone).status_code == 403
    assert record(team.ali, phone, outcome="LOST").status_code == 400
    assert record(team.ali, phone, note="").status_code == 400
    assert record(team.ali, phone).json()["outcome"] == "RETURNED"
    assert CustodyEntry.objects.last().details["note"] == "the hostel office"


@pytest.mark.django_db
def test_outcome_cannot_change(team, phone):
    record(team.ali, phone)
    assert record(team.ali, phone, outcome="KEPT").status_code == 409
    assert send(team.ali, phone, team.bilal).status_code == 409


@pytest.mark.django_db
def test_outcome_is_refused_while_a_handover_waits(team, phone, waiting):
    assert record(team.ali, phone).status_code == 409
