"""Check a file before there is a case. Nothing is saved, so the result is not evidence."""

import json
import tempfile
from pathlib import Path

from django.conf import settings
from rest_framework.exceptions import NotFound

from .examination import copy_with_hash, free_place, run_examiner, summary_of
from .services import check_size

SAMPLES = settings.BASE_DIR / "tests" / "samples"
SAMPLE_NAMES = ("laptop.dd", "phishing.eml", "new-user.evtx", "History")


def check_upload(upload) -> dict:
    """Examine an uploaded file with the same tools as evidence, and forget it afterwards."""
    check_size(upload, settings.MAX_FILE_BYTES, "file")
    with free_place(), tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        path = Path(folder) / "evidence"
        sha256 = copy_with_hash(upload, path)
        result = json.loads(run_examiner("list", str(path), upload.name))
    return {"name": upload.name, "sha256": sha256, "result": result, "summary": summary_of(result)}


def sample_path(name: str) -> Path:
    """Only the names in our list are allowed, so nobody can ask for another file."""
    if name not in SAMPLE_NAMES:
        raise NotFound("This page does not exist.")
    return SAMPLES / name
