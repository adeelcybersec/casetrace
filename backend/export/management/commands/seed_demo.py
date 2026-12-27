"""Add an invented team and three invented cases, for a demonstration on your own computer."""

import io
import secrets

from allauth.account.models import EmailAddress
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from PIL import Image

from accounts.models import User
from cases.services import add_note, open_case
from custody.handovers import accept_handover, send_handover
from evidence.services import add_file, record_outcome, register_exhibit
from export.services import close_case
from reports.services import (
    approve_report,
    return_report,
    save_draft,
    send_for_review,
    start_version,
)

TEXT = {
    "summary": "The item was received sealed, and a copy was made for examination.",
    "method": "The copy was made with FTK Imager. Its hash was recorded twice, and both match.",
    "limits": "Deleted files were not examined.",
}


def photo() -> SimpleUploadedFile:
    picture = io.BytesIO()
    Image.new("RGB", (640, 480), "#5B7C85").save(picture, "PNG")
    return SimpleUploadedFile("item.png", picture.getvalue())


def make_person(name: str, password: str, **extra) -> User:
    user = User.objects.create_user(
        f"{name.lower()}@example.com", password, first_name=name, **extra
    )
    EmailAddress.objects.create(user=user, email=user.email, verified=True, primary=True)
    return user


def make_case(team: dict, title: str, item: str, seal: str):
    case = open_case(
        team["Sana"],
        title=title,
        authority="Request letter 12 (invented)",
        investigators=[team["Ali"].pk, team["Bilal"].pk],
        reviewers=[team["Hina"].pk],
    )
    exhibit = register_exhibit(
        case.pk,
        team["Ali"],
        photo=photo(),
        kind="Other",
        make_model=item,
        serial_number=f"SAMPLE-{seal}",
        received_from="Hostel office",
        condition="Good, powered off",
        seal_number=seal,
        storage_place="Locker 3",
    )
    return case, exhibit


def write_report(team: dict, case, exhibit):
    report = start_version(case.pk, team["Bilal"])
    finding = {"text": "One photo was taken after the reported time.", "exhibit_id": exhibit.pk}
    save_draft(report.pk, team["Bilal"], findings=[finding], **TEXT)
    send_for_review(report.pk, team["Bilal"])
    return report


class Command(BaseCommand):
    help = "Add invented people and cases"

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("This works only while developing (DJANGO_DEBUG=1).")
        if User.objects.filter(email="sana@example.com").exists():
            raise CommandError("The sample data is already here.")
        password = secrets.token_urlsafe(12)
        team = {name: make_person(name, password) for name in ("Ali", "Bilal", "Hina")}
        team["Sana"] = make_person("Sana", password, can_create_cases=True)
        make_person("Omar", password, is_staff=True)
        self.waiting_handover(team)
        self.waiting_review(team)
        self.closed_case(team)
        self.stdout.write("Log in as sana, ali, bilal, hina or omar, followed by @example.com.")
        self.stdout.write(f"The password of all five is: {password}")

    def waiting_handover(self, team):
        case, phone = make_case(team, "Stolen phone", "Samsung Galaxy A14", "S-1042")
        send_handover(
            phone.pk, team["Ali"], receiver=team["Bilal"].pk, purpose="Make a copy of the phone"
        )

    def waiting_review(self, team):
        case, disk = make_case(team, "Changed marks file", "Seagate external disk", "S-1043")
        add_file(disk, team["Ali"], SimpleUploadedFile("marks.csv", b"roll,marks\n1,71\n"))
        add_note(case.pk, team["Bilal"], text="The marks file is newer.", exhibit=disk.pk)
        write_report(team, case, disk)

    def closed_case(self, team):
        case, laptop = make_case(team, "Lost laptop", "Dell Latitude 5400", "S-1044")
        handover = send_handover(
            laptop.pk, team["Ali"], receiver=team["Bilal"].pk, purpose="Examination"
        )
        accept_handover(handover.pk, team["Bilal"])
        first = write_report(team, case, laptop)
        return_report(first.pk, team["Hina"], "Say how the copy was made.")
        second = write_report(team, case, laptop)
        approve_report(second.pk, team["Hina"])
        record_outcome(laptop.pk, team["Bilal"], outcome="RETURNED", note="the library")
        close_case(case.pk, team["Sana"])
