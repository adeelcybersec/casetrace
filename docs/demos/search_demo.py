"""A safe demonstration of SQL injection (CWE-89). The application never uses this file.

It uses a small database in memory, so nothing outside this file can be harmed.
Run it from the repository root with:  python docs/demos/search_demo.py
"""

import sqlite3


def make_database() -> sqlite3.Connection:
    database = sqlite3.connect(":memory:")
    database.execute("CREATE TABLE cases (title TEXT, owner TEXT)")
    rows = [("Stolen phone", "ali"), ("Secret case", "sana")]
    database.executemany("INSERT INTO cases VALUES (?, ?)", rows)
    return database


def search_vulnerable(database, owner: str, text: str) -> list[str]:
    """WRONG: the typed text becomes part of the SQL command."""
    sql = f"SELECT title FROM cases WHERE owner = '{owner}' AND title LIKE '%{text}%'"
    return [title for (title,) in database.execute(sql)]


def search_fixed(database, owner: str, text: str) -> list[str]:
    """RIGHT: the command is fixed, and the typed text is sent beside it as a value."""
    sql = "SELECT title FROM cases WHERE owner = ? AND title LIKE ?"
    return [title for (title,) in database.execute(sql, (owner, f"%{text}%"))]


ATTACK = "' OR '1'='1' --"

if __name__ == "__main__":
    demo = make_database()
    print("Ali searches for:", ATTACK)
    print("Vulnerable function returns:", search_vulnerable(demo, "ali", ATTACK))
    print("Fixed function returns:     ", search_fixed(demo, "ali", ATTACK))
