"""Third review: a suspect may build files that attack or mislead the examiner."""

import base64
import gzip
import io
import sqlite3
import struct
import sys
import time
import zipfile
import zlib
from pathlib import Path

import pytest
from django.db import connections

from evidence import examination
from evidence.examination import EXAMINER
from evidence.models import Examination
from evidence.services import add_file

from .conftest import Browser, upload

sys.path.append(str(EXAMINER.parent))
import examine  # noqa: E402
import read_browser  # noqa: E402
import read_email  # noqa: E402
import read_events  # noqa: E402
import run_tools  # noqa: E402

SAMPLES = Path(__file__).parent / "samples"
USB = (SAMPLES / "usb-stick.dd").read_bytes()


@pytest.fixture(autouse=True)
def new_start(monkeypatch):
    """The examiner is a new program each time, but here it stays loaded for all tests."""
    monkeypatch.setattr(run_tools, "STARTED", time.monotonic())


def files_of(tmp_path, content: bytes) -> dict:
    path = tmp_path / "disk"
    path.write_bytes(content)
    result = examine.examine(str(path), "disk.dd")
    assert result["disk_image"]
    return result


def paths_of(result: dict) -> list[str]:
    return [one["path"] for one in result["files"]]


def damaged_zip() -> bytes:
    file = io.BytesIO()
    with zipfile.ZipFile(file, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", "<Types/>" * 50)
        archive.writestr("word/document.xml", "<w/>" * 50)
    content = bytearray(file.getvalue())
    content[49] ^= 0xFF  # the first packed byte
    return bytes(content)


def huge_png() -> bytes:
    size = struct.pack(">IIBBBBB", 20000, 10000, 8, 2, 0, 0, 0)
    parts = [(b"IHDR", size), (b"IEND", b"")]
    packed = (
        struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
        for name, data in parts
    )
    return b"\x89PNG\r\n\x1a\n" + b"".join(packed)


@pytest.mark.parametrize("name, content", [("a.docx", damaged_zip()), ("a.png", huge_png())])
def test_one_strange_file_gives_a_result(name, content):
    details = examine.content_details(content, name)
    assert details["sha256"] and details["kind"]


def test_any_error_in_one_file_does_not_stop_the_others(tmp_path, monkeypatch):
    real = examine.content_details

    def sometimes_fails(content, name):
        if name == "holiday.jpg":
            raise RuntimeError("strange")
        return real(content, name)

    monkeypatch.setattr(examine, "content_details", sometimes_fails)
    notes = [one["note"] for one in files_of(tmp_path, USB)["files"]]
    assert sorted(notes) == ["", "", "", "", examine.UNREADABLE]


def test_files_without_time_left_are_still_listed(tmp_path, monkeypatch):
    monkeypatch.setattr(run_tools, "STARTED", time.monotonic() - 1000)
    assert {one["note"] for one in files_of(tmp_path, USB)["files"]} == {examine.NO_TIME}


@pytest.mark.django_db
def test_file_with_a_name_of_dots_is_recovered(team, phone):
    file = add_file(phone, team.ali, upload(USB, "usb-stick.dd"))
    browser = Browser(team.ali)
    browser.send("POST", f"files/{file.pk}/examination")
    saved = Examination.objects.get()
    saved.result["files"][0]["path"] = "/.. "
    saved.save()
    answer = browser.send("POST", f"files/{file.pk}/recoveries", {"number": 0})
    assert (answer.status_code, answer.json()["name"]) == (201, "recovered-file")


def test_impossible_disk_time_is_empty():
    assert examine.time_text(2**60) == ""


def test_folder_with_a_dollar_is_not_left_out(tmp_path):
    result = files_of(
        tmp_path, USB.replace("Photo".encode("utf-16-le"), "$hoto".encode("utf-16-le"))
    )
    assert "/$hotos/holiday.jpg" in paths_of(result)


def test_folder_named_dots_and_a_space_is_not_left_out():
    class Name:
        name, flags = b".. ", 0

    class Meta:
        size, addr, flags, type = 1, 5, 0, examine.pytsk3.TSK_FS_META_TYPE_REG

    class System:
        ftype = examine.pytsk3.TSK_FS_TYPE_FAT12

    class Info:
        name, meta, fs_info = Name, Meta, System

    class Entry:
        info = Info

    assert [path for path, *_ in examine.walk([Entry], "/", set(), [])] == ["/.. "]


def test_files_of_ntfs_itself_are_hidden_but_not_others(tmp_path):
    content = gzip.decompress((SAMPLES / "windows.dd.gz").read_bytes())
    assert paths_of(files_of(tmp_path, content)) == ["/$note.txt"]


def test_deleted_name_does_not_show_the_content_of_another_file(tmp_path):
    result = files_of(tmp_path, (SAMPLES / "linux.dd").read_bytes())
    old = next(one for one in result["files"] if one["path"] == "/old.txt")
    assert (old["deleted"], old["sha256"], old["note"]) == (True, "", examine.USED_AGAIN)
    assert "/new.txt" in paths_of(result)


def test_unreadable_folder_is_counted():
    def fail():
        raise OSError

    lost = []
    assert examine.entries_of(fail, "/Photos/", lost) == []
    assert lost == ["/Photos/"]


@pytest.mark.parametrize("text", ["late+00:00", "", "2026-11-28T09:00:00", "2026-11-28+00:00"])
def test_false_time_does_not_leave_the_examiner(text):
    event = {"time": text, "text": "x"}
    report = {"title": "x", "facts": [], "events": [event], "alerts": []}
    assert examine.cleaned(report)["events"][0]["time"] == ""


@pytest.mark.django_db
def test_saved_false_time_does_not_break_the_timeline(team, phone):
    file = add_file(phone, team.ali, upload(USB, "usb-stick.dd"))
    assert Browser(team.ali).send("POST", f"files/{file.pk}/examination").status_code == 201
    saved = Examination.objects.get()
    saved.result["files"][0]["modified"] = "late+00:00"
    saved.save()
    assert Browser(team.ali).get(f"/api/cases/{team.case.pk}/timeline").status_code == 200


@pytest.mark.parametrize("words", ["سلام", "привет", "MÜLLER", "müller"])
@pytest.mark.parametrize("encoding", ["utf-8", "utf-16-le"])
@pytest.mark.parametrize("before", ["", "a", "a" * 200])
def test_words_of_other_languages_are_found(words, encoding, before):
    text = f"{before} سلام привет MÜLLER end"
    assert "end" in examine.text_near(text.encode(encoding), words)


def test_words_with_signs_are_not_a_pattern():
    assert examine.text_near(b"price 100", "1.0") is None


def test_one_damaged_event_does_not_hide_the_others(monkeypatch):
    class Parser:
        def __init__(self, file):
            self.lines = iter(["good", RuntimeError(), "good"])

        def records_json(self):
            return self

        def __next__(self):
            line = next(self.lines)
            if line == "good":
                return {"data": '{"Event": {"System": {"EventID": 1102}}}'}
            raise line

    monkeypatch.setattr(read_events, "PyEvtxParser", Parser)
    report = read_events.read(b"")
    assert ["Damaged events", "1"] in report["facts"]
    assert ["Events", "2"] in report["facts"] and report["alerts"]


def database(*commands: str) -> bytes:
    file = sqlite3.connect(":memory:")
    for command in commands:
        file.execute(command)
    file.commit()
    return file.serialize()


URLS = "CREATE TABLE urls (id, url, title, last_visit_time)"
VISITS = "CREATE TABLE visits (url, visit_time)"


def test_one_strange_address_does_not_hide_the_history():
    content = database(
        URLS,
        VISITS,
        "INSERT INTO urls VALUES (1, 'http://[bad', 'x', 1), (2, 'https://good.example', 'y', 1)",
        "INSERT INTO visits VALUES (1, 13000000000000000), (2, 13000000000000000)",
    )
    assert len(read_browser.read(content)["events"]) == 2


ENDLESS = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n) SELECT i"


