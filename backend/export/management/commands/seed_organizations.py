"""Add two invented organizations with every role, so that no table of the database is empty.

The cases go through the normal services, so their custody records are real, valid chains.
"""

import hashlib
import os
import secrets
from datetime import timedelta
from importlib import import_module

from allauth.account.models import EmailAddress, EmailConfirmation
from allauth.socialaccount.models import SocialAccount, SocialApp, SocialToken
from allauth.usersessions.models import UserSession
from django.conf import settings
from django.contrib.auth.models import Group, Permission
from django.core.cache import cache
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.test.utils import override_settings
from django.utils import timezone

from accounts.models import User
from cases.models import Role
from cases.services import add_member, add_note, open_case, reopen_case
from custody.handovers import accept_handover, cancel_handover, reject_handover, send_handover
from evidence.services import add_outside_file, check_hash
from export.services import close_case
from notifications.services import mark_read
from organizations.models import OrgRole
from organizations.services import (
    accept_request,
    answer_invitation,
    create_organization,
    invite,
    refuse_request,
    request_to_join,
)
from reports.services import approve_report, return_report, save_draft, send_for_review
from reports.services import start_version
from tasks.services import create_task

from .many_cases import TEXT, make_items, make_many_cases
from .seed_demo import photo

# Owner, case manager, two investigators, two analysts, then four people who are not members:
# one asks to join, one was refused, one is invited and one declined.
ORGANIZATIONS = {
    "Invented Cyber Forensics Unit": (
        "Zara Hamid,Kamran Yousaf,Nida Aslam,Tariq Mehmood,Rabia Noor,Saad Iqbal,"
        "Imran Shah,Lubna Tahir,Waqas Anwar,Mehwish Karim"
    ),
    "Invented Campus Investigation Office": (
        "Farhan Malik,Sadia Rauf,Junaid Akram,Komal Javed,Hamza Siddiq,Iqra Saleem,"
        "Danish Butt,Areeba Khalid,Shahid Nawaz,Maryam Zafar"
    ),
}
ADMINISTRATOR = "Parveen Akhtar"


def make_account(name: str, password: str, **extra) -> User:
    first, last = name.split()
    user = User.objects.create_user(
        f"{first.lower()}@example.com", password, first_name=first, last_name=last, **extra
    )
    EmailAddress.objects.create(user=user, email=user.email, verified=True, primary=True)
    return user


def make_organization(name: str, people: list) -> dict:
    """Everyone joins the way a real person would: by asking, or by an invitation."""
    owner, manager, *workers, asking, refused, invited, declined = people
    organization = create_organization(owner, name)
    request = request_to_join(manager, organization.pk, "I manage the cases.")
    accept_request(request.pk, owner, OrgRole.MANAGER)
    for worker in workers:
        answer_invitation(invite(owner, worker.email, OrgRole.MEMBER).pk, worker, True)
    request_to_join(asking, organization.pk, "I would like to help.")
    refuse_request(request_to_join(refused, organization.pk).pk, owner)
    invite(owner, invited.email, OrgRole.MEMBER)
    answer_invitation(invite(owner, declined.email, OrgRole.MANAGER).pk, declined, False)
    return {"owner": owner, "manager": manager, "workers": workers}


def make_handover_case(team: dict) -> None:
    """An open case whose four items show every state of a handover."""
    owner, (first, _, analyst, helper) = team["owner"], team["workers"]
    case = open_case(
        owner,
        title="Phones and disks from the server room",
        authority="Request letter 7 (invented)",
        investigators=[first.pk],
        analysts=[analyst.pk],
    )
    add_member(case.pk, owner, user=helper.pk, role=Role.ANALYST)
    items = make_items(case, first, photo, 4)
    sent = [send_handover(i.pk, first, receiver=analyst.pk, purpose="Make a copy") for i in items]
    accept_handover(sent[0].pk, analyst)
    reject_handover(sent[1].pk, analyst, "The seal number does not match.")
    cancel_handover(sent[2].pk, first)
    typed = hashlib.sha256(b"invented disk image").hexdigest()
    image = add_outside_file(
        items[0], first, name="disk.E01", size=64 * 10**9, sha256=typed, tool="FTK Imager 4.7"
    )
    check_hash(image, analyst, sha256=typed, reason="Checked after the handover")
    check_hash(items[0].files.get(kind="UPLOADED"), analyst)
    add_note(case.pk, analyst, text="The copy matches the first hash.", exhibit=items[0].pk)
    create_task(
        case.pk,
        owner,
        assignee=analyst.pk,
        title="Compare file times with the timeline",
        deadline=timezone.localdate() + timedelta(days=7),
    )


