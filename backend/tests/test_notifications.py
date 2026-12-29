"""Notices: who gets one, that nobody reads another's, and the email switch."""

from datetime import date

import pytest

from custody.handovers import send_handover
from notifications.models import Notification
from notifications.services import notify
from tasks.services import create_task

from .conftest import Browser, make_user

pytestmark = pytest.mark.django_db


def texts(user) -> list[str]:
    return [one["text"] for one in Browser(user).get("/api/notifications").json()["results"]]


def test_people_added_to_a_case_are_told_but_not_the_manager(team):
    assert any(team.case.number in text for text in texts(team.ali))
    assert any(team.case.number in text for text in texts(team.hina))
    assert texts(team.sana) == []


def test_a_task_and_a_handover_tell_the_person(team, phone):
    create_task(
        team.case.pk, team.sana, assignee=team.hina.pk, title="Copy", deadline=date(2027, 1, 1)
    )
    send_handover(phone.pk, team.ali, receiver=team.hina.pk, purpose="Examine")
    found = texts(team.hina)
    assert any("gave you a task" in text for text in found)
    assert any("is handing you item" in text for text in found)


def test_reading_marks_only_my_own_notices(team):
    answer = Browser(team.ali).get("/api/notifications").json()
    assert answer["unread"] >= 1
    notice_id = answer["results"][0]["id"]
    # Hina cannot mark Ali's notice: it stays unread.
    assert Browser(team.hina).send("POST", f"notifications/{notice_id}/read").status_code == 204
    assert Notification.objects.get(pk=notice_id).read_at is None
    Browser(team.ali).send("POST", f"notifications/{notice_id}/read")
    assert Notification.objects.get(pk=notice_id).read_at is not None
    Browser(team.hina).send("POST", "notifications/read")
    assert Browser(team.hina).get("/api/notifications").json()["unread"] == 0


def test_email_follows_the_profile_switch(team, mailoutbox, django_capture_on_commit_callbacks):
    Browser(team.hina).send("PATCH", "me/settings", {"email_notifications": False})
    team.hina.refresh_from_db()
    with django_capture_on_commit_callbacks(execute=True):
        create_task(
            team.case.pk, team.sana, assignee=team.hina.pk, title="A", deadline=date(2027, 1, 1)
        )
        create_task(
            team.case.pk, team.sana, assignee=team.ali.pk, title="B", deadline=date(2027, 1, 1)
        )
    assert [mail.to for mail in mailoutbox] == [[team.ali.email]]
    assert any("gave you a task" in text for text in texts(team.hina))


def test_an_outsider_gets_no_notices():
    answer = Browser(make_user("Zara")).get("/api/notifications").json()
    assert (answer["unread"], answer["results"], answer["count"]) == (0, [], 0)


def test_pages_and_marking_chosen_notices(team):
    for number in range(7):
        notify(team.ali, "TEST", f"Notice {number}")
    browser = Browser(team.ali)
    first = browser.get("/api/notifications", {"size": 5}).json()
    assert (len(first["results"]), first["pages"]) == (5, 2)
    assert first["results"][0]["text"] == "Notice 6"
    chosen = [one["id"] for one in first["results"][:2]]
    assert browser.send("POST", "notifications/read", {"ids": chosen}).status_code == 204
    assert browser.get("/api/notifications").json()["unread"] == first["unread"] - 2
    # A page is never longer than 50, whatever is asked.
    assert len(browser.get("/api/notifications", {"size": 999}).json()["results"]) <= 50
    unread = browser.get("/api/notifications", {"unread": "true"}).json()["results"]
    assert not set(chosen) & {one["id"] for one in unread}


def test_the_case_list_has_pages(team):
    page = Browser(team.ali).get("/api/cases", {"page": 1}).json()
    assert (page["page"], page["pages"], page["count"]) == (1, 1, 1)
    # A page that does not exist is 404, as DRF answers it.
    assert Browser(team.ali).get("/api/cases", {"page": 2}).status_code == 404
    assert Browser(team.ali).get("/api/cases", {"page": 0}).status_code == 404
