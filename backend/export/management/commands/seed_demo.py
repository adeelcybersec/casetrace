"""Add an invented team and three invented cases, for a demonstration on your own computer."""

import io
import secrets

from allauth.account.models import EmailAddress
from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test.utils import override_settings
from PIL import Image

from accounts.models import User
from cases.services import add_note, open_case
from custody.handovers import accept_handover, send_handover
from evidence.services import add_file, record_outcome, register_exhibit
from export.services import close_case
from organizations.models import Membership, Organization, OrgRole

from .many_cases import make_many_cases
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


LAB = "Invented Forensics Lab"


def make_person(name: str, password: str, role=OrgRole.MEMBER, **extra) -> User:
    """A person in the demo organization. A site administrator (is_staff) stays outside it."""
    user = User.objects.create_user(
        f"{name.lower()}@example.com", password, first_name=name, **extra
    )
    EmailAddress.objects.create(user=user, email=user.email, verified=True, primary=True)
    if not user.is_staff:
        lab = Organization.objects.filter(name=LAB).first()
        lab = lab or Organization.objects.create(name=LAB, created_by=user)
        Membership.objects.create(user=user, organization=lab, role=role)
    return user


def put_in_lab_of(sana: User, person: User) -> None:
    """The named person must work in Sana's organization, because cases stay inside one."""
    lab = sana.membership.organization
    found = Membership.objects.filter(user=person).first()
    if found and found.organization != lab:
        raise CommandError("That person is in another organization, so they cannot join these.")
    if not found:
        Membership.objects.create(user=person, organization=lab, role=OrgRole.MEMBER)


def make_case(team: dict, title: str, item: str, seal: str):
    case = open_case(
        team["Sana"],
        title=title,
        authority="Request letter 12 (invented)",
        investigators=[team["Ali"].pk, team["Bilal"].pk],
        analysts=[team["Hina"].pk],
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


def more_people(password: str) -> dict:
    """Two more investigators and one more analyst for the many cases. Reused if they exist."""
    team = {}
    for name in ("Usman", "Ayesha", "Fatima"):
        found = User.objects.filter(email=f"{name.lower()}@example.com").first()
        team[name] = found or make_person(name, password)
    return team


class Command(BaseCommand):
    help = "Add invented people and cases"

    def add_arguments(self, parser):
        parser.add_argument("--many", action="store_true", help="Also add 29 cases over a year")
        parser.add_argument("--for", dest="person", help="Email of a person to put in those cases")

    # Outside the transaction, because notices are emailed when it commits. Invented people
    # must never be written to.
    @override_settings(EMAIL_BACKEND="django.core.mail.backends.dummy.EmailBackend")
    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("This works only while developing (DJANGO_DEBUG=1).")
        password = secrets.token_urlsafe(12)
        exists = User.objects.filter(email="sana@example.com").exists()
        if exists and not options["many"]:
            raise CommandError("The sample data is already here. Add --many for more cases.")
        if not exists:
            self.first_cases(password)
        if options["many"]:
            self.many_cases(password, options["person"])
        self.stdout.write(f"The password of every person made now is: {password}")

    def many_cases(self, password, person=None):
        team = {
            user.first_name: user for user in User.objects.filter(email__endswith="@example.com")
        }
        team |= more_people(password)
        team["investigators"] = [team["Ali"], team["Bilal"], team["Usman"], team["Ayesha"]]
        team["analysts"] = [team["Hina"], team["Fatima"]]
        if person:
            team["you"] = User.objects.filter(email=person, is_active=True).first()
            if not team["you"]:
                raise CommandError("Nobody with that email can log in. Sign up first.")
            put_in_lab_of(team["Sana"], team["you"])
        made = make_many_cases(team, photo)
        self.stdout.write(f"Added {made} cases. Usman, Ayesha and Fatima can log in too.")

    def first_cases(self, password):
        team = {"Sana": make_person("Sana", password, OrgRole.OWNER)}
        team |= {name: make_person(name, password) for name in ("Ali", "Bilal", "Hina")}
        make_person("Omar", password, is_staff=True)
        self.waiting_handover(team)
        self.waiting_review(team)
        self.closed_case(team)
        self.stdout.write("Log in as sana, ali, bilal, hina or omar, followed by @example.com.")

    def waiting_handover(self, team):
        case, phone = make_case(team, "Stolen phone", "Samsung Galaxy A14", "S-1042")
        send_handover(
            phone.pk, team["Ali"], receiver=team["Hina"].pk, purpose="Make a copy of the phone"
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
        return_report(first.pk, team["Sana"], "Say how the copy was made.")
        second = write_report(team, case, laptop)
        approve_report(second.pk, team["Sana"])
        record_outcome(laptop.pk, team["Bilal"], outcome="RETURNED", note="the library")
        close_case(case.pk, team["Sana"])
