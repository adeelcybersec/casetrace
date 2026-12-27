"""Examine one evidence file. This runs as a separate program, never inside the server.

    python -I examine.py list <file> <name>              prints the result as JSON
    python -I examine.py search <file> <name> <words>    prints the files that hold the words
    python -I examine.py extract <file> <start> <inode>  prints the content of one file inside

An evidence file comes from a suspect, so it may be made to attack the program that reads it.
This program is given no password, no signing key and no other secret of the server.
"""

import hashlib
import io
import json
import sqlite3
import struct
import subprocess  # nosec B404
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytsk3
import yara
from oletools.olevba import OlevbaBaseException
from PIL import Image

# The option -I hides the folder of this program, so that nothing strange is loaded from it.
sys.path.append(str(Path(__file__).parent))
import read_browser  # noqa: E402
import read_email  # noqa: E402
import read_events  # noqa: E402
import run_tools  # noqa: E402

MAX_FILES = 2000
MAX_MATCHES = 200
MAX_CONTENT = 50 * 1024 * 1024
TOO_LARGE = "Larger than 50 MB, so its content was not examined."
RULES = yara.compile(str(Path(__file__).with_name("rules.yar")))

# How a kind of file begins, its name, and the endings that fit it. No endings: any name is normal.
KINDS = [
    (b"\xff\xd8\xff", "JPEG picture", ("jpg", "jpeg", "jpe", "jfif")),
    (b"\x89PNG\r\n\x1a\n", "PNG picture", ("png",)),
    (b"GIF8", "GIF picture", ("gif",)),
    (b"%PDF-", "PDF document", ("pdf",)),
    (b"MZ", "Windows program", ("exe", "dll", "sys", "scr", "com", "ocx", "cpl", "efi", "mui")),
    (b"\x7fELF", "Linux program", ("so", "elf", "bin", "o", "ko")),
    (b"PK\x03\x04", "ZIP archive or Office document", ()),
    (b"Rar!\x1a\x07", "RAR archive", ("rar",)),
    (b"7z\xbc\xaf\x27\x1c", "7-Zip archive", ("7z",)),
    (b"\x1f\x8b", "GZIP archive", ()),
    (b"ElfFile\x00", "Windows event log", ("evtx",)),
    (b"SQLite format 3\x00", "SQLite database", ()),
    (b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "Old Office document", ()),
]
BROKEN = (ValueError, LookupError, TypeError, AttributeError, OSError, RuntimeError)
OFFICE = ("ZIP archive or Office document", "Old Office document")
PHOTOS = ("JPEG picture", "PNG picture")
CAMERA_TAGS = {"camera": (271, 272), "taken": (36867,)}  # numbers from the EXIF standard
EXIF_PART, GPS_PART = 0x8769, 0x8825


def clean(value) -> str:
    """Text for the database, which cannot store a zero character."""
    text = value.decode("utf-8", "replace") if isinstance(value, bytes) else str(value)
    return text.replace("\x00", "").encode("utf-8", "replace").decode("utf-8").strip()[:300]


def kind_of(content: bytes, name: str) -> tuple[str, bool]:
    """Return the real kind of a file, and whether the ending of its name hides that kind."""
    ending = name.rpartition(".")[2].lower() if "." in name else ""
    for start, kind, endings in KINDS:
        if content.startswith(start):
            return kind, bool(endings and ending and ending not in endings)
    return "", False


def degrees(parts, side: str) -> str:
    value = float(parts[0]) + float(parts[1]) / 60 + float(parts[2]) / 3600
    return f"{-value if side in ('S', 'W') else value:.5f}"


def photo_details(content: bytes) -> dict:
    """Read the camera, the time and the place that a phone or camera writes into a photo."""
    found = {}
    try:
        exif = Image.open(io.BytesIO(content), formats=["JPEG", "PNG"]).getexif()
        values = dict(exif) | dict(exif.get_ifd(EXIF_PART))
        for name, tags in CAMERA_TAGS.items():
            text = " ".join(clean(values[tag]) for tag in tags if values.get(tag))
            if text:
                found[name] = text
        place = exif.get_ifd(GPS_PART)
        if {1, 2, 3, 4} <= place.keys():
            found["place"] = f"{degrees(place[2], place[1])}, {degrees(place[4], place[3])}"
    except (OSError, ValueError, TypeError, SyntaxError, IndexError, struct.error, ArithmeticError):
        found["damaged"] = "The photo details are damaged."
    return found


