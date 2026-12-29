"""People and cases that many tests need. All names and data are invented."""

from types import SimpleNamespace

import pytest
from allauth.account.models import EmailAddress
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client

from accounts.models import User
from cases.services import open_case
from evidence.services import register_exhibit
from export.signing import make_key_file
from organizations.models import Membership, Organization, OrgRole

PASSWORD = "a-long-test-passphrase-1"


TEST_LAB = "Invented test lab"


def join(user: User, organization_name: str, role: str) -> None:
    organization = Organization.objects.filter(name=organization_name).first()
    if not organization:
        organization = Organization.objects.create(name=organization_name, created_by=user)
    Membership.objects.create(user=user, organization=organization, role=role)


def make_user(
    name: str, password=None, *, can_create_cases=False, organization=TEST_LAB, **extra
) -> User:
    """Without a password the test runs faster, because Argon2 is slow on purpose.

    Everyone joins the same invented organization, unless the test names another or None.
    A site administrator (is_staff) joins none, like on the real site.
    """
    email = f"{name.lower()}@example.com"
    user = User.objects.create_user(email, password, first_name=name, **extra)
    EmailAddress.objects.create(user=user, email=email, verified=True, primary=True)
    if organization and not user.is_staff:
        join(user, organization, OrgRole.MANAGER if can_create_cases else OrgRole.MEMBER)
    return user


class Browser(Client):
    """A test client that is logged in and sends JSON."""

    def __init__(self, user=None):
        super().__init__()
        if user:
            self.force_login(user)

    def send(self, method: str, address: str, data=None):
        return self.generic(method, f"/api/{address}", self._json(data), "application/json")

    def _json(self, data):
        return self._encode_json(data or {}, "application/json")


@pytest.fixture(autouse=True)
def email_check_on(settings):
    """The tests check the real rule, even when the local .env turns the email link off."""
    settings.ACCOUNT_EMAIL_VERIFICATION = "mandatory"


@pytest.fixture(autouse=True)
def own_folder(settings, tmp_path):
    """Every test keeps its files in its own temporary folder."""
    settings.MEDIA_ROOT = tmp_path / "media"


@pytest.fixture(autouse=True, scope="session")
def signing_key(tmp_path_factory):
    """One key for the whole test run. It is never a real key."""
    from django.conf import settings

    settings.SIGNING_KEY_FILE = tmp_path_factory.mktemp("key") / "signing_key.pem"
    make_key_file(settings.SIGNING_KEY_FILE)


@pytest.fixture
def team(db):
    """The team of the story: Sana manages, Ali and Bilal investigate, Hina analyses."""
    sana = make_user("Sana", can_create_cases=True)
    ali, bilal, hina = make_user("Ali"), make_user("Bilal"), make_user("Hina")
    case = open_case(
        sana,
        title="Stolen phone",
        authority="Letter 12",
        investigators=[ali.pk, bilal.pk],
        analysts=[hina.pk],
    )
    return SimpleNamespace(
        case=case, sana=sana, ali=ali, bilal=bilal, hina=hina, outsider=make_user("Zara")
    )


PNG = b"\x89PNG\r\n\x1a\n" + b"invented photo"
PHONE = {
    "kind": "Mobile device",
    "make_model": "Samsung Galaxy A14",
    "serial_number": "R58X00SAMPLE",
    "received_from": "Hostel office",
    "condition": "Screen cracked, powered off",
    "seal_number": "S-1042",
    "storage_place": "Locker 3",
}


def upload(content: bytes, name: str = "file.bin") -> SimpleUploadedFile:
    return SimpleUploadedFile(name, content)


@pytest.fixture
def phone(team):
    """Ali registers the stolen phone, so he is its first holder."""
    return register_exhibit(team.case.pk, team.ali, photo=upload(PNG, "phone.png"), **PHONE)


TEXT = {
    "summary": "The phone was received sealed and a copy was made.",
    "method": "The copy was made with FTK Imager.",
    "limits": "Deleted files were not examined.",
    "findings": [{"text": "One photo was taken after the theft.", "exhibit_id": ""}],
}


@pytest.fixture
def draft(team, phone):
    """Bilal has started version 1."""
    from reports.models import Report

    Browser(team.bilal).send("POST", f"cases/{team.case.pk}/reports")
    return Report.objects.get()


@pytest.fixture
def sent_report(team, draft):
    """Bilal has sent version 1 to the manager for review."""
    Browser(team.bilal).send("PUT", f"reports/{draft.pk}", TEXT)
    Browser(team.bilal).send("POST", f"reports/{draft.pk}/send")
    return draft
