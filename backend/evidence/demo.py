"""Make two invented cases that show every kind of finding, and the link between the cases."""

import io

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from cases.models import Case
from cases.services import open_case

from .examination import examine_file
from .services import add_file, register_exhibit

SAMPLES = settings.BASE_DIR / "tests" / "samples"
DEMO = [
    ("Demo: attack on an office laptop", "Laptop (invented)", ("laptop.dd", "usb-stick.dd")),
    ("Demo: false email from a bank", "Mailbox (invented)", ("phishing.eml",)),
]


def picture() -> SimpleUploadedFile:
    file = io.BytesIO()
    Image.new("RGB", (640, 480), "#5B7C85").save(file, "PNG")
    return SimpleUploadedFile("item.png", file.getvalue())


def make_demo(lead, *, investigator) -> Case:
    """Return the first case. Everything goes through the same rules as real evidence."""
    cases = []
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
            upload = SimpleUploadedFile(name, (SAMPLES / name).read_bytes())
            examine_file(add_file(exhibit, lead, upload), lead)
        cases.append(case)
    return cases[0]