def make_report_case(team: dict) -> None:
    """A case whose first report is returned. It is closed, then opened again for a third."""
    owner, (_, investigator, _, analyst) = team["owner"], team["workers"]
    case = open_case(
        owner,
        title="Copied research files",
        authority="Request letter 8 (invented)",
        investigators=[investigator.pk],
        analysts=[analyst.pk],
    )
    for comment in ("Say how the copy was made.", ""):
        report = start_version(case.pk, analyst)
        findings = [{"text": "The files were copied to a USB stick.", "exhibit_id": None}]
        save_draft(report.pk, analyst, findings=findings, **TEXT)
        send_for_review(report.pk, analyst)
        if comment:
            return_report(report.pk, owner, comment)
        else:
            approve_report(report.pk, owner)
    close_case(case.pk, owner)
    reopen_case(case.pk, owner, "A second USB stick was found.")
    start_version(case.pk, analyst)


def fill_library_tables(person: User, administrator: User) -> None:
    """Rows for tables of Django and allauth that CaseTrace itself does not read.

    Nobody can log in with them: every key is random and is thrown away here.
    """
    group = Group.objects.create(name="Demonstration")
    permission = Permission.objects.get(codename="view_case")
    group.permissions.add(permission)
    administrator.groups.add(group)
    administrator.user_permissions.add(permission)
    address = EmailAddress.objects.create(user=person, email="second.address@example.com")
    EmailConfirmation.objects.create(
        email_address=address, sent=timezone.now(), key=secrets.token_hex(32)
    )
    # The provider "demo" does not exist, so the real Google login never sees this row.
    app = SocialApp.objects.create(provider="demo", name="Invented login", client_id="demo")
    account = SocialAccount.objects.create(user=person, provider="demo", uid=secrets.token_hex(8))
    SocialToken.objects.create(app=app, account=account, token=secrets.token_hex(16))
    session = import_module(settings.SESSION_ENGINE).SessionStore()
    session["demonstration"] = True
    session.create()
    UserSession.objects.create(
        user=person, ip="192.0.2.1", user_agent="Invented browser", session_key=session.session_key
    )
    cache.set("demonstration", True, timeout=None)


class Command(BaseCommand):
    help = "Add two invented organizations with every role and about 60 cases"

    def handle(self, *args, **options):
        if not settings.DEBUG and os.environ.get("ALLOW_DEMO_DATA") != "1":
            raise CommandError("This is not a demonstration server (ALLOW_DEMO_DATA=1).")
        if User.objects.filter(email="zara@example.com").exists():
            raise CommandError("The invented organizations are already here.")
        password = secrets.token_urlsafe(12)
        # Notices are emailed when the transaction ends, so the override must be outside it.
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.dummy.EmailBackend"):
            with transaction.atomic():
                self.add_everything(password)
        self.stdout.write(f"The password of every person made now is: {password}")

    def add_everything(self, password: str) -> None:
        administrator = make_account(ADMINISTRATOR, password, is_staff=True)
        self.stdout.write(f"Site administrator: {administrator.email}")
        for number, (name, people) in enumerate(ORGANIZATIONS.items()):
            accounts = [make_account(person, password) for person in people.split(",")]
            team = make_organization(name, accounts)
            workers = team["workers"]
            cast = {
                "Sana": team["manager"],
                "you": team["owner"],
                "investigators": workers[:2],
                "analysts": workers[2:],
            }
            make_many_cases(cast, photo, seed=number)
            make_handover_case(team)
            make_report_case(team)
            mark_read(workers[0])
            self.stdout.write(f"{name}: owner {accounts[0].email}, manager {accounts[1].email},")
            self.stdout.write("  members " + ", ".join(one.email for one in workers))
        fill_library_tables(team["owner"], administrator)
