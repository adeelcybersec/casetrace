"""Read the history file of Chrome, Edge or Firefox. All of them are SQLite databases."""

import sqlite3
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

MAX_VISITS = 1000
SECONDS = 10
PROGRAMS = (".exe", ".msi", ".scr", ".bat", ".js", ".vbs", ".ps1", ".apk", ".jar")
CHROME_START = datetime(1601, 1, 1, tzinfo=timezone.utc)
FIREFOX_START = datetime(1970, 1, 1, tzinfo=timezone.utc)

CHROME = {
    "visits": "SELECT v.visit_time, u.url, u.title FROM visits v JOIN urls u ON u.id = v.url "
    "ORDER BY v.visit_time DESC LIMIT ?",
    "searches": "SELECT u.last_visit_time, k.term FROM keyword_search_terms k "
    "JOIN urls u ON u.id = k.url_id ORDER BY u.last_visit_time DESC LIMIT ?",
    "downloads": "SELECT start_time, target_path, tab_url FROM downloads "
    "ORDER BY start_time DESC LIMIT ?",
}
FIREFOX_VISITS = (
    "SELECT v.visit_date, p.url, p.title FROM moz_historyvisits v "
    "JOIN moz_places p ON p.id = v.place_id ORDER BY v.visit_date DESC LIMIT ?"
)


def open_copy(content: bytes) -> sqlite3.Connection:
    """Open the database in memory. Nothing is written to a disk."""
    if content[18:20] == b"\x02\x02":  # a mode that needs a second file, which we do not have
        content = content[:18] + b"\x01\x01" + content[20:]
    database = sqlite3.connect(":memory:")
    database.deserialize(content)
    database.execute("PRAGMA trusted_schema = OFF")
    end = time.monotonic() + SECONDS  # a made-up database may hold an endless query
    database.set_progress_handler(lambda: time.monotonic() > end, 100_000)
    database.text_factory = lambda value: value.decode("utf-8", "replace")
    return database


def time_text(microseconds, start: datetime) -> str:
    try:
        moment = start + timedelta(microseconds=int(microseconds or 0))
    except (OverflowError, ValueError, TypeError):
        return ""
    return moment.isoformat(timespec="seconds") if moment > start else ""


def rows(database, query: str) -> list[tuple]:
    try:
        return database.execute(query, (MAX_VISITS,)).fetchall()
    except sqlite3.OperationalError as error:
        if "no such" in str(error):
            return []  # other versions of a browser may not have this table
        raise


def site_of(address) -> str:
    try:
        return urlsplit(str(address)).netloc
    except ValueError:
        return ""


def report(browser: str, visits: list, searches: list, downloads: list, start) -> dict:
    sites = Counter(filter(None, (site_of(url) for _, url, _ in visits)))
    names = [str(path).replace("\\", "/").rpartition("/")[2] for _, path, _ in downloads]
    events = [(when, f"Visited {title or url} ({url})") for when, url, title in visits]
    events += [(when, f"Searched for: {term}") for when, term in searches]
    events += [
        (when, f"Downloaded {name} from {url or 'an unknown page'}")
        for name, (when, _, url) in zip(names, downloads)
    ]
    facts = [["Browser", browser], ["Visits", str(len(visits))]]
    facts += [["Most visited", ", ".join(f"{site} ({n})" for site, n in sites.most_common(5))]]
    facts += [["Search", str(term)] for _, term in searches[:20]]
    facts += [["Download", name] for name in names[:20]]
    return {
        "title": "Browser history",
        "facts": [one for one in facts if one[1]],
        "events": [{"time": time_text(when, start), "text": text} for when, text in events],
        "alerts": [
            (f"A program was downloaded: {name}", "T1204.002")
            for name in names
            if name.lower().endswith(PROGRAMS)
        ],
    }


def read(content: bytes) -> dict | None:
    """Return None when this database is not a browser history."""
    database = open_copy(content)
    try:
        tables = {
            name
            for (name,) in database.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        if {"urls", "visits"} <= tables:
            found = [rows(database, CHROME[name]) for name in ("visits", "searches", "downloads")]
            return report("Chrome, Edge or a similar browser", *found, CHROME_START)
        if {"moz_places", "moz_historyvisits"} <= tables:
            return report("Firefox", rows(database, FIREFOX_VISITS), [], [], FIREFOX_START)
    finally:
        database.close()
    return None
