"""Read a Windows event log (.evtx) and look for the usual signs of a break-in."""

import io
import json
from collections import Counter

from evtx import PyEvtxParser

MAX_EVENTS = 1000
MAX_RECORDS = 200_000
MANY_FAILURES = 5
FAILED, LOGGED_IN, NEW_USER = 4625, 4624, 4720
REMOTE_DESKTOP = "10"
ADMINISTRATORS = "S-1-5-32-544"  # this number is the same on every Windows computer

# Event number: sentence, and technique in MITRE ATT&CK. Each of these is rare in normal use.
RARE = {
    1102: ("The security log was erased by {SubjectUserName}", "T1070.001"),
    4698: ("A scheduled task was made: {TaskName}", "T1053.005"),
    4720: ("A new user was made: {TargetUserName}", "T1136.001"),
    7045: ("A new service was installed: {ServiceName} ({ImagePath})", "T1543.003"),
}


class Values(dict):
    def __missing__(self, name):
        return "unknown"


def values_of(event: dict) -> Values:
    """The details of an event. Event 1102 keeps them in another place than the others."""
    data = event.get("EventData") or next(iter((event.get("UserData") or {}).values()), None)
    data = data if isinstance(data, dict) else {}
    return Values({name: str(value) for name, value in data.items() if value is not None})


def number_of(system: dict) -> int:
    number = system.get("EventID")
    return int(number.get("#text", 0) if isinstance(number, dict) else number or 0)


def details_of(record: dict):
    event = json.loads(record["data"]).get("Event") or {}
    system = event.get("System") or {}
    time = ((system.get("TimeCreated") or {}).get("#attributes") or {}).get("SystemTime", "")
    moment = f"{time[:19]}+00:00" if time else ""
    return number_of(system), moment, str(system.get("Computer", "")), values_of(event)


def records(content: bytes):
    """Give the number, time, computer and details of each event, or None for a damaged one."""
    parser = PyEvtxParser(io.BytesIO(content)).records_json()
    for _ in range(MAX_RECORDS):
        try:
            yield details_of(next(parser))
        except StopIteration:
            return
        except (RuntimeError, ValueError, TypeError, AttributeError, LookupError):
            yield None


def judge(number: int, values: Values, failures: Counter, names: dict) -> tuple[str, str]:
    """Return a sentence and a technique, or empty text for an event that we do not explain."""
    user, address = values["TargetUserName"], values["IpAddress"]
    if number == NEW_USER:
        names[values["TargetSid"]] = user
    if number in RARE:
        text, technique = RARE[number]
        return text.format_map(values), technique
    if number == 4732 and values["TargetSid"] == ADMINISTRATORS:
        member = values["MemberName"] if values["MemberName"] != "-" else values["MemberSid"]
        member = names.get(member, member)
        return f"{member} became an administrator", "T1098"
    if number == FAILED:
        failures[user, address] += 1
        return f"Failed login of {user} from {address}", ""
    if number == LOGGED_IN and failures[user, address] >= MANY_FAILURES:
        tries = failures.pop((user, address))
        return f"{user} logged in from {address} after {tries} wrong passwords", "T1110"
    if number == LOGGED_IN and values["LogonType"] == REMOTE_DESKTOP:
        return f"{user} logged in by remote desktop from {address}", ""
    return "", ""


def explain(found) -> dict:
    counts, failures, computers, events, alerts = Counter(), Counter(), set(), [], []
    times, names, damaged = [], {}, 0
    for one in found:
        if one is None:
            damaged += 1
            continue
        number, time, computer, values = one
        counts[number] += 1
        computers.add(computer)
        times.append(time)
        text, technique = judge(number, values, failures, names)
        if text:
            events.append({"time": time, "text": text})
        if technique:
            alerts.append((text, technique))
    alerts += [
        (f"{tries} failed logins of {user} from {address}", "T1110")
        for (user, address), tries in failures.items()
        if tries >= MANY_FAILURES
    ]
    common = ", ".join(f"{number} ({count})" for number, count in counts.most_common(8))
    facts = [
        ["Computer", ", ".join(sorted(filter(None, computers)))],
        ["Events", str(counts.total())],
        ["From", min(filter(None, times), default="")],
        ["To", max(filter(None, times), default="")],
        ["Most common event numbers", common],
        ["Damaged events", str(damaged) if damaged else ""],
    ]
    return {
        "title": "Windows event log",
        "facts": [one for one in facts if one[1]],
        "events": events[-MAX_EVENTS:],
        "alerts": list(dict.fromkeys(alerts)),
    }


def read(content: bytes) -> dict:
    return explain(records(content))
