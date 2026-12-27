"""CR-03: a link to a file is given only to people of its case."""

import pytest

from evidence.models import DigitalFile

from .conftest import Browser

pytestmark = pytest.mark.django_db


def test_outsider_gets_no_link_to_a_file(team, phone):
    photo = DigitalFile.objects.get(exhibit=phone, kind=DigitalFile.Kind.PHOTO)
    address = f"/api/files/{photo.pk}/link"
    assert "link" in Browser(team.ali).get(address).json()

    answer = Browser(team.outsider).get(address)
    assert answer.status_code == 404
    assert "link" not in answer.json()
