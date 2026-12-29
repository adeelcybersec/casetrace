"""Where files are kept: one folder on the server's disk.

File names there hold only IDs. Every download needs a link that lasts 60 seconds.
"""

import hashlib
from pathlib import Path

from django.conf import settings
from django.core import signing

LINK_SECONDS = 60
PIECE_BYTES = 1024 * 1024
LINK_PURPOSE = "file-link"


def object_key(case_id, file_id) -> str:
    return f"cases/{case_id}/{file_id}"


def hash_of(file) -> str:
    """Calculate the SHA-256 in small pieces, so that a large file never fills the memory."""
    digest = hashlib.sha256()
    while piece := file.read(PIECE_BYTES):
        digest.update(piece)
    return digest.hexdigest()


def local_path(key: str) -> Path:
    return Path(settings.MEDIA_ROOT) / key


def save(key: str, file) -> None:
    file.seek(0)
    path = local_path(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as copy:
        while piece := file.read(PIECE_BYTES):
            copy.write(piece)


def open_file(key: str):
    """Open a stored file for reading. A missing file raises FileNotFoundError."""
    return local_path(key).open("rb")


def stored_hash(key: str) -> str:
    with open_file(key) as file:
        return hash_of(file)


def remove(key: str) -> None:
    """Used only when saving a new file failed. Saved evidence is never removed."""
    local_path(key).unlink(missing_ok=True)


def make_link(case_id, key: str, name: str) -> str:
    """Return a link that stops working after 60 seconds."""
    token = signing.dumps({"case": case_id, "key": key, "name": name}, salt=LINK_PURPOSE)
    return f"/api/local-files/{token}"


def read_link(token: str) -> dict | None:
    """Return what a local link points to, or None when it is too old or was changed."""
    try:
        return signing.loads(token, salt=LINK_PURPOSE, max_age=LINK_SECONDS)
    except signing.BadSignature:
        return None
