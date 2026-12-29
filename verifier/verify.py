"""Check a file exported by CaseTrace, on your own computer and without the internet.

    pip install cryptography
    python verify.py case.zip --fingerprint "9D60 7DC9 ..."

This program does not use CaseTrace, so you do not have to trust the team that sent the file.
It writes nothing. It ends with code 0 when nothing is wrong, 1 when something is, and 2 when
the file cannot be read at all.
"""

import argparse
import hashlib
import json
import sys
import zipfile
import zlib

from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

GENESIS = "0" * 64
FINGERPRINT_LENGTH = 32
MAX_FILE_BYTES = 200 * 1024 * 1024
SIGNED_FILES = {"custody.json", "evidence.json", "checkpoints.json", "report.pdf", "public_key.pem"}
ALL_FILES = SIGNED_FILES | {"package.json", "package.sig"}
ENTRY_PARTS = {
    "v",
    "case",
    "sequence",
    "action",
    "actor",
    "occurred_at",
    "details",
    "prev_hash",
    "entry_hash",
}
SIGNED_ACTIONS = ("REPORT_APPROVED", "CASE_CLOSED")


class Unreadable(Exception):
    """The file is not a CaseTrace export, so it cannot be checked at all."""


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def canonical(payload: dict) -> bytes:
    """Write a payload in exactly the way CaseTrace does before it calculates a hash."""
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return text.encode("utf-8")


def is_signed(key: Ed25519PublicKey, content: bytes, signature: bytes) -> bool:
    try:
        key.verify(signature, content)
    except InvalidSignature:
        return False
    return True


def read_zip(path: str) -> dict[str, bytes]:
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            if len(names) != len(set(names)):
                raise Unreadable("The ZIP holds two files with the same name.")
            if sum(one.file_size for one in archive.infolist()) > MAX_FILE_BYTES:
                raise Unreadable("The ZIP is too large to be a CaseTrace export.")
            return {name: archive.read(name) for name in names}
    except (OSError, zipfile.BadZipFile, zlib.error, EOFError, RuntimeError, ValueError) as error:
        raise Unreadable("This file is damaged, or it cannot be opened as a ZIP.") from error


def load_key(files: dict) -> Ed25519PublicKey:
    try:
        key = serialization.load_pem_public_key(files["public_key.pem"])
    except (ValueError, UnsupportedAlgorithm) as error:
        raise Unreadable("public_key.pem was changed: it cannot be read any more.") from error
    if not isinstance(key, Ed25519PublicKey):
        raise Unreadable("public_key.pem is not an Ed25519 key.")
    return key


def fingerprint_of(key: Ed25519PublicKey) -> str:
    der = key.public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo
    )
    return sha256(der)[:FINGERPRINT_LENGTH].upper()


def check_fingerprint(key: Ed25519PublicKey, given: str) -> list[str]:
    if "".join(given.split()).upper() == fingerprint_of(key):
        return []
    return ["The key does not match the fingerprint. Someone may have replaced the key."]


def check_files(files: dict, package: dict) -> list[str]:
    """Every file must be there, must be listed, and must have the listed hash."""
    problems = [f"{name} is missing." for name in sorted(ALL_FILES - files.keys())]
    problems += [
        f"{name} does not belong in this file." for name in sorted(files.keys() - ALL_FILES)
    ]
    for name in sorted(SIGNED_FILES & files.keys()):
        if package["files"].get(name) != sha256(files[name]):
            problems.append(f"{name} was changed after the export.")
    return problems


def check_chain(entries: list[dict]) -> list[str]:
    """Return a sentence about the first entry that does not fit, or nothing."""
    before = GENESIS
    for expected, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict) or entry.keys() != ENTRY_PARTS:
            return [f"Entry {expected} is wrong: the name of one of its parts was changed."]
        number = entry["sequence"]
        payload = {name: value for name, value in entry.items() if name != "entry_hash"}
        if number != expected:
            return [f"Entry {expected} is wrong: number {number} is in its place."]
        if entry["prev_hash"] != before:
            return [f"Entry {number} is wrong: it does not fit the entry before it."]
        if entry["entry_hash"] != sha256(canonical(payload)):
            return [f"Entry {number} is wrong: it was changed after it was written."]
        before = entry["entry_hash"]
    return []


