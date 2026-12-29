"""Many invented cases over the last year, so that the dashboard charts have something to show.

Every case goes through the normal services, so its custody record is a real, valid chain.
Only the clock is moved back: timezone.now gives the invented time while a case is made.
All names, serial numbers and places are invented. The random generator has a fixed seed,
so the same data comes out every time. It is not used for anything secret.
"""

import random
from contextlib import contextmanager
from datetime import timedelta
from unittest import mock

from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from cases.models import Case
from cases.services import add_note, open_case
from custody.handovers import accept_handover, send_handover
from evidence.serializers import KINDS
from evidence.services import add_file, record_outcome, register_exhibit
from export.services import close_case
from reports.services import approve_report, save_draft, send_for_review, start_version
from tasks.models import Task
from tasks.services import create_task, update_task

TITLES = {
    "FRAUD": ["Invoice fraud at a supplier", "Fake refund claims", "Changed bank details email"],
    "INTRUSION": ["Login from an unknown country", "Web server break-in", "Stolen VPN account"],
    "DATA_THEFT": [
        "Customer list copied to USB",
        "Lost laptop with exam papers",
        "Leaked salary file",
    ],
    "HARASSMENT": ["Threatening messages to a student", "Fake social media profile"],
    "MALWARE": ["Ransomware on the finance PC", "Infected document from email"],
    "INTERNAL": ["Changed marks file", "Deleted project files", "Misuse of a shared account"],
    "OTHER": ["Phone found in the library", "Damaged CCTV recorder"],
}
MODELS = {
    "Computer": "HP EliteDesk 800",
    "Laptop": "Dell Latitude 5420",
    "Mobile device": "Samsung Galaxy A54",
    "Hard drive": "Seagate Barracuda 2 TB",
    "USB storage": "SanDisk Ultra 64 GB",
    "Memory card": "Kingston microSD 32 GB",
    "Network data": "Firewall log export",
    "Digital document": "Scanned invoice set",
    "Image": "CCTV still images",
    "Other": "Smart watch",
}
TASKS = [
    "Make a forensic copy",
    "Check the hash of the copy",
    "Read the browser history",
    "List the USB devices that were used",
    "Interview the system administrator",
    "Collect the firewall logs",
    "Compare file times with the timeline",
    "Write the summary of findings",
]
TOOLS = ["FTK Imager 4.7", "Autopsy 4.21", "Magnet AXIOM 7.10", "Wireshark 4.2", "X-Ways 21.1"]
# How many cases end in each state: most are open or closed, a few wait in review.
STATES = ["OPEN"] * 10 + ["IN_REVIEW"] * 5 + ["APPROVED"] * 3 + ["CLOSED"] * 9 + ["DRAFT"] * 2
TEXT = {
    "summary": "The items were received sealed. A forensic copy of each was made and checked.",
    "method": "Copies were made with a write blocker. Each copy's hash matched the first hash.",
    "limits": "Encrypted parts of the disk were not examined.",
}


@contextmanager
def clock(start):
    """Move timezone.now back to start. Each call adds a few minutes, but never passes today."""
    real_now = timezone.now()
    invented = {"time": start}

    def tick():
        invented["time"] += timedelta(minutes=random.randint(5, 90))
        return min(invented["time"], real_now)

    with mock.patch("django.utils.timezone.now", side_effect=tick):
        yield


def make_items(case, investigator, picture, number: int) -> list:
    items = []
    for index in range(number):
        kind = random.choice(KINDS)
        serial = f"SN{random.randint(100000, 999999)}"
        items.append(
            register_exhibit(
                case.pk,
                investigator,
                photo=picture(),
                kind=kind,
                make_model=MODELS[kind],
                serial_number=serial,
                received_from=random.choice(["IT office", "Hostel office", "Finance office"]),
                condition="Sealed, no damage",
                seal_number=f"S-{case.pk:03d}{index + 1}",
                storage_place=f"Locker {random.randint(1, 12)}",
            )
        )
    add_file(items[0], investigator, SimpleUploadedFile("notes.txt", b"Invented notes.\n"))
    return items


def make_tasks(case, manager, workers, finished: bool) -> None:
    for title in random.sample(TASKS, random.randint(2, 4)):
        person = random.choice(workers)
        deadline = (timezone.now() + timedelta(days=random.randint(3, 40))).date()
        priority = random.choice(Case.Priority.values)
        task = create_task(
            case.pk, manager, assignee=person.pk, title=title, priority=priority, deadline=deadline
        )
        status = Task.Status.DONE if finished else random.choice(Task.Status.values)
        if status != Task.Status.TO_DO:
            tool = random.choice(TOOLS)
            update_task(task.pk, person, status=status, method="", tool=tool, my_role="")


def finish_case(case, state, manager, investigator, analyst, items) -> None:
    """Take an open case on to its last state, the way a real team would."""
    for item in items:
        handover = send_handover(item.pk, investigator, receiver=analyst.pk, purpose="Examine")
        accept_handover(handover.pk, analyst)
    add_note(case.pk, analyst, text="The copy matches the first hash.", exhibit=items[0].pk)
    report = start_version(case.pk, analyst)
    finding = {"text": "The files were changed after the reported time.", "exhibit_id": items[0].pk}
    save_draft(report.pk, analyst, findings=[finding], **TEXT)
    send_for_review(report.pk, analyst)
    if state == "IN_REVIEW":
        return
    approve_report(report.pk, manager)
    if state == "APPROVED":
        return
    for item in items:
        record_outcome(item.pk, analyst, outcome="RETURNED", note="the owner")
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


def make_case(people: tuple, state: str, start, picture) -> None:
    manager, investigator, analyst = people
    category = random.choice(list(TITLES))
    with clock(start):
        case = open_case(
            manager,
            title=random.choice(TITLES[category]),
            authority=f"Request letter {random.randint(10, 99)} (invented)",
            description="An invented case for the demonstration.",
            category=category,
            priority=random.choice(Case.Priority.values),
            investigators=[] if state == "DRAFT" else [investigator.pk],
            analysts=[analyst.pk],
        )
        if state == "DRAFT":
            return
        items = make_items(case, investigator, picture, random.randint(1, 3))
        make_tasks(case, manager, [investigator, analyst], finished=state != "OPEN")
        if state != "OPEN":
            finish_case(case, state, manager, investigator, analyst, items)


def make_many_cases(team: dict, picture, seed=7) -> int:
    random.seed(seed)
    states = random.sample(STATES, len(STATES))
    now = timezone.now()
    starts = sorted(now - timedelta(days=random.randint(2, 360)) for _ in states)
    for index, (state, start) in enumerate(zip(states, starts)):
        make_case(pick_people(team, index), state, start, picture)
    return len(states)
