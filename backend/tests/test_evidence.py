"""Exhibits, files, hashes and storage."""

import hashlib
import time

import boto3
import pytest
from moto import mock_aws

from cases.models import Case
from cases.services import move_case
from custody.models import CustodyEntry
from evidence import storage
from evidence.models import DigitalFile, Exhibit
from evidence.services import add_file, add_outside_file

from .conftest import PHONE, PNG, Browser, make_user, upload

pytestmark = pytest.mark.django_db
HASH = "ab" * 32


@pytest.fixture(params=["local", "r2"])
def both_storages(request, settings):
    """Run a test twice: with the local folder, and with a pretend R2."""
    if request.param == "local":
        yield
        return
    settings.STORAGE_BACKEND, settings.R2_BUCKET = "r2", "casetrace"
    settings.R2_ACCESS_KEY_ID = settings.R2_SECRET_ACCESS_KEY = "test"
    with mock_aws():
        storage.bucket.cache_clear()
        boto3.client("s3", region_name="us-east-1").create_bucket(Bucket="casetrace")
        yield
    storage.bucket.cache_clear()


def register(user, case, photo=PNG, **changes):
    data = PHONE | changes | {"photo": upload(photo, "phone.png")}
    return Browser(user).post(f"/api/cases/{case.pk}/exhibits", data)


def send_file(user, exhibit, content: bytes, name="notes.txt"):
    address = f"/api/exhibits/{exhibit.pk}/files"
    return Browser(user).post(address, {"file": upload(content, name)})


def test_person_who_registers_is_first_holder(team, both_storages):
    answer = register(team.ali, team.case)
    assert answer.status_code == 201
    assert answer.json()["number"] == "E01"
    assert answer.json()["holder"]["name"] == "Ali"
    actions = list(CustodyEntry.objects.order_by("sequence").values_list("action", flat=True))
    assert actions == ["CASE_OPENED", "EXHIBIT_REGISTERED", "FILE_ADDED"]
    assert register(team.bilal, team.case).json()["number"] == "E02"


def test_search_finds_serial_number(team, phone):
    found = Browser(team.hina).get("/api/cases", {"search": "r58x00"}).json()["results"]
    assert [one["exhibit_count"] for one in found] == [1]


def test_evidence_list_shows_only_my_cases(team, phone):
    found = Browser(team.hina).get("/api/evidence", {"search": "r58x00"}).json()["results"]
    assert [(one["number"], one["case_number"]) for one in found] == [
        (phone.number, phone.case.number)
    ]
    assert Browser(make_user("Nobody")).get("/api/evidence").json()["results"] == []
    assert Browser(team.hina).get("/api/evidence", {"kind": "Laptop"}).json()["results"] == []
    assert Browser(team.hina).get("/api/evidence", {"kind": "Spaceship"}).status_code == 400


def test_photo_type_and_size_are_checked(team, settings):
    settings.MAX_PHOTO_BYTES = 100
    for wrong in (b"", b"<html>", b"GIF89a", PNG + 100 * b"x"):
        answer = register(team.ali, team.case, photo=wrong)
        assert answer.status_code == 400
        assert "photo" in answer.json()["fields"]
    assert register(team.ali, team.case, photo=b"\xff\xd8\xff and more").status_code == 201


@pytest.mark.parametrize("field", list(PHONE))
@pytest.mark.parametrize("value", ["", "  ", "x" * 201])
def test_bad_input_is_refused(team, field, value):
    answer = register(team.ali, team.case, **{field: value})
    assert answer.status_code == 400
    assert set(answer.json()["fields"]) == {field}


@pytest.mark.parametrize(
    ("size", "status"), [(0, 400), (1, 201), (1000, 201), (1001, 400)], ids=str
)
def test_file_size_limits(team, phone, settings, size, status):
    settings.MAX_FILE_BYTES = 1000
    assert send_file(team.ali, phone, size * b"x").status_code == status


def test_server_calculates_the_hash(team, phone, both_storages):
    content = b"findings " * 300_000  # larger than one piece
    file = send_file(team.ali, phone, content).json()
    assert file["sha256"] == hashlib.sha256(content).hexdigest()
    assert (file["number"], file["size"]) == ("E01-F1", len(content))


def test_damaged_upload_is_not_saved(team, phone, monkeypatch, settings):
    monkeypatch.setattr(storage, "stored_hash", lambda key: "0" * 64)
    files_before = sum(one.is_file() for one in settings.MEDIA_ROOT.rglob("*"))
    answer = send_file(team.ali, phone, b"evidence")
    assert answer.status_code == 500
    assert "nothing was saved" in answer.json()["message"]
    assert not DigitalFile.objects.filter(kind="UPLOADED").exists()
    assert sum(one.is_file() for one in settings.MEDIA_ROOT.rglob("*")) == files_before


