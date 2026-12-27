"""Make tests/samples/phishing.eml and tests/samples/History. All people and sites are invented."""

import sqlite3
from datetime import datetime, timezone
from email.message import EmailMessage
from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / "tests" / "samples"
CHROME_START = datetime(1601, 1, 1, tzinfo=timezone.utc)

VISITS = [
    ("2026-11-28T09:02:00", "https://mail.example.com/inbox", "Inbox"),
    ("2026-11-28T09:06:00", "http://bank-secure.example.net/login", "Confirm your account"),
    ("2026-11-28T09:09:00", "https://files.example.net/viewer", "Free document viewer"),
    ("2026-11-28T21:40:00", "https://search.example.com/?q=clear+event+log", "Search"),
]


def make_email() -> None:
    mail = EmailMessage()
    mail["Received"] = (
        "from mx.example.com by inbox.example.com with ESMTPS; Sat, 28 Nov 2026 08:58:12 +0000"
    )
    mail["Received"] = (
        "from sender.example.net ([203.0.113.77]) by mx.example.com with ESMTP;"
        " Sat, 28 Nov 2026 08:58:09 +0000"
    )
    mail["Authentication-Results"] = "inbox.example.com; spf=fail; dkim=none; dmarc=fail"
    mail["From"] = '"Example Bank support@bank.example.org" <alerts@mailer.example.net>'
    mail["Reply-To"] = "help@collect.example.info"
    mail["To"] = "ali@example.com"
    mail["Subject"] = "Your account will be closed today"
    mail["Date"] = "Sat, 28 Nov 2026 08:58:00 +0000"
    mail.set_content("Please read the HTML version.")
    mail.add_alternative(
        '<p>Confirm your account: <a href="http://bank-secure.example.net/login">'
        "https://www.bank.example.org</a></p>",
        subtype="html",
    )
    text = b"Invented attachment. It does nothing."
    mail.add_attachment(text, "application", "octet-stream", filename="statement.pdf.js")
    (FOLDER / "phishing.eml").write_bytes(bytes(mail))


def microseconds(time: str) -> int:
    moment = datetime.fromisoformat(time).replace(tzinfo=timezone.utc)
    return int((moment - CHROME_START).total_seconds()) * 1_000_000


def make_history() -> None:
    path = FOLDER / "History"
    path.unlink(missing_ok=True)
    with sqlite3.connect(path) as data:
        data.executescript("""
            CREATE TABLE urls (id INTEGER PRIMARY KEY, url TEXT, title TEXT, last_visit_time INT);
            CREATE TABLE visits (id INTEGER PRIMARY KEY, url INT, visit_time INT);
            CREATE TABLE keyword_search_terms (keyword_id INT, url_id INT, term TEXT);
            CREATE TABLE downloads (id INT, target_path TEXT, tab_url TEXT, start_time INT);
        """)
        for number, (time, url, title) in enumerate(VISITS, start=1):
            when = microseconds(time)
            data.execute("INSERT INTO urls VALUES (?, ?, ?, ?)", (number, url, title, when))
            data.execute("INSERT INTO visits VALUES (?, ?, ?)", (number, number, when))
        data.execute("INSERT INTO keyword_search_terms VALUES (1, 4, 'how to clear event log')")
        row = (1, r"C:\Users\Ali\Downloads\viewer.exe", VISITS[2][1])
        data.execute(
            "INSERT INTO downloads VALUES (?, ?, ?, ?)", (*row, microseconds(VISITS[2][0]))
        )
    data.close()


if __name__ == "__main__":
    make_email()
    make_history()
