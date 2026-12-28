"""Make two invented cases that show many kinds of findings, and a link between the cases."""

import io

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from cases.models import Case
from cases.services import open_case
from config.errors import Conflict, SaveFailed

from .examination import examine_file
from .quick_check import SAMPLES
from .services import add_file, register_exhibit

DEMO = [
    ("Demo: attack on an office laptop", "Laptop (invented)", ("laptop.dd", "usb-stick.dd")),
    ("Demo: false email from a bank", "Mailbox (invented)", ("phishing.eml",)),
]


def picture() -> SimpleUploadedFile:
    file = io.BytesIO()
    Image.new("RGB", (640, 480), "#5B7C85").save(file, "PNG")
    return SimpleUploadedFile("item.png", file.getvalue())


def add_and_examine(exhibit, lead, name: str) -> bool:
    """Cases cannot be deleted, so a busy examiner must not leave half of a demo behind."""
    file = add_file(exhibit, lead, SimpleUploadedFile(name, (SAMPLES / name).read_bytes()))
    try:
        examine_file(file, lead)
    except (Conflict, SaveFailed):
        return False  # the file is stored, and a person can examine it later
    return True


def make_demo(lead, *, investigator) -> tuple[Case, bool]:
    """Return the first case, and whether every file was examined. The usual rules apply."""
    cases, examined = [], []
    for title, item, names in DEMO:
        case = open_case(
            lead,
            title=title,
            authority="Invented for a demonstration",
            investigators=[investigator],
            reviewers=[],
        )
        exhibit = register_exhibit(
            case.pk,
            lead,
            photo=picture(),
            kind="Other",
            make_model=item,
            serial_number="DEMO",
            received_from="Nobody, this is a demonstration",
            condition="Good",
            seal_number="DEMO",
            storage_place="None",
        )
        for name in names:
            examined.append(add_and_examine(exhibit, lead, name))
        cases.append(case)
    return cases[0], all(examined)
