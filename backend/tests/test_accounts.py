"""Sign-up, login and the management of accounts."""

import logging
import re
from urllib.parse import unquote

import pytest
from allauth.account.models import EmailAddress
from django.core.management import call_command

from accounts.models import User

from .conftest import PASSWORD, Browser, make_user

pytestmark = pytest.mark.django_db
AUTH = "/_allauth/browser/v1/auth/"


def post(browser, address, **data):
    return browser.post(AUTH + address, data, content_type="application/json")


def login(browser, email, password=PASSWORD):
    return post(browser, "login", email=email, password=password).status_code


@pytest.mark.parametrize(
    ("password", "accepted"),
    [("Tr0ub4dor-x", False), ("Tr0ub4dor-xy", True), ("Tr0ub4dor-xy-and-18-more-chars", True)],
    ids=["11 characters", "12 characters", "30 characters"],
)
def test_password_shorter_than_12_is_refused(client, password, accepted):
    post(client, "signup", email="new@example.com", password=password)
    assert User.objects.filter(email="new@example.com").exists() == accepted


def test_without_the_email_check_sign_up_logs_in_at_once(client, settings):
    settings.ACCOUNT_EMAIL_VERIFICATION = "none"
    assert post(client, "signup", email="new@example.com", password=PASSWORD).status_code == 200


def test_unverified_email_cannot_log_in(client, mailoutbox):
    post(client, "signup", email="new@example.com", password=PASSWORD)
    assert login(Browser(), "new@example.com") == 401
    key = re.search(r"/verify-email/(\S+)", mailoutbox[0].body).group(1)
    # The link holds the key in address form, for example %3A for a colon.
    post(Browser(), "email/verify", key=unquote(key))
    assert login(Browser(), "new@example.com") == 200


def test_capital_letters_in_an_email_do_not_matter(client):
    make_user("Ali", PASSWORD)
    assert login(client, "Ali@Example.com") == 200


def test_password_is_stored_as_argon2():
    assert make_user("Ali", PASSWORD).password.startswith("argon2")


def test_two_wrong_passwords_do_not_lock(client):
    make_user("Ali", PASSWORD)
    assert login(client, "ali@example.com", "wrong-1") == 400
    assert login(client, "ali@example.com", "wrong-2") == 400
    assert login(client, "ali@example.com") == 200


def test_correct_login_does_not_reset_the_count():
    """Decision D-01: the lock counts three wrong passwords within 15 minutes."""
    make_user("Ali", PASSWORD)
    for password in ("wrong-1", "wrong-2"):
        login(Browser(), "ali@example.com", password)
    assert login(Browser(), "ali@example.com") == 200
    login(Browser(), "ali@example.com", "wrong-3")
    assert login(Browser(), "ali@example.com") == 400


def test_lock_of_one_person_does_not_lock_another():
    make_user("Ali", PASSWORD)
    make_user("Bilal", PASSWORD)
    for _ in range(3):
        login(Browser(), "ali@example.com", "wrong")
    assert login(Browser(), "bilal@example.com") == 200


def test_password_is_not_logged(client, caplog):
    make_user("Ali", PASSWORD)
    with caplog.at_level(logging.DEBUG):
        login(client, "ali@example.com", "my-secret-wrong-password")
        login(client, "ali@example.com")
    assert PASSWORD not in caplog.text
    assert "my-secret-wrong-password" not in caplog.text


def test_person_without_name_gives_it_once():
    user = User.objects.create_user("new@example.com", PASSWORD)
    browser = Browser(user)
    assert browser.get("/api/me").json()["name"] == ""
    assert browser.send("PATCH", "me", {"name": " "}).status_code == 400
    assert browser.send("PATCH", "me", {"name": "Noor"}).json()["name"] == "Noor"
    assert browser.send("PATCH", "me", {"name": "Other"}).status_code == 409


def test_person_without_name_cannot_join_case(team):
    nameless = User.objects.create_user("new@example.com", PASSWORD)
    data = {"user": str(nameless.pk), "role": "ANALYST"}
    answer = Browser(team.sana).send("POST", f"cases/{team.case.pk}/members", data)
    assert answer.status_code == 400
    assert Browser(team.sana).get("/api/people").json()[0]["name"]


def test_disabled_user_cannot_log_in():
    admin, ali = make_user("Omar", is_staff=True), make_user("Ali", PASSWORD)
    open_session = Browser(ali)
    assert open_session.get("/api/me").status_code == 200
    change = {"name": "Ali", "is_active": False}
    assert Browser(admin).send("PATCH", f"users/{ali.pk}", change).status_code == 200
    assert login(Browser(), "ali@example.com") != 200
    assert open_session.get("/api/me").status_code == 401


def test_account_cannot_be_deleted():
    admin, ali = make_user("Omar", is_staff=True), make_user("Ali", PASSWORD)
    assert Browser(admin).send("DELETE", f"users/{ali.pk}").status_code == 405
    assert User.objects.filter(pk=ali.pk).exists()


def test_administrator_cannot_disable_own_account():
    admin = make_user("Omar", is_staff=True)
    change = {"name": "Omar", "is_active": False}
    assert Browser(admin).send("PATCH", f"users/{admin.pk}", change).status_code == 409


def test_only_administrator_manages_accounts(team):
    browser = Browser(team.sana)
    assert browser.get("/api/users").status_code == 403
    assert browser.send("POST", "users", {}).status_code == 403
    assert browser.send("PATCH", f"users/{team.ali.pk}", {}).status_code == 403


def test_new_account_gets_a_link_to_set_a_password(mailoutbox):
    data = {"name": "Noor", "email": "Noor@Example.com"}
    admin = Browser(make_user("Omar", is_staff=True))
    assert admin.send("POST", "users", data).json()["login"] == "No password yet"
    assert admin.send("POST", "users", data).status_code == 400  # the email is already used
    key = re.search(r"/password/reset/(\S+)", mailoutbox[0].body).group(1)
    post(Browser(), "password/reset", key=key, password=PASSWORD)
    assert login(Browser(), "noor@example.com") == 200


def test_administrator_made_by_command_can_log_in(client, monkeypatch):
    monkeypatch.setenv("DJANGO_SUPERUSER_PASSWORD", PASSWORD)
    call_command("createsuperuser", email="omar@example.com", interactive=False, verbosity=0)
    assert EmailAddress.objects.get().verified
    assert login(client, "omar@example.com") == 200
    assert client.get("/api/me").json()["is_administrator"]


def test_sign_up_still_works_when_the_mail_server_fails(client, caplog):
    from smtplib import SMTPServerDisconnected
    from unittest import mock

    broken = mock.patch(
        "allauth.account.adapter.DefaultAccountAdapter.send_mail",
        side_effect=SMTPServerDisconnected("down"),
    )
    with broken:
        answer = post(client, "signup", email="new@example.com", password=PASSWORD)
    assert answer.status_code != 500
    assert User.objects.filter(email="new@example.com").exists()
    assert "SMTPServerDisconnected" in caplog.text and "new@example.com" not in caplog.text
