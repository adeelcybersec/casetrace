"""Many invented cases over the last year, so that the dashboard charts have something to show.

Every case goes through the normal services, so its custody record is a real, valid chain.
Only the clock is moved back: timezone.now gives the invented time while a case is made.
All names, serial numbers and places are invented. The random generator has a fixed seed,
so the same data comes out every time. It is not used for anything secret.
"""

import random
from contextlib import contextmanager
from datetime import UTC, date, timedelta
from unittest import mock
from zoneinfo import ZoneInfo

from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from cases.models import Case
from cases.services import add_note, open_case
from custody.handovers import accept_handover, send_handover
from evidence.services import add_file, check_hash, record_outcome, register_exhibit
from export.services import close_case
from reports.services import approve_report, save_draft, send_for_review, start_version
from tasks.models import Task
from tasks.services import create_task, update_task

from .demo_pictures import item_photo
from .demo_stories import (
    AUTHORITIES,
    CONDITIONS,
    DEFAULT_FILE,
    FILES,
    LIMITS,
    METHODS,
    NOTES,
    OWNERS,
    PURPOSES,
    SOURCES,
    STORIES,
    TASKS,
)

# How many cases end in each state: most are open or closed, a few wait in review.
STATES = ["OPEN"] * 10 + ["IN_REVIEW"] * 5 + ["APPROVED"] * 3 + ["CLOSED"] * 9 + ["DRAFT"] * 2
# Old cases are mostly finished, and new ones mostly open.
AGE = {"CLOSED": 0, "APPROVED": 1.5, "OPEN": 1.5, "IN_REVIEW": 3, "DRAFT": 3}
# The invented people work in Pakistan. The server itself uses UTC.
OFFICE = ZoneInfo("Asia/Karachi")


def in_working_hours(time):
    """The same time, or nine o'clock the next morning when the office is closed."""
    local = timezone.localtime(time, OFFICE)
    if 9 <= local.hour < 18:
        return time
    morning = local.replace(hour=9, minute=random.randint(0, 40))
    morning += timedelta(days=1 if local.hour >= 18 else 0)
    # The custody hash covers the written time, and the database gives it back in UTC.
    return morning.astimezone(UTC)


@contextmanager
def clock(start):
    """Move timezone.now back to start. Each call adds a few minutes, but never passes today."""
    real_now = timezone.now()
    invented = {"time": start}

    def tick():
        later = invented["time"] + timedelta(minutes=random.randint(4, 50))
        invented["time"] = in_working_hours(later)
        return min(invented["time"], real_now)

    with mock.patch("django.utils.timezone.now", side_effect=tick):
        yield


def make_items(case, investigator, models) -> list:
    """Register each (kind, make and model) with its photo and one file."""
    items = []
    for number, (kind, model) in enumerate(models, start=1):
        seal = f"SL-{case.pk:03d}{number}"
        item = register_exhibit(
            case.pk,
            investigator,
            photo=item_photo(kind, seal),
            kind=kind,
            make_model=model,
            serial_number="".join(random.choices("ABCDEFGHJKLMNPRSTVWXYZ23456789", k=10)),
            received_from=random.choice(SOURCES),
            condition=random.choice(CONDITIONS),
            seal_number=seal,
            storage_place=f"Evidence room {random.choice('AB')}, locker {random.randint(1, 24)}",
        )
        name, text = FILES.get(kind, DEFAULT_FILE)
        add_file(item, investigator, SimpleUploadedFile(name, f"{model}\n{text}".encode()))
        items.append(item)
    return items


def make_tasks(case, manager, workers, finished: bool) -> None:
    for title in random.sample(list(TASKS), random.randint(2, 4)):
        person = random.choice(workers)
        done = finished or random.random() < 0.6
        # Work that is not finished is due around today. date.today() is the real day.
        deadline = date.today() + timedelta(days=random.randint(-4, 30))
        if done:
            deadline = (timezone.now() + timedelta(days=random.randint(5, 40))).date()
        priority = random.choice(Case.Priority.values)
        task = create_task(
            case.pk, manager, assignee=person.pk, title=title, priority=priority, deadline=deadline
        )
        status = random.choice([Task.Status.TO_DO, Task.Status.IN_PROGRESS])
        if done:
            status = Task.Status.DONE
        if status != Task.Status.TO_DO:
            tool, method = TASKS[title]
            method = method if status == Task.Status.DONE else ""
            update_task(task.pk, person, status=status, method=method, tool=tool, my_role="")


