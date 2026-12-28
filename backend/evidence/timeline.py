"""One list of everything that the examined files of a case tell, in the order of time."""

from datetime import datetime

from .models import DigitalFile, Examination

MAX_LINES = 3000
# A disk or a camera may use any time zone, so its times cannot be compared exactly with UTC.
UTC, DISK, CAMERA = "UTC", "disk time", "camera time"


def camera_time(text: str) -> str:
    try:
        moment = datetime.strptime(text, "%Y:%m:%d %H:%M:%S")
    except ValueError:
        return ""
    return f"{moment.isoformat()}+00:00"


def lines_of(found: dict):
    """Give time, clock and sentence for each thing that one file tells."""
    yield found["modified"], DISK, "File changed" + (", later deleted" if found["deleted"] else "")
    place = found["photo"].get("place")
    where = f" at {place}" if place else ""
    yield camera_time(found["photo"].get("taken", "")), CAMERA, f"Photo taken{where}"
    for event in (found.get("report") or {}).get("events", []):
        yield event["time"], UTC, event["text"]


def moment_of(text: str) -> datetime | None:
    """Times come from files of suspects, so any text is possible."""
    try:
        moment = datetime.fromisoformat(text)
    except ValueError:
        return None
    return moment if moment.tzinfo else None


def last_examinations(case_id):
    newest = {}
    files = DigitalFile.objects.filter(case_id=case_id)
    for one in Examination.objects.filter(file__in=files).select_related("file").order_by("pk"):
        newest[one.file_id] = one
    return newest.values()


def case_timeline(case_id) -> dict:
    lines = [
        {
            "time": time,
            "clock": clock,
            "text": text,
            "file_id": str(one.file_id),
            "file": one.file.number,
            "path": found["path"],
        }
        for one in last_examinations(case_id)
        for found in one.result["files"]
        for time, clock, text in lines_of(found)
        if moment_of(time)
    ]
    lines.sort(key=lambda line: moment_of(line["time"]))
    return {"complete": len(lines) <= MAX_LINES, "lines": lines[-MAX_LINES:]}
