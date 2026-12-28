"""Run two open-source tools and turn their output into our own form of report.

Hayabusa compares Windows logs with thousands of Sigma rules, which analysts share worldwide.
olevba, a part of oletools, finds macros in Office documents.
"""

import json
import subprocess  # nosec B404
import tempfile
import time
from pathlib import Path

from oletools.olevba import VBA_Parser

HAYABUSA = Path("/opt/hayabusa")  # only the Docker image has it
LOG_SECONDS = 120  # for all logs of one image together
STARTED = time.monotonic()
MAX_FINDINGS = 1000
SERIOUS = ("medium", "high", "critical")
MACRO, OPENED_BY_USER = "T1059.005", "T1204.002"  # MITRE ATT&CK


def has_hayabusa() -> bool:
    return (HAYABUSA / "hayabusa").exists()


def seconds_left(limit: int) -> float:
    """How much of a limit is left. All files of one image share it."""
    return STARTED + limit - time.monotonic()


def run_hayabusa(content: bytes) -> list[dict]:
    """Return one line for each rule that fits an event."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        log, output = Path(folder) / "log.evtx", Path(folder) / "found.jsonl"
        log.write_bytes(content)
        words = "dfir-timeline -w -q -Q -N -K -O -b -t jsonl -p verbose -m low".split()
        rules = ["-r", str(HAYABUSA / "rules"), "-c", str(HAYABUSA / "rules" / "config")]
        command = [str(HAYABUSA / "hayabusa"), *words, *rules, "-f", str(log), "-o", str(output)]
        wait = max(0.1, seconds_left(LOG_SECONDS))
        subprocess.run(  # nosec B603
            command, cwd=folder, capture_output=True, timeout=wait, check=True
        )
        if not output.exists():
            return []
        with output.open(encoding="utf-8", errors="replace") as lines:
            return [json.loads(line) for line in lines if line.strip()]


def technique_of(found: dict) -> str:
    """The verbose form names techniques in one field, as text or as a list."""
    tags = found.get("MitreTags") or ""
    words = tags if isinstance(tags, list) else str(tags).replace("¦", " ").split()
    return next((str(one) for one in words if str(one).startswith("T")), "")


def add_hayabusa(report: dict, findings: list[dict]) -> dict:
    """Put the findings into our report. A shared rule replaces ours about the same technique."""
    counts: dict[tuple[str, str, str], int] = {}
    for one in findings:
        key = (str(one["Level"]), str(one["RuleTitle"]), technique_of(one))
        counts[key] = counts.get(key, 0) + 1
    alerts = [
        (f"{title} ({level}, {count} times)" if count > 1 else f"{title} ({level})", technique)
        for (level, title, technique), count in counts.items()
        if level in SERIOUS
    ]
    known = {technique for _, technique in alerts}
    ours = [one for one in report["alerts"] if one[1] not in known]
    events = [
        {
            "time": f"{one['Timestamp'][:19]}+00:00",
            "text": f"Sigma rule: {one['RuleTitle']} ({one['Level']})",
        }
        for one in findings[-MAX_FINDINGS:]
    ]
    return report | {
        "facts": report["facts"] + [["Hayabusa", f"{len(findings)} matches with Sigma rules"]],
        "events": report["events"] + events,
        "alerts": alerts + ours,
    }


def with_hayabusa(report: dict, content: bytes) -> dict:
    """Keep our own reading of the log when Hayabusa fails, and say that it failed."""
    try:
        return add_hayabusa(report, run_hayabusa(content))
    except (subprocess.SubprocessError, OSError, ValueError, LookupError):
        return report | {"facts": report["facts"] + [["Hayabusa", "It did not finish this log."]]}


def explain_macros(findings) -> dict:
    """Each finding of olevba has a type, a keyword and a description."""
    kinds = {kind for kind, _, _ in findings}
    facts = [[str(kind), f"{word}: {text}"] for kind, word, text in findings][:50]
    alerts = [("The document contains a macro", MACRO)]
    if {"AutoExec", "Suspicious"} <= kinds:
        text = "A macro starts by itself and uses commands that malware often uses"
        alerts = [(text, OPENED_BY_USER)]
    return {"title": "Office document with a macro", "facts": facts, "events": [], "alerts": alerts}


def read_macros(content: bytes, name: str) -> dict | None:
    """Return None when the document has no macro."""
    document = VBA_Parser(name, data=content)
    try:
        return explain_macros(document.analyze_macros()) if document.detect_macros() else None
    finally:
        document.close()
