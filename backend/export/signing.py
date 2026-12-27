"""The Ed25519 key that signs checkpoints and exports. It is a file outside the database."""

import hashlib
import os
from functools import cache
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from django.conf import settings

from config.errors import Conflict

PEM = serialization.Encoding.PEM
FINGERPRINT_LENGTH = 32


def make_key_file(path: Path) -> None:
    """Make a new key. An existing key is never replaced, because old signatures need it."""
    key = Ed25519PrivateKey.generate().private_bytes(
        PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()
    )
    # From its first moment, only the owner may read the file. O_EXCL refuses an existing one.
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as file:
        file.write(key)


@cache
def load_key(path: str) -> Ed25519PrivateKey:
    return serialization.load_pem_private_key(Path(path).read_bytes(), password=None)


def private_key() -> Ed25519PrivateKey:
    if not Path(settings.SIGNING_KEY_FILE).exists():
        raise Conflict("The server has no signing key yet. Ask the administrator to make one.")
    return load_key(str(settings.SIGNING_KEY_FILE))


def sign(content: bytes) -> bytes:
    return private_key().sign(content)


def is_signed(content: bytes, signature: str) -> bool:
    try:
        private_key().public_key().verify(bytes.fromhex(signature), content)
    except (InvalidSignature, ValueError):  # ValueError: the text is not hexadecimal
        return False
    return True


def public_key_pem() -> bytes:
    key = private_key().public_key()
    return key.public_bytes(PEM, serialization.PublicFormat.SubjectPublicKeyInfo)


def fingerprint() -> str:
    """A short form of the public key that a person can read aloud on the phone."""
    der = (serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    digest = hashlib.sha256(private_key().public_key().public_bytes(*der)).hexdigest().upper()
    short = digest[:FINGERPRINT_LENGTH]
    return " ".join(short[at : at + 4] for at in range(0, FINGERPRINT_LENGTH, 4))
