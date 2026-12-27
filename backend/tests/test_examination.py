"""CR-04: examine a file or a disk image, and recover a deleted file."""

import json
import subprocess
from pathlib import Path

import pytest

from custody.models import CustodyEntry
from evidence import examination, storage
from evidence.models import DigitalFile, Examination
from evidence.services import add_file
from export.checkpoints import check_record

from .conftest import PNG, Browser, upload

pytestmark = pytest.mark.django_db
USB = (Path(__file__).parent / "samples" / "usb-stick.dd").read_bytes()


@pytest.fixture
def stick(team, phone):
    return add_file(phone, team.ali, upload(USB, "usb-stick.dd"))


@pytest.fixture
def examined(team, stick):
    answer = Browser(team.ali).send("POST", f"files/{stick.pk}/examination")
    assert answer.status_code == 201
    return answer.json()


def by_name(result: dict, name: str) -> dict:
    return next(one for one in result["files"] if one["path"].endswith(name))


def number_of(result: dict, name: str) -> int:
    return result["files"].index(by_name(result, name))


def recover(user, file, number):
    return Browser(user).send("POST", f"files/{file.pk}/recoveries", {"number": number})


def test_image_lists_present_and_deleted_files(examined):
    assert examined["disk_image"] and examined["complete"]
    deleted = {one["path"]: one["deleted"] for one in examined["files"]}
    assert deleted == {
        "/Photos/night photo.jpg": False,
        "/Photos/holiday.jpg": False,
        "/shopping list.txt": False,
        "/market links.txt": True,
        "/meeting plan.txt": True,
    }


def test_times_are_shown_as_the_disk_stores_them(examined):
    assert by_name(examined, "night photo.jpg")["modified"] == "2026-11-28T22:47:10+00:00"


def test_disguised_program_and_rule_give_alerts(examined):
    assert by_name(examined, "holiday.jpg")["kind"] == "Windows program"
    assert examined["alerts"] == [
        "/Photos/holiday.jpg is really a Windows program",
        "/market links.txt: Address of a hidden site in the Tor network (MITRE ATT&CK T1090.003)",
    ]


def test_photo_shows_camera_time_and_place(examined):
    assert by_name(examined, "night photo.jpg")["photo"] == {
        "camera": "Samsung Galaxy A14",
        "taken": "2026:11:28 22:47:10",
        "place": "31.59250, 74.30944",
    }


def test_result_is_in_the_custody_record(team, stick, examined):
    entry = CustodyEntry.objects.get(action="FILE_EXAMINED")
    assert entry.details["result_sha256"] == examined["result_sha256"]
    assert (entry.details["files"], entry.details["deleted"]) == (5, 2)
    record = Browser(team.hina).get(f"/api/cases/{team.case.pk}/custody").json()
    assert "examined: 5 files, 2 deleted, 2 alerts" in json.dumps(record)


def test_original_file_is_not_changed(stick, examined):
    assert storage.stored_hash(stick.storage_key) == stick.sha256


@pytest.mark.parametrize("part", ["result", "summary"])
def test_changed_result_is_noticed(team, stick, examined, part):
    assert check_record(team.case.pk)["valid"]
    saved = Examination.objects.get()
    getattr(saved, part)["tools"] = "Something else"
    saved.save()
    record = check_record(team.case.pk)
    assert not record["valid"]
    assert stick.number in json.dumps(record)


def test_removed_result_is_noticed(team, examined):
    Examination.objects.all().delete()
    assert not check_record(team.case.pk)["valid"]


def test_deleted_file_is_recovered_as_evidence(team, stick, examined):
    answer = recover(team.ali, stick, number_of(examined, "meeting plan.txt"))
    assert answer.status_code == 201
    file = DigitalFile.objects.get(pk=answer.json()["id"])
    with storage.open_file(file.storage_key) as content:
        assert content.read().startswith(b"Meet at the old bridge at 23:00.")
    assert file.sha256 == by_name(examined, "meeting plan.txt")["sha256"]
    entry = CustodyEntry.objects.get(action="FILE_RECOVERED")
    assert entry.details["from_file"] == stick.number
    assert entry.details["path"] == "/meeting plan.txt"
    assert check_record(team.case.pk)["valid"]


