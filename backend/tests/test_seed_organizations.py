"""The invented organizations: every role, every table, and only on a demonstration server."""

import pytest
from django.core import mail
from django.core.management import CommandError, call_command
from django.db import connection

from accounts.models import User
from cases.models import Case, CaseMember, Role
from custody.models import Handover
from export.checkpoints import check_record
from organizations.models import Membership, Organization, OrgRole


def empty_tables() -> list:
    empty = []
    with connection.cursor() as cursor:
        for table in connection.introspection.table_names():
            cursor.execute(f"SELECT EXISTS (SELECT 1 FROM {connection.ops.quote_name(table)})")
            if not cursor.fetchone()[0]:
                empty.append(table)
    return empty


@pytest.mark.django_db(transaction=True)
def test_every_role_and_every_table_has_data(settings, client):
    settings.DEBUG = True
    call_command("seed_organizations")
    assert empty_tables() == []
    assert Organization.objects.count() == 2
    for organization in Organization.objects.all():
        members = Membership.objects.filter(organization=organization)
        assert set(members.values_list("role", flat=True)) == set(OrgRole.values)
        in_cases = CaseMember.objects.filter(case__organization=organization)
        assert set(in_cases.values_list("role", flat=True)) == set(Role.values)
        states = Handover.objects.filter(exhibit__case__organization=organization)
        assert set(states.values_list("state", flat=True)) == set(Handover.State.values)
        cases = Case.objects.filter(organization=organization)
        assert set(cases.values_list("state", flat=True)) == set(Case.State.values)
    assert all(check_record(case.pk)["valid"] for case in Case.objects.all())
    assert mail.outbox == []
    # On the screens the data reads like real work, but every address is an invented one.
    words = Case.objects.values_list("title", "authority", "description")
    assert not any("invented" in text.lower() for case in words for text in case)
    assert not User.objects.exclude(email__endswith="@example.com").exists()
    # The invented login provider must not disturb the real login page.
    assert client.get("/_allauth/browser/v1/config").status_code == 200
    with pytest.raises(CommandError):
        call_command("seed_organizations")


@pytest.mark.django_db
def test_a_real_server_refuses_the_invented_people(settings, monkeypatch):
    settings.DEBUG = False
    monkeypatch.delenv("ALLOW_DEMO_DATA", raising=False)
    with pytest.raises(CommandError):
        call_command("seed_organizations")
    assert not User.objects.exists()