def test_view_is_not_taken_for_a_history():
    view = f"CREATE VIEW visits AS {ENDLESS} AS url, i AS visit_time FROM n"
    assert read_browser.read(database(URLS, view)) is None


def test_endless_query_is_stopped(monkeypatch):
    monkeypatch.setattr(read_browser, "SECONDS", 0.2)
    downloads = f"CREATE VIEW downloads AS {ENDLESS} AS start_time, i AS target_path, i AS tab_url "
    content = database(URLS, VISITS, downloads + "FROM n")
    start = time.monotonic()
    assert examine.report_of(content, "SQLite database", "History")["title"] == "Damaged file"
    assert time.monotonic() - start < 5


def coded(text: str) -> str:
    return f"=?utf-8?B?{base64.b64encode(text.encode()).decode()}?="


def test_coded_headers_are_read_like_a_person_reads_them():
    mail = f"""From: {coded("support@bank.com")} <a@other.com>
Subject: {coded("Ihre Rechnung für Müller")}
MIME-Version: 1.0
Content-Type: application/octet-stream
Content-Disposition: attachment; filename="{coded("invoice.js")}"

x
"""
    report = read_email.read(mail.encode())
    alerts = [text for text, _ in report["alerts"]]
    assert "The name shows bank.com, but the sender is other.com" in alerts
    assert "The attachment invoice.js can run as a program" in alerts
    assert ["Subject", "Ihre Rechnung für Müller"] in report["facts"]


def test_unknown_coding_is_shown_as_it_is():
    assert read_email.plain("=?no-such-code?B?YQ==?=") == "=?no-such-code?B?YQ==?="


def test_too_many_events_are_left_out(tmp_path, monkeypatch):
    monkeypatch.setattr(examine, "MAX_EVENTS", 3)
    result = files_of(tmp_path, (SAMPLES / "laptop.dd").read_bytes())
    history = next(one for one in result["files"] if one["path"] == "/Browser/History")
    assert history["report"]["events"] == []
    assert history["report"]["facts"][-1][0] == "Left out"


@pytest.mark.django_db(transaction=True)
def test_only_two_examinations_run_at_the_same_time(team, phone):
    file = add_file(phone, team.ali, upload(USB, "usb-stick.dd"))
    other = connections["default"].copy()  # another visitor has another connection
    try:
        with other.cursor() as cursor:
            for place in examination.PLACES:
                cursor.execute(
                    "SELECT pg_try_advisory_lock(%s, %s)", [examination.LOCK_GROUP, place]
                )
        answer = Browser(team.ali).send("POST", f"files/{file.pk}/examination")
        assert answer.status_code == 409 and "Try again" in answer.json()["message"]
    finally:
        other.close()
    time.sleep(0.2)
    assert Browser(team.ali).send("POST", f"files/{file.pk}/examination").status_code == 201


def test_stopped_examiner_leaves_no_file(tmp_path, monkeypatch):
    seen = []
    real = examination.stop
    monkeypatch.setattr(examination, "SECONDS", 0.01)
    monkeypatch.setattr(examination, "stop", lambda one: (real(one), seen.append(one.poll())))
    path = tmp_path / "evidence"
    path.write_bytes(USB)
    with pytest.raises(examination.Conflict):
        examination.run_examiner("list", str(path), "x")
    assert seen[0] is not None
