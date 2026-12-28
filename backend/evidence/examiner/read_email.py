"""Read a saved email (.eml) and look for the usual signs of phishing."""

import hashlib
import ipaddress
import re
from datetime import timezone
from email import policy
from email.errors import HeaderParseError
from email.header import decode_header, make_header
from email.parser import BytesParser
from email.utils import parseaddr, parsedate_to_datetime
from html.parser import HTMLParser
from urllib.parse import urlsplit

HEADERS = (b"received:", b"return-path:", b"delivered-to:", b"from:", b"mime-version:")
PROGRAMS = ("exe", "scr", "js", "vbs", "bat", "cmd", "hta", "jar", "msi", "lnk", "iso", "ps1")
SHARED_ENDINGS = ("co", "com", "org", "net", "gov", "edu", "ac")  # as in com.pk or co.uk
MAX_ITEMS = 50
BAD_ATTACHMENT, BAD_LINK, FALSE_NAME = "T1566.001", "T1566.002", "T1656"  # MITRE ATT&CK


class Links(HTMLParser):
    """Collect each link of a page, with the text that a reader sees."""

    def __init__(self):
        super().__init__()
        self.found, self.inside = [], False

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.found.append([dict(attrs).get("href") or "", ""])
            self.inside = True

    def handle_endtag(self, tag):
        self.inside = self.inside and tag != "a"

    def handle_data(self, data):
        if self.inside:
            self.found[-1][1] += data


def fits(content: bytes, name: str) -> bool:
    return name.lower().endswith(".eml") or content[:20].lower().startswith(HEADERS)


def plain(value) -> str:
    """Turn a coded header such as =?utf-8?B?...?= into the text that a reader sees."""
    text = str(value or "")
    try:
        return str(make_header(decode_header(text)))
    except (HeaderParseError, LookupError, ValueError):
        return text


def host_of(address: str) -> str:
    try:
        return (urlsplit(address.strip()).hostname or "").lower()
    except ValueError:
        return ""


def owner_of(host: str) -> str:
    """The part of a host name that someone registered: mail.bank.com.pk gives bank.com.pk."""
    parts = host.lower().strip(".").split(".")
    return ".".join(parts[-3:] if len(parts) > 2 and parts[-2] in SHARED_ENDINGS else parts[-2:])


def is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


def text_parts(message) -> tuple[str, list[list[str]]]:
    """Return all readable text, and the links with their visible words."""
    text, links = "", Links()
    for part in message.walk():
        if part.get_content_type() in ("text/plain", "text/html") and not part.get_filename():
            content = (part.get_payload(decode=True) or b"").decode("utf-8", "replace")
            if part.get_content_type() == "text/html":
                links.feed(content)
            else:
                text += content
    plain = [[address, ""] for address in re.findall(r"https?://[^\s<>\"')]+", text)]
    return text, (links.found + plain)[:MAX_ITEMS]


def link_alerts(links) -> list[tuple[str, str]]:
    alerts = []
    for address, words in links:
        host = host_of(address)
        shown = re.search(r"(?:https?://)?((?:[\w-]+\.)+[a-z]{2,})", words.lower())
        if shown and host and owner_of(shown[1]) != owner_of(host):
            alerts.append((f"A link shows {shown[1]} but opens {host}", BAD_LINK))
        if is_ip(host):
            alerts.append((f"A link opens the bare address {host}", BAD_LINK))
        if "xn--" in host:
            alerts.append((f"A link uses look-alike letters: {host}", BAD_LINK))
    return alerts


def attachments_of(message) -> tuple[list[str], list[tuple[str, str]]]:
    lines, alerts = [], []
    for part in message.walk():
        name = plain(part.get_filename())
        if not name:
            continue
        content = part.get_payload(decode=True) or b""
        lines.append(f"{name}, SHA-256 {hashlib.sha256(content).hexdigest()}")
        if name.rpartition(".")[2].lower() in PROGRAMS or content.startswith(b"MZ"):
            alerts.append((f"The attachment {name} can run as a program", BAD_ATTACHMENT))
    return lines[:MAX_ITEMS], alerts


def sender_alerts(message) -> list[tuple[str, str]]:
    name, address = parseaddr(str(message.get("From", "")))
    sender = owner_of(address.rpartition("@")[2])
    alerts = []
    for header, words in (("Reply-To", "Answers go"), ("Return-Path", "Errors go")):
        other = parseaddr(str(message.get(header, "")))[1].rpartition("@")[2]
        if other and owner_of(other) != sender:
            alerts.append((f"{words} to {other}, not to {sender}", FALSE_NAME))
    shown = re.search(r"@((?:[\w-]+\.)+[a-z]{2,})", plain(name).lower())
    if shown and owner_of(shown[1]) != sender:
        alerts.append((f"The name shows {shown[1]}, but the sender is {sender}", FALSE_NAME))
    return alerts


def server_checks(message) -> dict[str, str]:
    """What the receiving mail server said about the sender. Only its first line can be trusted."""
    line = str(message.get("Authentication-Results", "")).lower()
    return dict(re.findall(r"\b(spf|dkim|dmarc)=(\w+)", line))


def time_of(text: str) -> str:
    try:
        moment = parsedate_to_datetime(text.strip())
        return (
            moment.astimezone(timezone.utc).isoformat(timespec="seconds") if moment.tzinfo else ""
        )
    except (ValueError, TypeError, OverflowError):
        return ""


def hops_of(message) -> tuple[list[dict], str]:
    """Each server adds one line at the top, so the last line is the oldest."""
    events, first = [], ""
    for line in reversed([str(one) for one in message.get_all("Received", [])][:MAX_ITEMS]):
        route, _, time = line.rpartition(";")
        found = re.findall(r"\[(?:IPv6:)?([0-9a-fA-F.:]+)\]", route)
        address = next((one for one in found if is_ip(one)), "")
        first = first or address
        server = re.search(r"\bby\s+([\w.-]+)", route)
        text = f"Email passed {server[1] if server else 'a server'}"
        events.append({"time": time_of(time), "text": text + (f" from {address}" * bool(address))})
    return [one for one in events if one["time"]], first


def read(content: bytes) -> dict:
    message = BytesParser(policy=policy.compat32).parsebytes(content)
    _, links = text_parts(message)
    files, file_alerts = attachments_of(message)
    checks = server_checks(message)
    events, first = hops_of(message)
    failed = [name.upper() for name, result in checks.items() if "fail" in result]
    alerts = sender_alerts(message) + link_alerts(links) + file_alerts
    if failed:
        alerts.insert(0, (f"The sender is not confirmed: {', '.join(failed)} failed", FALSE_NAME))
    facts = [[name, plain(message.get(name))] for name in ("From", "Reply-To", "To", "Subject")]
    facts += [
        ["Sent", str(message.get("Date", ""))],
        ["First address on the way", first],
        ["Checks by the mail server", ", ".join(f"{k.upper()} {v}" for k, v in checks.items())],
        *[["Link", address] for address, _ in links],
        *[["Attachment", line] for line in files],
    ]
    return {
        "title": "Email",
        "facts": [one for one in facts if one[1]],
        "events": events,
        "alerts": list(dict.fromkeys(alerts)),
    }