@pytest.mark.parametrize("number", [5, -1, "x", None])
def test_wrong_number_is_refused(team, stick, examined, number):
    assert recover(team.ali, stick, number).status_code == 400


def test_recovery_needs_an_examination(team, stick):
    assert recover(team.ali, stick, 0).status_code == 409


def test_roles(team, stick, examined):
    address = f"files/{stick.pk}/examination"
    for user, read, write in ((team.hina, 200, 403), (team.outsider, 404, 404)):
        assert Browser(user).get(f"/api/{address}").status_code == read
        assert Browser(user).send("POST", address).status_code == write
        assert recover(user, stick, 0).status_code == write


def test_file_without_examination_answers_409(team, stick):
    assert Browser(team.ali).get(f"/api/files/{stick.pk}/examination").status_code == 409


def test_single_file_is_examined_too(team, phone):
    file = add_file(phone, team.ali, upload(PNG, "invoice.pdf"))
    result = Browser(team.ali).send("POST", f"files/{file.pk}/examination").json()
    assert not result["disk_image"]
    assert result["alerts"] == ["invoice.pdf is really a PNG picture"]
    assert result["files"][0]["photo"] == {"damaged": "The photo details are damaged."}
    assert recover(team.ali, file, 0).status_code == 409


@pytest.mark.parametrize("content", [USB[:5000], USB[:600] + b"\xff" * 60000, b"\x00" * 2000])
def test_damaged_image_does_not_break_the_server(team, phone, content):
    file = add_file(phone, team.ali, upload(content, "broken.dd"))
    answer = Browser(team.ali).send("POST", f"files/{file.pk}/examination")
    assert answer.status_code in (201, 500)
    assert answer.status_code == 201 or not Examination.objects.exists()


def test_changed_file_is_not_examined(team, stick):
    storage.local_path(stick.storage_key).write_bytes(b"replaced")
    answer = Browser(team.ali).send("POST", f"files/{stick.pk}/examination")
    assert answer.status_code == 409
    assert not Examination.objects.exists()


def test_missing_and_outside_files_are_refused(team, stick, phone):
    storage.remove(stick.storage_key)
    assert Browser(team.ali).send("POST", f"files/{stick.pk}/examination").status_code == 409
    data = {"name": "big.dd", "size": 10**12, "sha256": "a" * 64, "tool": "FTK Imager"}
    outside = Browser(team.ali).send("POST", f"exhibits/{phone.pk}/outside-files", data).json()
    assert Browser(team.ali).send("POST", f"files/{outside['id']}/examination").status_code == 409


def test_slow_examination_is_stopped(team, stick, monkeypatch):
    monkeypatch.setattr(examination, "SECONDS", 0.001)
    answer = Browser(team.ali).send("POST", f"files/{stick.pk}/examination")
    assert answer.status_code == 409
    assert "too long" in answer.json()["message"]


def test_examiner_gets_no_secret(monkeypatch):
    seen = {}

    def fake_run(command, env, **options):
        seen.update(env)
        return subprocess.CompletedProcess(command, 0, stdout=b"")

    monkeypatch.setattr(subprocess, "run", fake_run)
    examination.run_examiner("list", "x", "x")
    assert seen.keys() == {"TZ", "SYSTEMROOT"}


def test_search_finds_words_in_a_deleted_file(team, stick):
    answer = Browser(team.hina).send("POST", f"files/{stick.pk}/search", {"words": "OLD Bridge"})
    assert [one["path"] for one in answer.json()] == ["/meeting plan.txt"]
    assert "Meet at the old bridge" in answer.json()[0]["text"]


def test_search_needs_three_letters(team, stick):
    answer = Browser(team.ali).send("POST", f"files/{stick.pk}/search", {"words": "ab"})
    assert answer.status_code == 400


@pytest.mark.django_db
def test_search_finds_words_in_a_deleted_file(team, stick):
    def find(words):
        return Browser(team.hina).send("POST", f"files/{stick.pk}/search", {"words": words})

    assert [one["path"] for one in find("old BRIDGE").json()] == ["/meeting plan.txt"]
    assert find("no such words").json() == []
    assert find("ab").status_code == 400
