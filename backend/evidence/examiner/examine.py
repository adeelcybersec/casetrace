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
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytsk3
import yara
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
MAX_EVENTS = 20_000  # of all files together
MAX_ALERTS = 100  # of one file
MAX_DEPTH = 100
MAX_MEMORY = 4 * 1024**3
UNREADABLE = "The content cannot be read."
USED_AGAIN = (
    "This name was deleted. Its place now belongs to a file in use: "
    "the same file with a new name, or another file."
)
NO_TIME = "There was no time left to examine this file."
SECONDS = 150  # then the last file still ends before the server stops this program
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
OFFICE = ("ZIP archive or Office document", "Old Office document")
PHOTOS = ("JPEG picture", "PNG picture")
CAMERA_TAGS = {"camera": (271, 272), "taken": (36867,)}  # numbers from the EXIF standard
EXIF_PART, GPS_PART = 0x8769, 0x8825


def short(value) -> str:
    """Text for the database, which cannot store a zero character."""
    text = value.decode("utf-8", "replace") if isinstance(value, bytes) else str(value)
    return text.replace("\x00", "").encode("utf-8", "replace").decode("utf-8")[:300]


def clean(value) -> str:
    return short(value).strip()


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
    except Exception:  # a made-up photo may cause any error, and must not stop the others
        found["damaged"] = "The photo details are damaged."
    return found


def rule_matches(content: bytes) -> list[dict]:
    matches = RULES.match(data=content, timeout=30)
    return [
        {"rule": one.rule, "meaning": one.meta["meaning"], "technique": one.meta["technique"]}
        for one in matches
    ]


def damaged(title: str) -> dict:
    facts = [["Problem", "CaseTrace could not read this file."]]
    return {"title": title, "facts": facts, "events": [], "alerts": []}


def log_report(content: bytes) -> dict:
    """Hayabusa gets its chance also when our own reading fails."""
    try:
        found = read_events.read(content)
    except Exception:
        found = damaged("Damaged Windows event log")
    return run_tools.with_hayabusa(found, content) if run_tools.has_hayabusa() else found


def report_of(content: bytes, kind: str, name: str) -> dict | None:
    """Explain a file that tells what a person or a computer did."""
    try:
        if kind == "Windows event log":
            found = log_report(content)
        elif kind == "SQLite database":
            found = read_browser.read(content)
        elif kind in OFFICE:
            found = run_tools.read_macros(content, name)
        elif not kind and read_email.fits(content, name):
            found = read_email.read(content)
        else:
            return None
        return cleaned(found) if found else None
    except Exception:  # a made-up file may cause any error, and must not stop the others
        return cleaned(damaged("Damaged file"))


def valid_time(text: str) -> str:
    """The time comes from the file, so it may be any text."""
    try:
        return text if datetime.fromisoformat(text).tzinfo else ""
    except ValueError:
        return ""


