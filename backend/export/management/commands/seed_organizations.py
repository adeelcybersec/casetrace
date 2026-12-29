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
from evidence.services import add_outside_file, check_hash, record_outcome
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
from reports.services import approve_report, return_report, start_version

from .demo_stories import RETURNED
from .many_cases import (
    clock,
    hand_to_analyst,
    make_authority,
    make_items,
    make_many_cases,
    make_tasks,
    write_report,
)

# Owner, case manager, two investigators, two analysts, then four people who are not members:
# one asks to join, one was refused, one is invited and one declined.
ORGANIZATIONS = {
    "Margalla Digital Evidence Unit": (
        "Zara Hamid,Kamran Yousaf,Nida Aslam,Tariq Mehmood,Rabia Noor,Saad Iqbal,"
        "Imran Shah,Lubna Tahir,Waqas Anwar,Mehwish Karim"
    ),
    "Riverbank University Investigation Office": (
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


def days_ago(days: int):
    return timezone.now() - timedelta(days=days)


def make_organization(name: str, people: list) -> dict:
    """Everyone joins the way a real person would: by asking, or by an invitation."""
    owner, manager, *workers, _, _, _, _ = people
    organization = create_organization(owner, name)
    request = request_to_join(manager, organization.pk, "I will manage the cases of the unit.")
    accept_request(request.pk, owner, OrgRole.MANAGER)
    for worker in workers:
        answer_invitation(invite(owner, worker.email, OrgRole.MEMBER).pk, worker, True)
    return {"owner": owner, "manager": manager, "workers": workers, "organization": organization}


def make_newcomers(team: dict, people: list) -> None:
    """The last days: one person asks, one was refused, one is invited and one declined."""
    asking, refused, invited, declined = people
    owner, organization = team["owner"], team["organization"]
    refuse_request(request_to_join(refused, organization.pk).pk, owner)
    answer_invitation(invite(owner, declined.email, OrgRole.MANAGER).pk, declined, False)
    invite(owner, invited.email, OrgRole.MEMBER)
    request_to_join(asking, organization.pk, "I start on the first of the month as an analyst.")


def make_handover_case(team: dict) -> None:
    """An open case whose four items show every state of a handover."""
    owner, (first, _, analyst, helper) = team["owner"], team["workers"]
    case = open_case(
        owner,
        title="Phones and disks from the server room",
        authority=make_authority(timezone.now()),
        description="Two phones and two disks were found in the server room after an alarm. "
        "Nobody has said that they own them.",
        category="INTRUSION",
        priority="HIGH",
        investigators=[first.pk],
        analysts=[analyst.pk],
    )
    add_member(case.pk, owner, user=helper.pk, role=Role.ANALYST)
    models = [
        ("Hard drive", "Samsung 870 EVO 500 GB"),
        ("Mobile device", "Samsung Galaxy S21"),
        ("Hard drive", "Crucial MX500 1 TB"),
        ("Mobile device", "Nokia G21"),
    ]
    items = make_items(case, first, models)
    copy = "Make a forensic copy"
    sent = [send_handover(i.pk, first, receiver=analyst.pk, purpose=copy) for i in items]
    accept_handover(sent[0].pk, analyst)
    reject_handover(sent[1].pk, analyst, "The seal number on the bag does not match the record.")
    cancel_handover(sent[2].pk, first)
    typed = hashlib.sha256(b"demonstration disk image").hexdigest()
    image = add_outside_file(
        items[0],
        first,
        name="server_room_disk.E01",
        size=500 * 10**9,
        sha256=typed,
        tool="FTK Imager 4.7",
    )
    check_hash(image, analyst, sha256=typed, reason="after the handover")
    check_hash(items[0].files.get(kind="UPLOADED"), analyst)
    note = "The copy was made without read errors, and its hash equals the first hash."
    add_note(case.pk, analyst, text=note, exhibit=items[0].pk)
    make_tasks(case, owner, [first, analyst, helper], finished=False)


def make_report_case(team: dict) -> None:
    """A case whose first report is returned. It is closed, then opened again for a third."""
    owner, (_, investigator, _, analyst) = team["owner"], team["workers"]
    case = open_case(
        owner,
        title="Research files on a private USB drive",
        authority=make_authority(timezone.now()),
        description="A research group found its unpublished files in the hands of another group.",
        category="DATA_THEFT",
        investigators=[investigator.pk],
        analysts=[analyst.pk],
    )
    items = make_items(case, investigator, [("USB storage", "SanDisk Cruzer Blade 32 GB")])
    hand_to_analyst(items, investigator, analyst)
    found = "Forty-one research files were copied to this USB drive in one evening."
    return_report(write_report(case, analyst, found, items).pk, owner, RETURNED[0])
    approve_report(write_report(case, analyst, found, items).pk, owner)
    record_outcome(items[0].pk, analyst, outcome="KEPT", note="the evidence room")
    close_case(case.pk, owner)
    reopen_case(case.pk, owner, "A second USB drive was handed in.")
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
    app = SocialApp.objects.create(provider="demo", name="Demonstration login", client_id="demo")
    account = SocialAccount.objects.create(user=person, provider="demo", uid=secrets.token_hex(8))
    SocialToken.objects.create(app=app, account=account, token=secrets.token_hex(16))
    session = import_module(settings.SESSION_ENGINE).SessionStore()
    session["demonstration"] = True
    session.create()
    UserSession.objects.create(
        user=person,
        ip="192.0.2.1",
        user_agent="Mozilla/5.0 (demonstration)",
        session_key=session.session_key,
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
            with clock(days_ago(370)):
                team = make_organization(name, accounts)
            workers = team["workers"]
            cast = {
                "Sana": team["manager"],
                "you": team["owner"],
                "investigators": workers[:2],
                "analysts": workers[2:],
            }
            make_many_cases(cast, seed=number)
            with clock(days_ago(24)):
                make_report_case(team)
            # Everybody has read the notices of the past year. The next ones are new.
            for person in accounts:
                mark_read(person)
            with clock(days_ago(5)):
                make_handover_case(team)
            with clock(days_ago(2)):
                make_newcomers(team, accounts[6:])
            self.stdout.write(f"{name}: owner {accounts[0].email}, manager {accounts[1].email},")
            self.stdout.write("  members " + ", ".join(one.email for one in workers))
        # A person outside the organizations, so that no member seems to use another login.
        fill_library_tables(accounts[-1], administrator)