def check_ending(entries: list[dict]) -> list[str]:
    """Only the entry that reopens a case may follow its closing, and an export ends closed."""
    for before, entry in zip(entries, entries[1:]):
        if before["action"] == "CASE_CLOSED" and entry["action"] != "CASE_REOPENED":
            return [f"Entry {entry['sequence']} was added after the case was closed."]
    if not entries or entries[-1]["action"] != "CASE_CLOSED":
        return ["The last entry does not close the case. Entries may be missing."]
    return []


def check_checkpoints(entries: list[dict], checkpoints: list[dict], key) -> list[str]:
    problems, hashes = [], {entry["sequence"]: entry["entry_hash"] for entry in entries}
    for one in checkpoints:
        count = one["entry_count"]
        payload = {name: value for name, value in one.items() if name != "signature"}
        if not is_signed(key, canonical(payload), bytes.fromhex(one["signature"])):
            problems.append(f"The checkpoint at entry {count} has a false signature.")
        elif count not in hashes:
            problems.append(f"Entry {count} was removed. A signed checkpoint proves it existed.")
        elif hashes[count] != one["last_hash"]:
            problems.append(f"The record up to entry {count} was rebuilt after it was signed.")
    signed = {one["entry_count"] for one in checkpoints}
    for entry in entries:
        if entry["action"] in SIGNED_ACTIONS and entry["sequence"] not in signed:
            problems.append(f"Entry {entry['sequence']} has no signed checkpoint.")
    return problems


def evidence_from_chain(entries: list[dict]) -> dict[str, dict]:
    """Build the evidence list again, using only the custody entries."""
    exhibits = {}
    for entry in entries:
        details = entry["details"]
        if "exhibit_id" not in details:
            continue
        empty = {"outcome": "", "outcome_note": "", "files": []}
        exhibit = exhibits.setdefault(details["exhibit_id"], empty)
        if entry["action"] == "EXHIBIT_REGISTERED":
            exhibit |= details
        elif entry["action"] == "FILE_ADDED":
            names = ("file_id", "file", "kind", "name", "size", "sha256")
            exhibit["files"].append({name: details[name] for name in names})
        elif entry["action"] == "HANDOVER_ACCEPTED":
            exhibit["holder"] = details["to"]
        elif entry["action"] == "OUTCOME_RECORDED":
            exhibit |= {"outcome": details["outcome"], "outcome_note": details["note"]}
    return exhibits


def check_evidence(entries: list[dict], evidence: list[dict]) -> list[str]:
    """Compare the evidence list with the chain, in both directions."""
    problems = []
    expected = evidence_from_chain(entries)
    listed = {one["exhibit_id"]: one for one in evidence}
    if len(listed) != len(evidence):
        problems.append("The evidence list names one item twice.")
    for exhibit_id in expected.keys() - listed.keys():
        problems.append(f"{expected[exhibit_id].get('exhibit')} is missing from the evidence list.")
    for exhibit_id, one in listed.items():
        real = expected.get(exhibit_id)
        if real is None:
            problems.append(
                f"{one['exhibit']} is in the evidence list but not in the custody record."
            )
            continue
        for name in sorted(real.keys() | one.keys()):
            # Only the holder's ID must fit. A person may have changed their name since then.
            pair = [side.get(name) for side in (real, one)]
            if name == "holder":
                pair = [side["id"] for side in pair]
            if pair[0] != pair[1]:
                problems.append(f"{real['exhibit']}: '{name}' does not match the custody record.")
    return problems


def check_case(entries: list[dict], package: dict) -> list[str]:
    if entries[0]["details"]["number"] == package["case_number"]:
        return []
    return ["The case number does not match the entry that opened the case."]


def check_report(entries: list[dict], pdf: bytes) -> list[str]:
    approved = [one for one in entries if one["action"] == "REPORT_APPROVED"]
    if not approved:
        return ["The custody record has no approved report."]
    if approved[-1]["details"]["sha256"] != sha256(pdf):
        return [f"report.pdf is not the report that entry {approved[-1]['sequence']} approved."]
    return []


