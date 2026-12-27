"""People and cases that many tests need. All names and data are invented."""

from types import SimpleNamespace

import pytest
from allauth.account.models import EmailAddress
from django.test import Client

from accounts.models import User
from cases.services import open_case

PASSWORD = "a-long-test-passphrase-1"


def make_user(name: str, **extra) -> User:
    email = f"{name.lower()}@example.com"
    user = User.objects.create_user(email, PASSWORD, first_name=name, **extra)
    EmailAddress.objects.create(user=user, email=email, verified=True, primary=True)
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


@pytest.fixture
def team(db):
    """The team of the story: Sana leads, Ali and Bilal investigate, Hina reviews."""
    sana = make_user("Sana", can_create_cases=True)
    ali, bilal, hina = make_user("Ali"), make_user("Bilal"), make_user("Hina")
    case = open_case(
        sana,
        title="Stolen phone",
        authority="Letter 12",
        investigators=[ali.pk, bilal.pk],
        reviewers=[hina.pk],
    )
    return SimpleNamespace(
        case=case, sana=sana, ali=ali, bilal=bilal, hina=hina, outsider=make_user("Zara")
    )