def test_file_refused_by_a_rule_leaves_nothing_in_storage(team, phone, settings):
    move_case(team.case, Case.State.CLOSED)
    assert send_file(team.ali, phone, b"late").status_code == 409
    assert sum(one.is_file() for one in settings.MEDIA_ROOT.rglob("*")) == 1  # the photo


def test_typed_hash_is_marked_as_typed(team, phone):
    data = {"name": "phone.E01", "size": 64 * 10**9, "sha256": HASH.upper(), "tool": "FTK Imager"}
    address = f"exhibits/{phone.pk}/outside-files"
    file = Browser(team.ali).send("POST", address, data).json()
    assert (file["kind"], file["sha256"]) == ("OUTSIDE", HASH)
    assert CustodyEntry.objects.last().details["hash_from"] == "typed by Ali from FTK Imager"
    assert Browser(team.ali).get(f"/api/files/{file['id']}/link").status_code == 409


@pytest.mark.parametrize("wrong", ["", "ab" * 31, "ab" * 33, "xy" * 32, 5, None])
def test_wrong_hash_text_is_refused(team, phone, wrong):
    data = {"name": "phone.E01", "size": 5, "sha256": wrong, "tool": "FTK Imager"}
    answer = Browser(team.ali).send("POST", f"exhibits/{phone.pk}/outside-files", data)
    assert answer.status_code == 400
    assert set(answer.json()["fields"]) == {"sha256"}


def test_hash_check_uses_first_custody_entry(team, phone, both_storages):
    """A person who changes both the file and the file table is still found."""
    file = add_file(phone, team.ali, upload(b"original"))
    address = f"files/{file.pk}/hash-checks"
    assert Browser(team.hina).send("POST", address).json()["matches"]

    storage.save(file.storage_key, upload(b"changed!"))
    DigitalFile.objects.filter(pk=file.pk).update(sha256=hashlib.sha256(b"changed!").hexdigest())
    assert not Browser(team.hina).send("POST", address).json()["matches"]
    assert CustodyEntry.objects.last().details["matches"] is False


def test_missing_stored_file_is_reported(team, phone, both_storages):
    file = add_file(phone, team.ali, upload(b"original"))
    storage.remove(file.storage_key)
    answer = Browser(team.ali).send("POST", f"files/{file.pk}/hash-checks")
    assert answer.status_code == 409
    assert "missing" in answer.json()["message"]


def test_analyst_can_type_a_hash(team, phone):
    values = {"name": "phone.E01", "size": 5, "sha256": HASH, "tool": "FTK Imager"}
    file = add_outside_file(phone, team.ali, **values)
    address = f"files/{file.pk}/hash-checks"
    assert Browser(team.hina).send("POST", address, {"sha256": HASH}).json()["matches"]
    assert Browser(team.ali).send("POST", address, {"sha256": HASH}).json()["matches"]
    assert not Browser(team.ali).send("POST", address, {"sha256": "cd" * 32}).json()["matches"]


def test_link_expires_after_60_seconds(team, phone, monkeypatch):
    file = phone.files.get()
    link = Browser(team.hina).get(f"/api/files/{file.pk}/link").json()["link"]
    answer = Browser(team.hina).get(link)
    assert b"".join(answer.streaming_content) == PNG
    assert answer["Content-Disposition"].startswith("attachment")
    assert Browser(team.outsider).get(link).status_code == 404
    assert Browser(team.hina).get(link + "x").status_code == 404

    now = time.time()
    monkeypatch.setattr(time, "time", lambda: now + 61)
    assert storage.read_link(link.rsplit("/", 1)[1]) is None


def test_r2_link_lasts_60_seconds_and_forces_a_download(settings):
    settings.STORAGE_BACKEND, settings.R2_BUCKET = "r2", "casetrace"
    settings.R2_ACCESS_KEY_ID = settings.R2_SECRET_ACCESS_KEY = "test"
    storage.bucket.cache_clear()
    link = storage.make_link(1, "cases/1/a", "secret name.txt")
    storage.bucket.cache_clear()
    assert "X-Amz-Expires=60" in link
    assert "response-content-disposition=attachment" in link


def test_object_name_has_only_ids(team, phone):
    file = phone.files.get()
    assert file.storage_key == f"cases/{team.case.pk}/{file.pk}"


def test_only_an_open_case_accepts_evidence(team):
    for state in (Case.State.IN_REVIEW, Case.State.APPROVED, Case.State.CLOSED):
        move_case(team.case, state)
        assert register(team.ali, team.case).status_code == 409
    assert not Exhibit.objects.exists()


def test_type_must_come_from_the_list(team):
    answer = register(team.ali, team.case, kind="Toaster")
    assert answer.status_code == 400
    assert answer.json()["fields"]["kind"] == "Choose the type."
