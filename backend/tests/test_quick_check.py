"""CR-07: check a file first, and choose a case later."""

import hashlib

import pytest

from custody.models import CustodyEntry
from evidence.models import DigitalFile, Examination
from evidence.quick_check import SAMPLE_NAMES, SAMPLES

from .conftest import Browser, make_user, upload

pytestmark = pytest.mark.django_db


def check(user, content: bytes, name: str):
    return Browser(user).post("/api/quick-checks", {"file": upload(content, name)})


def test_person_without_a_case_gets_the_findings():
    content = (SAMPLES / "phishing.eml").read_bytes()
    answer = check(make_user("Zara"), content, "phishing.eml")
    assert answer.status_code == 200
    found = answer.json()
    assert found["alert_count"] == 5
    assert found["file_sha256"] == hashlib.sha256(content).hexdigest()


def test_nothing_is_saved(settings):
    assert check(make_user("Zara"), b"MZ program", "photo.jpg").json()["alert_count"] == 1
    assert not DigitalFile.objects.exists()
    assert not Examination.objects.exists()
    assert not CustodyEntry.objects.exists()
    assert not settings.MEDIA_ROOT.exists()


def test_place_of_a_file_inside_the_image_is_not_sent():
    content = (SAMPLES / "usb-stick.dd").read_bytes()
    found = check(make_user("Zara"), content, "usb-stick.dd").json()
    assert any(one["deleted"] for one in found["files"])
    assert not {"start", "inode"} & set(found["files"][0])


def test_quick_check_has_the_same_limits_as_evidence(settings):
    user = make_user("Zara")
    assert check(user, b"", "empty.txt").status_code == 400
    settings.MAX_FILE_BYTES = 4
    assert "larger" in check(user, b"12345", "big.txt").json()["fields"]["file"]
    assert Browser(user).post("/api/quick-checks").status_code == 400
    assert Browser().post("/api/quick-checks").status_code == 401


@pytest.mark.parametrize("name", SAMPLE_NAMES)
def test_samples_can_be_loaded(name):
    answer = Browser(make_user("Zara")).get(f"/api/samples/{name}")
    assert b"".join(answer.streaming_content) == (SAMPLES / name).read_bytes()


def test_only_listed_samples_and_only_after_login():
    user = Browser(make_user("Zara"))
    for name in ("README.md", "..", "%2e%2e%2f%2e%2e%2fconfig%2fsettings.py", "..%5cconftest.py"):
        assert user.get(f"/api/samples/{name}").status_code == 404
    assert Browser().get("/api/samples/laptop.dd").status_code == 401


def test_open_cases_are_offered_only_to_people_who_work_in_them(team):
    def cases(user):
        return Browser(user).get("/api/examinations").json()["cases"]

    assert [one["id"] for one in cases(team.ali)] == [team.case.pk]
    assert cases(team.hina) == cases(team.outsider) == []


def test_one_person_can_start_only_a_few_checks_in_a_minute(monkeypatch):
    monkeypatch.setattr("evidence.views.QuickCheckLimit.rate", "2/min")
    user = make_user("Zara")
    assert [check(user, b"hello", "note.txt").status_code for _ in range(3)] == [200, 200, 429]
    assert check(make_user("Bilal"), b"hello", "note.txt").status_code == 200
