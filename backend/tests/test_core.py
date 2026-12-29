import threading

import pytest
from django.db import DatabaseError, connection, transaction

from accounts.models import User
from custody.models import Case, CustodyEntry
from custody.services import append_entry, verify_chain
from organizations.models import Organization

PASSWORD = "a-long-test-passphrase-1"


def test_user_has_no_username():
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
def test_three_wrong_passwords_lock_the_account(client):
    User.objects.create_user("ali@example.com", PASSWORD)
    url = "/_allauth/browser/v1/auth/login"

    def login(password):
        data = {"email": "ali@example.com", "password": password}
        return client.post(url, data, content_type="application/json").status_code

    for _ in range(3):
        assert login("wrong-password") == 400
    assert login(PASSWORD) != 200  # even the right password is refused during the lock