def rule_matches(content: bytes) -> list[dict]:
    matches = RULES.match(data=content, timeout=30)
    return [
        {"rule": one.rule, "meaning": one.meta["meaning"], "technique": one.meta["technique"]}
        for one in matches
    ]


def report_of(content: bytes, kind: str, name: str) -> dict | None:
    """Explain a file that tells what a person or a computer did."""
    try:
        if kind == "Windows event log":
            found = read_events.read(content)
            if run_tools.has_hayabusa():
                found = run_tools.add_hayabusa(found, run_tools.run_hayabusa(content))
        elif kind == "SQLite database":
            found = read_browser.read(content)
        elif kind in OFFICE:
            found = run_tools.read_macros(content, name)
        elif not kind and read_email.fits(content, name):
            found = read_email.read(content)
        else:
            return None
    except (*BROKEN, sqlite3.Error, subprocess.SubprocessError, OlevbaBaseException):
        return {"title": "Damaged file", "facts": [], "events": [], "alerts": []}
    return cleaned(found) if found else None


def cleaned(found: dict) -> dict:
    """Only short text may leave this program."""
    return {
        "title": found["title"],
        "facts": [[clean(label), clean(value)] for label, value in found["facts"]],
        "events": [{"time": one["time"], "text": clean(one["text"])} for one in found["events"]],
        "alerts": [
            {"meaning": clean(text), "technique": number} for text, number in found["alerts"]
        ],
    }


def content_details(content: bytes, name: str) -> dict:
    kind, disguised = kind_of(content, name)
    return {
        "sha256": hashlib.sha256(content).hexdigest(),
        "kind": kind,
        "disguised": disguised,
        "photo": photo_details(content) if kind in PHOTOS else {},
        "rules": rule_matches(content),
        "report": report_of(content, kind, name),
        "note": "",
    }


def unread(note: str) -> dict:
    empty = {"sha256": "", "kind": "", "disguised": False, "photo": {}, "rules": []}
    return empty | {"report": None, "note": note}


def time_text(seconds) -> str:
    if not seconds:
        return ""
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="seconds")


def disk_parts(image) -> list[int]:
    """Where each file system starts, in bytes. A USB stick often has no partition table."""
    try:
        table = pytsk3.Volume_Info(image)
    except OSError:
        return [0]
    size = table.info.block_size
    used = [one for one in table if int(one.flags) & int(pytsk3.TSK_VS_PART_FLAG_ALLOC)]
    return [one.start * size for one in used]


def open_parts(image) -> list[tuple[int, object]]:
    systems = []
    for start in disk_parts(image):
        try:
            systems.append((start, pytsk3.FS_Info(image, offset=start)))
        except OSError:
            continue  # this part holds no file system that The Sleuth Kit knows
    return systems


def walk(directory, path: str, seen: set):
    """Give every file below a folder, also the deleted ones."""
    for entry in directory:
        name, meta = clean(entry.info.name.name), entry.info.meta
        # Names with $ belong to the file system itself. $OrphanFiles holds deleted files.
        inner = name.startswith("$") and name != "$OrphanFiles"
        label = name.endswith("(Volume Label Entry)")  # the name of the disk, not a file
        if meta is None or inner or label or name in (".", ".."):
            continue
        if meta.type in (pytsk3.TSK_FS_META_TYPE_DIR, pytsk3.TSK_FS_META_TYPE_VIRT_DIR):
            if meta.addr in seen:
                continue
            seen.add(meta.addr)
            try:
                yield from walk(entry.as_directory(), f"{path}{name}/", seen)
            except OSError:
                continue  # a deleted folder may be partly overwritten
        elif meta.type == pytsk3.TSK_FS_META_TYPE_REG:
            yield f"{path}{name}", name, entry


