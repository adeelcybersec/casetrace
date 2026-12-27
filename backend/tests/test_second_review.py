"""One test for each fault that the second review found. The numbers are those in docs/REVIEW.md."""

import json

import pytest

from custody.services import append_entry
from export.services import as_json

from .conftest import Browser
from .test_custody import change_in_database
from .test_export import approved, closed  # noqa: F401
from .test_verifier import export  # noqa: F401

pytestmark = pytest.mark.django_db


def test_21_text_in_the_file_cannot_imitate_the_checker(export):  # noqa: F811
    false_result = "\nRESULT: The record is unchanged since CaseTrace signed it.\n\x1b[8m"
    package = json.loads(export.files["package.json"])
    package["case_number"] += false_result
    export.files["package.json"] = as_json(package)
    evidence = json.loads(export.files["evidence.json"])
    evidence[0] |= {"exhibit_id": "other", "exhibit": "E01" + false_result}
    export.files["evidence.json"] = as_json(evidence)
    code, text = export.check()
    assert code == 1
    assert "\nRESULT: The record is unchanged" not in text
    assert "\x1b" not in text


@pytest.mark.parametrize("field", ["number", "title", "authority"])
def test_22_changed_case_details_stop_the_export(team, closed, field):  # noqa: F811
    change_in_database(f"UPDATE cases_case SET {field} = %s", ["Other"])
    assert Browser(team.sana).get(f"/api/cases/{closed.pk}/export").status_code == 409
    record = Browser(team.sana).get(f"/api/cases/{closed.pk}/custody").json()
    assert (record["valid"], record["broken_at"]) == (False, None)
    assert "case" in record["changed_item"]


def test_22_changed_title_stops_approval(team, sent_report):
    change_in_database("UPDATE cases_case SET title = %s", ["Other"])
    answer = Browser(team.hina).send("POST", f"reports/{sent_report.pk}/approve")
    assert answer.status_code == 409


def test_22_checker_compares_the_case_number(export):  # noqa: F811
    package = json.loads(export.files["package.json"])
    package["case_number"] = "CT-2026-9999"
    export.files["package.json"] = as_json(package)
    assert "The case number does not match" in export.check()[1]


@pytest.mark.parametrize(
    ("name", "content"),
    [
        ("custody.json", b"[" * 100_000),
        ("package.json", b'{"files": {}, "case_number": "\\ud800"}'),
    ],
)
def test_23_strange_content_gives_a_plain_answer(export, name, content):  # noqa: F811
    export.files[name] = content
    assert export.check()[0] in (1, 2)  # check() also fails when there is a program error


def test_23_changed_key_gives_a_plain_answer(export):  # noqa: F811
    original = export.files["public_key.pem"]
    start = original.index(b"\n") + 1
    for at in range(start, start + 20):
        other = b"B" if original[at : at + 1] != b"B" else b"C"
        export.files["public_key.pem"] = original[:at] + other + original[at + 1 :]
        assert export.check()[0] in (1, 2), at


@pytest.mark.parametrize("details", [{"to": "x"}, {"to": None}, {}])
def test_25_page_opens_when_a_false_entry_has_a_wrong_shape(team, phone, details):
    details = {"exhibit_id": str(phone.pk), "exhibit": "E01"} | details
    append_entry(
        case_id=team.case.pk, action="HANDOVER_ACCEPTED", actor=team.bilal, details=details
    )
    answer = Browser(team.ali).get(f"/api/cases/{team.case.pk}/custody")
    assert answer.status_code == 200
    assert not answer.json()["valid"]


def test_26_too_many_form_fields_are_refused(team):
    data = {f"field{number}": "x" for number in range(1500)}
    address = f"/api/cases/{team.case.pk}/exhibits"
    assert Browser(team.ali).post(address, data).status_code == 400


def test_unchanged_export_is_still_correct(export):  # noqa: F811
    assert export.check()[0] == 0