def read_json(files: dict, name: str):
    try:
        data = json.loads(files[name])
    except json.JSONDecodeError as error:
        place = f"{name} was changed: it cannot be read after line {error.lineno}."
        raise Unreadable(place) from error
    except (ValueError, RecursionError) as error:
        raise Unreadable(f"{name} was changed: it cannot be read any more.") from error
    if not isinstance(data, dict if name == "package.json" else list):
        raise Unreadable(f"{name} was changed: it has a wrong shape.")
    return data


def problems_of(check, *values) -> list[str]:
    """Run one check. A part with a wrong shape is a problem too, and must not stop the others."""
    try:
        return check(*values)
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        name = check.__name__.removeprefix("check_")
        return [f"The check of the {name} found a part that CaseTrace would never write."]


def check_signature(key: Ed25519PublicKey, files: dict) -> list[str]:
    signed = is_signed(key, files["package.json"], files["package.sig"])
    return [] if signed else ["The signature is wrong."]


def check_export(files: dict, fingerprint: str | None) -> tuple[list[str], list[str]]:
    """Return what is right and what is wrong. It goes on after a failure, to name the entry."""
    missing = sorted(ALL_FILES - files.keys())
    if missing:
        raise Unreadable("This is not a complete export. Missing: " + ", ".join(missing) + ".")
    key = load_key(files)
    names = ("package", "custody", "evidence", "checkpoints")
    package, entries, evidence, checkpoints = (read_json(files, f"{name}.json") for name in names)
    steps = [
        ("The signature is correct.", check_signature, key, files),
        ("Every file is the one that was signed.", check_files, files, package),
        (f"All {len(entries)} custody entries fit together.", check_chain, entries),
        ("The record ends with the closing of the case.", check_ending, entries),
        ("Every signed checkpoint fits.", check_checkpoints, entries, checkpoints, key),
        ("The evidence list matches the custody record.", check_evidence, entries, evidence),
        ("The case number matches the custody record.", check_case, entries, package),
        ("The report is the approved one.", check_report, entries, files["report.pdf"]),
    ]
    if fingerprint is not None:
        steps.insert(0, ("The key matches the fingerprint.", check_fingerprint, key, fingerprint))
    right, wrong = [], []
    for sentence, check, *values in steps:
        problems = problems_of(check, *values)
        wrong += problems
        if not problems:
            right.append(sentence)
    return right, wrong


def plain(text) -> str:
    """Text from the file could hold new lines or terminal codes that imitate our own output."""
    return ascii(str(text))[1:-1]


def print_case(files: dict) -> None:
    """A real export of another case would pass every check, so the reader must compare these."""
    if check_signature(load_key(files), files):
        return  # nobody signed these words, so they mean nothing
    package = read_json(files, "package.json")
    print("Case:       ", plain(package.get("case_number")))
    print("Exported at:", plain(package.get("exported_at")))
    print("Is this the case, and the export, that you were promised?")
    print()


def print_result(right: list[str], wrong: list[str], fingerprint: str | None) -> None:
    for sentence in right:
        print("OK     ", plain(sentence))
    for sentence in wrong:
        print("WRONG  ", plain(sentence))
    if fingerprint is None:
        print("WARNING No fingerprint was given, so the key itself was not checked.")
        print("        Someone could have replaced both the record and the key.")
        print("        Ask the case manager for the fingerprint, for example by phone.")
    print()
    if wrong:
        print("RESULT: Do not rely on this file. It was changed.")
    else:
        print("RESULT: The record is unchanged since CaseTrace signed it.")
    print("This shows only whether the record changed. It does not show that the record is true.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a file exported by CaseTrace.")
    parser.add_argument("file", help="the ZIP file")
    parser.add_argument("--fingerprint", help="the key fingerprint that the case manager gave you")
    options = parser.parse_args()
    try:
        files = read_zip(options.file)
        right, wrong = check_export(files, options.fingerprint)
        print_case(files)
    except Unreadable as error:
        print("STOPPED", plain(error))
        return 2
    print_result(right, wrong, options.fingerprint)
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
