"""Collect the addresses, sites and hashes of a case, and find them in the person's other cases."""

import ipaddress
import re

from cases.models import Case

from .timeline import last_examinations

PATTERNS = {
    "Email": re.compile(r"[\w.+-]+@(?:[\w-]+\.)+[a-zA-Z]{2,}"),
    "Site": re.compile(r"https?://([\w.-]+)"),
    "IP address": re.compile(r"(?<![\w.])\d{1,3}(?:\.\d{1,3}){3}(?![\w.])"),
}


def is_useful(kind: str, value: str) -> bool:
    if kind != "IP address":
        return True
    try:
        address = ipaddress.ip_address(value)
    except ValueError:
        return False
    return not (address.is_loopback or address.is_unspecified or address.is_link_local)


def indicators_in(found: dict) -> set[tuple[str, str]]:
    """Everything in one examined file that could also appear in another case."""
    report = found.get("report") or {"facts": [], "events": [], "alerts": []}
    text = "\n".join(value for _, value in report["facts"])
    text += "\n".join(event["text"] for event in report["events"])
    pairs = {
        (kind, value.lower().strip("."))
        for kind, pattern in PATTERNS.items()
        for value in pattern.findall(text)
    }
    if found["sha256"] and (found["disguised"] or found["rules"] or report["alerts"]):
        pairs.add(("SHA-256 of a suspicious file", found["sha256"]))
    return {pair for pair in pairs if is_useful(*pair)}


def indicators_of(case_id) -> dict[tuple[str, str], set[str]]:
    """Give each indicator with the numbers of the evidence files that hold it."""
    result = {}
    for one in last_examinations(case_id):
        for found in one.result["files"]:
            for pair in indicators_in(found):
                result.setdefault(pair, set()).add(one.file.number)
    return result


def linked_indicators(case_id, user) -> list[dict]:
    """A person learns of another case only when they are a member of it."""
    others = Case.objects.filter(members__user=user).exclude(pk=case_id).order_by("pk")
    known = [(case, indicators_of(case.pk)) for case in others]
    lines = [
        {
            "kind": kind,
            "value": value,
            "files": sorted(files),
            "cases": [
                {"id": case.pk, "number": case.number}
                for case, theirs in known
                if (kind, value) in theirs
            ],
        }
        for (kind, value), files in indicators_of(case_id).items()
    ]
    return sorted(lines, key=lambda line: (not line["cases"], line["kind"], line["value"]))