def cleaned(found: dict) -> dict:
    """Only short text and real times may leave this program."""
    events = [{"time": valid_time(e["time"]), "text": clean(e["text"])} for e in found["events"]]
    return {
        "title": found["title"],
        "facts": [[clean(label), clean(value)] for label, value in found["facts"]],
        "events": events,
        "alerts": [
            {"meaning": clean(text), "technique": number}
            for text, number in found["alerts"][:MAX_ALERTS]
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
    try:
        return datetime.fromtimestamp(seconds, timezone.utc).isoformat(timespec="seconds")
    except (OSError, OverflowError, ValueError):
        return ""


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


def is_system_file(entry) -> bool:
    """NTFS keeps its own files, such as $MFT, in the first 16 places. $RECYCLE.BIN is no such."""
    kind = int(entry.info.fs_info.ftype)
    return kind == int(pytsk3.TSK_FS_TYPE_NTFS) and entry.info.meta.addr < 16


def entries_of(open_folder, path: str, lost: list) -> list:
    try:
        return list(open_folder())
    except OSError:
        lost.append(path)  # a deleted folder may be partly overwritten
        return []


def is_deleted(entry) -> bool:
    name = int(entry.info.name.flags) & int(pytsk3.TSK_FS_NAME_FLAG_UNALLOC)
    return bool(name or int(entry.info.meta.flags) & int(pytsk3.TSK_FS_META_FLAG_UNALLOC))


def is_used_again(entry) -> bool:
    """The name is deleted, but its place now belongs to another file that is in use."""
    return is_deleted(entry) and bool(
        int(entry.info.meta.flags) & int(pytsk3.TSK_FS_META_FLAG_ALLOC)
    )


def walk(entries: list, path: str, seen: set, lost: list):
    """Give every file below a folder, also the deleted ones. Folders we cannot read go to lost."""
    for entry in entries:
        raw, meta = entry.info.name.name, entry.info.meta
        if raw in (b".", b"..") or meta is None or is_system_file(entry):
            continue
        name = short(raw)  # with its spaces, because ".. " is not ".."
        if path == "/" and name.endswith("(Volume Label Entry)") and not meta.size:
            continue  # the name of the disk, not a file
        if meta.type in (pytsk3.TSK_FS_META_TYPE_DIR, pytsk3.TSK_FS_META_TYPE_VIRT_DIR):
            if meta.addr in seen or is_used_again(entry):
                continue
            seen.add(meta.addr)
            inner = f"{path}{name}/"
            if inner.count("/") > MAX_DEPTH:
                lost.append(inner)
                continue
            yield from walk(entries_of(entry.as_directory, inner, lost), inner, seen, lost)
        elif meta.type == pytsk3.TSK_FS_META_TYPE_REG:
            yield f"{path}{name}", name, entry


def files_of(system, lost: list):
    root = entries_of(lambda: system.open_dir("/"), "/", lost)
    return walk(root, "/", {system.info.root_inum}, lost)


def details_of(entry, name: str) -> dict:
    size = entry.info.meta.size
    if is_used_again(entry):
        return unread(USED_AGAIN)
    if size > MAX_CONTENT:
        return unread(TOO_LARGE)
    if run_tools.seconds_left(SECONDS) < 0:
        return unread(NO_TIME)
    try:
        return content_details(entry.read_random(0, size) if size else b"", name)
    except Exception:  # one strange file must not stop the examination of the others
        return unread(UNREADABLE)


def inside_file(path: str, name: str, entry, start: int) -> dict:
    meta = entry.info.meta
    gone = is_used_again(entry)  # then the size and the times belong to the other file
    return details_of(entry, name) | {
        "path": path,
        "size": 0 if gone else meta.size,
        "deleted": is_deleted(entry),
        "created": "" if gone else time_text(meta.crtime),
        "modified": "" if gone else time_text(meta.mtime),
        "start": start,
        "inode": meta.addr,
    }


def files_in_image(systems, lost: list) -> tuple[list[dict], bool]:
    """Return the files, and whether the list is complete."""
    files, room = [], MAX_EVENTS
    for start, system in systems:
        for found in files_of(system, lost):
            if len(files) == MAX_FILES:
                return files, False
            file = inside_file(*found, start)
            report = file["report"] or damaged("")
            room -= len(report["events"])
            if room < 0 and report["events"]:
                report["events"] = []
                report["facts"].append(["Left out", "Its events, because this disk has too many."])
            files.append(file)
    return files, True


def single_file(path: str, name: str) -> dict:
    with open(path, "rb") as file:
        content = file.read(MAX_CONTENT + 1)
    try:
        details = (
            unread(TOO_LARGE) if len(content) > MAX_CONTENT else content_details(content, name)
        )
    except yara.Error:
        details = unread(UNREADABLE)
    size = Path(path).stat().st_size
    return details | {"path": name, "size": size, "deleted": False, "created": "", "modified": ""}


def examine(path: str, name: str) -> dict:
    image = pytsk3.Img_Info(path)
    systems, lost = open_parts(image), []
    files, complete = [], True
    if systems:
        files, complete = files_in_image(systems, lost)
    else:
        files = [single_file(path, name)]
    tools = [f"The Sleuth Kit {pytsk3.TSK_VERSION_STR}", f"YARA {yara.YARA_VERSION}", "olevba"]
    tools += ["Hayabusa with Sigma rules"] if run_tools.has_hayabusa() else []
    return {
        "tools": ", ".join(tools),
        "disk_image": bool(systems),
        "complete": complete,
        "lost_folders": len(lost),
        "files": files,
    }


def pattern_of(words: str, encoding: str) -> re.Pattern:
    """Each letter fits in its small and its capital form."""
    letters = [{one, one.lower(), one.upper()} for one in words]
    parts = [b"|".join(re.escape(form.encode(encoding)) for form in forms) for forms in letters]
    return re.compile(b"".join(b"(?:%s)" % part for part in parts))


def text_near(content: bytes, words: str) -> str | None:
    """Look for the words as normal text and as the two-byte text that Windows uses."""
    for encoding in ("utf-8", "utf-16-le"):
        if found := pattern_of(words, encoding).search(content):
            place = found.start()
            start = place - 60 if place >= 60 else place % 2  # never cut a two-byte letter in half
            near = clean(content[start : place + 140].decode(encoding, "replace"))
            return "".join(one if one.isprintable() else " " for one in near).strip("\ufffd ")
    return None


def search(path: str, name: str, words: str) -> list[dict]:
    """Find the files that hold the words, also deleted files."""
    systems, matches = open_parts(pytsk3.Img_Info(path)), []
    if systems:
        found = (one for _, system in systems for one in files_of(system, []))
        files = (
            (where, entry.info.meta.size, entry.read_random)
            for where, _, entry in found
            if not is_used_again(entry)
        )
    else:
        with open(path, "rb") as file:
            content = file.read(MAX_CONTENT)
        files = [(name, len(content), lambda start, size: content[start : start + size])]
    for where, size, read in files:
        if not 0 < size <= MAX_CONTENT:
            continue
        try:
            text = text_near(read(0, size), words)
        except OSError:
            continue  # the disk has used the space of this deleted file again
        if text is not None:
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


def limit_memory():
    """A made-up file must not take the memory of the server. Windows has no such limit."""
    try:
        import resource
    except ImportError:
        return
    resource.setrlimit(resource.RLIMIT_AS, (MAX_MEMORY, MAX_MEMORY))


if __name__ == "__main__":
    limit_memory()
    action, *values = sys.argv[1:]
    if action == "extract":
        sys.stdout.buffer.write(extract(*values))
    else:
        print(json.dumps(search(*values) if action == "search" else examine(*values)))
