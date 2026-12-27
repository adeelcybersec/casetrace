"""Where files are kept: a private Cloudflare R2 bucket, or a local folder when R2 is not set up.

Object names hold only IDs. Every download needs a link that lasts 60 seconds.
"""

import hashlib
from functools import cache
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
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


@cache
def bucket():
    options = Config(
        signature_version="s3v4",
        request_checksum_calculation="when_required",
        response_checksum_validation="when_required",
    )
    return boto3.client(
        "s3",
        endpoint_url=settings.R2_ENDPOINT or None,
        aws_access_key_id=settings.R2_ACCESS_KEY_ID,
        aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
        region_name="auto" if settings.R2_ENDPOINT else "us-east-1",
        config=options,
    )


def uses_r2() -> bool:
    return settings.STORAGE_BACKEND == "r2"


def local_path(key: str) -> Path:
    return Path(settings.MEDIA_ROOT) / key


def save(key: str, file) -> None:
    file.seek(0)
    if uses_r2():
        bucket().upload_fileobj(file, settings.R2_BUCKET, key)
        return
    path = local_path(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as copy:
        while piece := file.read(PIECE_BYTES):
            copy.write(piece)


def open_file(key: str):
    """Open a stored file for reading. A missing file raises FileNotFoundError."""
    if not uses_r2():
        return local_path(key).open("rb")
    try:
        return bucket().get_object(Bucket=settings.R2_BUCKET, Key=key)["Body"]
    except ClientError as error:
        if error.response["Error"]["Code"] in ("NoSuchKey", "404"):
            raise FileNotFoundError(key) from error
        raise


def stored_hash(key: str) -> str:
    with open_file(key) as file:
        return hash_of(file)


def remove(key: str) -> None:
    """Used only when saving a new file failed. Saved evidence is never removed."""
    if uses_r2():
        bucket().delete_object(Bucket=settings.R2_BUCKET, Key=key)
    else:
        local_path(key).unlink(missing_ok=True)


def make_link(case_id, key: str, name: str) -> str:
    """Return a link that stops working after 60 seconds."""
    if not uses_r2():
        token = signing.dumps({"case": case_id, "key": key, "name": name}, salt=LINK_PURPOSE)
        return f"/api/local-files/{token}"
    # "attachment" makes the browser save the file. It never runs it.
    values = {
        "Bucket": settings.R2_BUCKET,
        "Key": key,
        "ResponseContentDisposition": "attachment",
        "ResponseContentType": "application/octet-stream",
    }
    return bucket().generate_presigned_url("get_object", Params=values, ExpiresIn=LINK_SECONDS)


def read_link(token: str) -> dict | None:
    """Return what a local link points to, or None when it is too old or was changed."""
    try:
        return signing.loads(token, salt=LINK_PURPOSE, max_age=LINK_SECONDS)
    except signing.BadSignature:
        return None
