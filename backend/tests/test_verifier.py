"""Attack tests: every change to an exported file must be found by the checker."""

import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from export import signing
from export.services import as_json, build_export, make_package

from .test_export import approved, change_entry, closed, rebuild_chain  # noqa: F401

pytestmark = pytest.mark.django_db
CHECKER = Path(__file__).resolve().parents[2] / "verifier" / "verify.py"


class Export:
    """An exported ZIP that a test can change and then check."""

    def __init__(self, content: bytes, folder: Path):
        self.path = folder / "case.zip"
        self.path.write_bytes(content)
        with zipfile.ZipFile(self.path) as archive:
            self.files = {name: archive.read(name) for name in archive.namelist()}

    def change_entries(self, change) -> None:
        entries = json.loads(self.files["custody.json"])
        change(entries)
        self.files["custody.json"] = as_json(entries)

    def check(self, *options) -> tuple[int, str]:
        with zipfile.ZipFile(self.path, "w") as archive:
            for name, content in self.files.items():
                archive.writestr(name, content)
        command = [sys.executable, str(CHECKER), str(self.path), *options]
        done = subprocess.run(command, capture_output=True, text=True)
        assert "Traceback" not in done.stderr
        return done.returncode, done.stdout

    def sign_again(self, key: Ed25519PrivateKey) -> None:
        """Act as someone who replaces the key and signs the changed files."""
        package = json.loads(self.files["package.json"])
        self.files["public_key.pem"] = key.public_key().public_bytes(
            signing.PEM, signing.serialization.PublicFormat.SubjectPublicKeyInfo
        )
        for name in package["files"]:
            package["files"][name] = signing.hashlib.sha256(self.files[name]).hexdigest()
        self.files["package.json"] = as_json(package)
        self.files["package.sig"] = key.sign(self.files["package.json"])


@pytest.fixture
def export(closed, tmp_path):  # noqa: F811
    return Export(build_export(closed.pk), tmp_path)


def test_unchanged_file_is_accepted(export):
    code, text = export.check("--fingerprint", signing.fingerprint())
    assert code == 0, text
    assert "The record is unchanged" in text
    assert "It does not show that the record is true" in text
    assert "WARNING" not in text


def test_missing_fingerprint_gives_warning(export):
    code, text = export.check()
    assert code == 0
    assert "the key itself was not checked" in text


def test_edited_entry_is_found(export):
    export.change_entries(lambda all: all[1]["details"].update(seal_number="S-1043"))
    code, text = export.check()
    assert code == 1
    assert "Entry 2 is wrong" in text
    assert "custody.json was changed" in text


def test_edited_entry_with_new_hash_is_found_at_the_next(export):
    def change(entries):
        entries[1]["details"]["seal_number"] = "S-1043"
        payload = {name: value for name, value in entries[1].items() if name != "entry_hash"}
        entries[1]["entry_hash"] = signing.hashlib.sha256(
            json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        ).hexdigest()

    export.change_entries(change)
    assert "Entry 3 is wrong: it does not fit the entry before it" in export.check()[1]


def test_deleted_entry_is_found(export):
    export.change_entries(lambda all: all.pop(2))
    assert "Entry 3 is wrong" in export.check()[1]


def test_added_entry_is_found(export):
    export.change_entries(lambda all: all.append(all[-1] | {"sequence": len(all) + 1}))
    assert "Entry 7 is wrong" in export.check()[1]


def test_reordered_entries_are_found(export):
    export.change_entries(lambda all: all.insert(1, all.pop(2)))
    assert "Entry 2 is wrong" in export.check()[1]


def test_removed_last_entry_is_found(export):
    export.change_entries(lambda all: all.pop())
    assert "Entry 6 was removed" in export.check()[1]


def test_changed_report_is_found(export):
    export.files["report.pdf"] += b" "
    text = export.check()[1]
    assert "report.pdf was changed" in text
    assert "report.pdf is not the report that entry 4 approved" in text


@pytest.mark.parametrize(
    ("change", "sentence"),
    [
        (lambda all: all[0].update(outcome_note="a shop"), "E01: 'outcome_note' does not match"),
        (lambda all: all[0]["holder"].update(id="x"), "E01: 'holder' does not match"),
        (lambda all: all[0]["files"][0].update(sha256="0" * 64), "E01: 'files' does not match"),
        (lambda all: all[0]["files"].pop(), "E01: 'files' does not match"),
        (lambda all: all[0].update(extra="note"), "E01: 'extra' does not match"),
        (lambda all: all.pop(), "E01 is missing from the evidence list"),
        (lambda all: all.append(all[0] | {"exhibit_id": "x", "exhibit": "E02"}), "E02 is in the"),
    ],
)
def test_changed_evidence_list_is_found(export, change, sentence):
    evidence = json.loads(export.files["evidence.json"])
    change(evidence)
    export.files["evidence.json"] = as_json(evidence)
    export.sign_again(signing.private_key())  # even the real key does not hide it
    code, text = export.check()
    assert code == 1
    assert sentence in text


def test_replaced_key_is_found(export):
    export.change_entries(lambda all: None)
    export.sign_again(Ed25519PrivateKey.generate())
    code, text = export.check("--fingerprint", signing.fingerprint())
    assert code == 1
    assert "The key does not match the fingerprint" in text
    # The old checkpoints were signed with the real key, so they no longer fit either.
    assert "false signature" in text


def test_rebuilt_chain_is_found(closed, tmp_path):  # noqa: F811
    """Someone edits the database and rebuilds every hash. The server then signs the result."""
    change_entry(2)
    rebuild_chain(closed.pk)
    code, text = Export(make_package(closed), tmp_path).check()
    assert code == 1
    assert "The record up to entry 4 was rebuilt after it was signed" in text


def test_removed_checkpoint_is_found(export):
    export.files["checkpoints.json"] = as_json([])
    assert "Entry 4 has no signed checkpoint" in export.check()[1]


def test_extra_file_is_found(export):
    export.files["readme.txt"] = b"Trust me"
    assert "readme.txt does not belong" in export.check()[1]


@pytest.mark.parametrize("name", ["package.json", "custody.json", "public_key.pem"])
@pytest.mark.parametrize("content", [None, b"", b"[1]", b"{}"])
def test_broken_file_gives_a_plain_answer(export, name, content):
    export.files.pop(name) if content is None else export.files.update({name: content})
    code, text = export.check()
    assert code in (1, 2)
    assert "STOPPED" in text or "WRONG" in text


def test_any_changed_letter_names_the_entry(export):
    """The professor may change any letter in entry 4. A few of them, from start to end."""
    original = export.files["custody.json"].decode()
    start = original.index('"sequence": 4')
    end = original.index('"sequence": 5')
    letters = [at for at in range(start + 13, end) if original[at].isalpha()][::60]
    for at in letters:
        other = "x" if original[at] != "x" else "y"
        export.files["custody.json"] = (original[:at] + other + original[at + 1 :]).encode()
        code, text = export.check()
        assert code == 1, original[at - 20 : at + 20]
        assert "Entry 4" in text or "Entry 5" in text or "chain found a part" in text


def test_file_that_is_not_a_zip_gives_a_plain_answer(tmp_path):
    (tmp_path / "case.zip").write_bytes(b"hello")
    command = [sys.executable, str(CHECKER), str(tmp_path / "case.zip")]
    done = subprocess.run(command, capture_output=True, text=True)
    assert (done.returncode, done.stderr) == (2, "")
    assert "cannot be opened as a ZIP" in done.stdout