def hand_to_analyst(items, investigator, analyst) -> None:
    for item in items:
        purpose = random.choice(PURPOSES)
        handover = send_handover(item.pk, investigator, receiver=analyst.pk, purpose=purpose)
        accept_handover(handover.pk, analyst)
        check_hash(item.files.get(kind="UPLOADED"), analyst)


def write_report(case, analyst, found: str, items):
    """Send a report with two findings for review."""
    report = start_version(case.pk, analyst)
    names = ", ".join(item.make_model for item in items) or "no items"
    findings = [{"text": found, "exhibit_id": items[0].pk if items else None}]
    if items:
        same = "Every file has the same hash now as on the day it was added."
        findings.append({"text": same, "exhibit_id": items[-1].pk})
    save_draft(
        report.pk,
        analyst,
        summary=f"{case.description} The laboratory examined: {names}. {found}",
        method=random.choice(METHODS),
        limits=random.choice(LIMITS),
        findings=findings,
    )
    send_for_review(report.pk, analyst)
    return report


def finish_case(case, state, people: tuple, items, found: str) -> None:
    """Take an open case on to its last state, the way a real team would."""
    manager, _, analyst = people
    report = write_report(case, analyst, found, items)
    if state == "IN_REVIEW":
        return
    approve_report(report.pk, manager)
    if state == "APPROVED":
        return
    for item in items:
        record_outcome(item.pk, analyst, outcome="RETURNED", note=random.choice(OWNERS))
    close_case(case.pk, manager)


def pick_people(team: dict, index: int) -> tuple:
    """The manager, investigator and analyst of one case. A named person takes turns in the roles.

    Only a person allowed to open cases can be a manager, so others are investigator or analyst.
    """
    people = [team["Sana"], random.choice(team["investigators"]), random.choice(team["analysts"])]
    you = team.get("you")
    if you:
        turns = 3 if you.can_create_cases else 2
        people[index % turns + (0 if you.can_create_cases else 1)] = you
    return tuple(people)


def make_authority(start) -> str:
    return random.choice(AUTHORITIES).format(number=random.randint(11, 480), year=start.year)


def make_case(people: tuple, state: str, start, story: tuple) -> None:
    manager, investigator, analyst = people
    category, title, description, models, found = story
    with clock(start):
        case = open_case(
            manager,
            title=title,
            authority=make_authority(start),
            description=description,
            category=category,
            priority=random.choice(Case.Priority.values),
            investigators=[] if state == "DRAFT" else [investigator.pk],
            analysts=[analyst.pk],
        )
        if state == "DRAFT":
            return
        items = make_items(case, investigator, models)
        make_tasks(case, manager, [investigator, analyst], finished=state != "OPEN")
        add_note(case.pk, investigator, text=random.choice(NOTES), exhibit=items[0].pk)
        # In about half of the open cases the investigator still holds the items.
        if state == "OPEN" and random.random() < 0.5:
            return
        hand_to_analyst(items, investigator, analyst)
        add_note(case.pk, analyst, text=found, exhibit=items[0].pk)
        if state != "OPEN":
            finish_case(case, state, people, items, found)


def make_many_cases(team: dict, seed=7) -> int:
    random.seed(seed)
    states = sorted(STATES, key=lambda state: AGE[state] + random.random() * 2.5)
    stories = random.sample(STORIES, len(STATES))
    now = timezone.now()
    starts = sorted(now - timedelta(days=random.randint(6, 360)) for _ in states)
    for index, (state, start, story) in enumerate(zip(states, starts, stories)):
        make_case(pick_people(team, index), state, start, story)
    return len(states)
