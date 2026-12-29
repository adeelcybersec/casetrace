import re
import threading

import pytest
from allauth.account.models import EmailAddress
from allauth.core import context
from allauth.socialaccount.adapter import get_adapter
from allauth.socialaccount.helpers import complete_social_login
from allauth.socialaccount.models import SocialAccount, SocialLogin
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.middleware import MessageMiddleware
from django.contrib.sessions.middleware import SessionMiddleware
from django.db import DatabaseError, connection, transaction

from accounts.models import User
from custody.models import Case, CustodyEntry
from custody.services import append_entry, verify_chain
from organizations.models import Organization

PASSWORD = "a-long-test-passphrase-1"


def google_login(rf, email, verified=True, uid="g-1"):
    request = rf.get("/")
    SessionMiddleware(lambda r: None).process_request(request)
    MessageMiddleware(lambda r: None).process_request(request)
    request.user = AnonymousUser()
    provider = get_adapter().get_provider(request, "google")
    login = SocialLogin(
        provider=provider,
        user=User(email=email),
        account=SocialAccount(provider="google", uid=uid),
        email_addresses=[EmailAddress(email=email, verified=verified, primary=True)],
    )
    with context.request_context(request):
        complete_social_login(request, login)
    return request


def local_user(email, verified):
    user = User.objects.create_user(email, PASSWORD)
    EmailAddress.objects.create(user=user, email=email, verified=verified, primary=True)
    return user


@pytest.mark.django_db
def test_google_joins_verified_account_and_keeps_password(rf):
    user = local_user("ali@example.com", verified=True)
    google_login(rf, "Ali@Example.com")
    user.refresh_from_db()
    assert User.objects.count() == 1
    assert SocialAccount.objects.get().user_id == user.pk
    assert user.check_password(PASSWORD)


@pytest.mark.django_db
def test_google_wipes_password_set_before_email_was_verified(rf):
    user = local_user("victim@example.com", verified=False)
    google_login(rf, "victim@example.com")
    user.refresh_from_db()
    assert User.objects.count() == 1
    assert not user.has_usable_password()


@pytest.mark.django_db
def test_unverified_google_email_never_joins(rf):
    local_user("ali@example.com", verified=True)
    google_login(rf, "ali@example.com", verified=False)
    assert not SocialAccount.objects.filter(user__email="ali@example.com").exists()


@pytest.mark.django_db
def test_new_google_user_has_no_username():
    assert "username" not in {f.name for f in User._meta.get_fields()}


@pytest.mark.django_db
def test_custody_rows_are_append_only():
    user = User.objects.create_user("a@example.com")
    lab = Organization.objects.create(name="Invented lab", created_by=user)
    case = Case.objects.create(title="t", organization=lab)
    append_entry(case_id=case.pk, action="RECEIVED", actor=user)
    for sql in ("UPDATE custody_custodyentry SET action='X'", "DELETE FROM custody_custodyentry"):
        with pytest.raises(DatabaseError), transaction.atomic(), connection.cursor() as c:
            c.execute(sql)
    assert verify_chain(case.pk)["valid"]


@pytest.mark.django_db(transaction=True)
def test_fifty_parallel_writers_make_one_chain():
    user = User.objects.create_user("a@example.com")
    lab = Organization.objects.create(name="Invented lab", created_by=user)
    case = Case.objects.create(title="t", organization=lab)

    def write():
        try:
            append_entry(case_id=case.pk, action="VIEWED", actor=user)
        finally:
            connection.close()

    threads = [threading.Thread(target=write) for _ in range(50)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert CustodyEntry.objects.count() == 50
    assert verify_chain(case.pk)["count"] == 50


@pytest.mark.django_db
def test_google_first_user_can_add_password_by_emailed_link(rf, client, mailoutbox):
    google_login(rf, "sara@example.com")
    user = User.objects.get()
    assert not user.has_usable_password()
    base = "/_allauth/browser/v1/auth/"
    client.post(
        base + "signup",
        {"email": "sara@example.com", "password": PASSWORD},
        content_type="application/json",
    )
    assert User.objects.count() == 1  # signing up again never makes a second account
    user.refresh_from_db()
    assert not user.has_usable_password()  # and never sets a password directly
    mailoutbox.clear()
    client.post(
        base + "password/request",
        {"email": "sara@example.com"},
        content_type="application/json",
    )
    key = re.search(r"/password/reset/(\S+)", mailoutbox[0].body).group(1)
    client.post(
        base + "password/reset",
        {"key": key, "password": PASSWORD},
        content_type="application/json",
    )
    user.refresh_from_db()
    assert user.check_password(PASSWORD)
    assert SocialAccount.objects.get().user_id == user.pk


@pytest.mark.django_db
def test_three_wrong_passwords_lock_the_account(client):
    local_user("ali@example.com", verified=True)
    url = "/_allauth/browser/v1/auth/login"

    def login(password):
        data = {"email": "ali@example.com", "password": password}
        return client.post(url, data, content_type="application/json").status_code

    for _ in range(3):
        assert login("wrong-password") == 400
    assert login(PASSWORD) != 200  # even the right password is refused during the lock
