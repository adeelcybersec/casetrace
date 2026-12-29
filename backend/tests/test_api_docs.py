"""The Swagger page is for administrators while developing. Nobody else may read the API map."""

import pytest
from django.conf import settings

from .conftest import Browser, make_user

pytestmark = [
    pytest.mark.django_db,
    pytest.mark.skipif(not settings.API_DOCS, reason="The API pages exist only while developing"),
]


@pytest.mark.parametrize("address", ["/api/docs/", "/api/schema/"])
def test_only_an_administrator_sees_the_api_pages(address):
    assert Browser().get(address).status_code in {401, 403}
    assert Browser(make_user("Ali")).get(address).status_code == 403
    assert Browser(make_user("Omar", is_staff=True)).get(address).status_code == 200


def test_the_swagger_page_keeps_its_own_script():
    """Swagger runs a script of its own, which the site's policy would block."""
    answer = Browser(make_user("Omar", is_staff=True)).get("/api/docs/")
    assert "Content-Security-Policy" not in answer