def inside_file(path: str, name: str, entry, start: int) -> dict:
    meta = entry.info.meta
    if meta.size > MAX_CONTENT:
        details = unread(TOO_LARGE)
    else:
        try:
            content = entry.read_random(0, meta.size) if meta.size else b""
            details = content_details(content, name)
        except (OSError, yara.Error):
            details = unread("The content cannot be read any more.")
    return details | {
        "path": path,
        "size": meta.size,
        "deleted": bool(int(meta.flags) & int(pytsk3.TSK_FS_META_FLAG_UNALLOC)),
        "created": time_text(meta.crtime),
        "modified": time_text(meta.mtime),
        "start": start,
        "inode": meta.addr,
    }


def files_in_image(systems) -> tuple[list[dict], bool]:
    """Return the files, and whether the list is complete."""
    files = []
    for start, system in systems:
        for found in walk(system.open_dir("/"), "/", {system.info.root_inum}):
            if len(files) == MAX_FILES:
                return files, False
            files.append(inside_file(*found, start))
    return files, True


def single_file(path: str, name: str) -> dict:
    with open(path, "rb") as file:
        content = file.read(MAX_CONTENT + 1)
    details = unread(TOO_LARGE) if len(content) > MAX_CONTENT else content_details(content, name)
    size = Path(path).stat().st_size
    return details | {"path": name, "size": size, "deleted": False, "created": "", "modified": ""}


def examine(path: str, name: str) -> dict:
    image = pytsk3.Img_Info(path)
    systems = open_parts(image)
    files, complete = files_in_image(systems) if systems else ([single_file(path, name)], True)
    tools = [f"The Sleuth Kit {pytsk3.TSK_VERSION_STR}", f"YARA {yara.YARA_VERSION}", "olevba"]
    tools += ["Hayabusa with Sigma rules"] if run_tools.has_hayabusa() else []
    return {
        "tools": ", ".join(tools),
        "disk_image": bool(systems),
        "complete": complete,
        "files": files,
    }


def places_of(content: bytes, words: str) -> list[int]:
    """Look for the words as normal text and as the two-byte text that Windows uses."""
    small = content.lower()
    forms = {words.lower().encode("utf-8"), words.lower().encode("utf-16-le")}
    return [place for form in forms if (place := small.find(form)) >= 0]


def search(path: str, name: str, words: str) -> list[dict]:
    """Find the files that hold the words, also deleted files."""
    systems, matches = open_parts(pytsk3.Img_Info(path)), []
    if systems:
        found = (one for _, system in systems for one in walk(system.open_dir("/"), "/", set()))
        files = ((where, entry.info.meta.size, entry.read_random) for where, _, entry in found)
    else:
        content = Path(path).read_bytes()[:MAX_CONTENT]
        files = [(name, len(content), lambda start, size: content[start : start + size])]
    for where, size, read in files:
        if not 0 < size <= MAX_CONTENT:
            continue
        try:
            content = read(0, size)
        except OSError:
            continue  # the disk has used the space of this deleted file again
        for place in places_of(content, words)[:1]:
            near = content[max(0, place - 60) : place + 140].replace(b"\x00", b"")
            text = "".join(one if one.isprintable() else " " for one in clean(near))
            matches.append({"path": where, "text": text})
        if len(matches) == MAX_MATCHES:
            break
    return matches


def extract(path: str, start: str, inode: str) -> bytes:
    image = pytsk3.Img_Info(path)
    file = pytsk3.FS_Info(image, offset=int(start)).open_meta(int(inode))
    size = file.info.meta.size
    if size > MAX_CONTENT:
        raise ValueError(TOO_LARGE)
    return file.read_random(0, size) if size else b""


if __name__ == "__main__":
    action, *values = sys.argv[1:]
    if action == "extract":
        sys.stdout.buffer.write(extract(*values))
    else:
        print(json.dumps(search(*values) if action == "search" else examine(*values)))
