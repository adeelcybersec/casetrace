"""One plain sentence for each kind of custody entry."""

SENTENCES = {
    "CASE_OPENED": "Case opened",
    "MEMBER_ADDED": "{name} added to the case",
    "EXHIBIT_REGISTERED": "{exhibit} registered, seal {seal_number}",
    "FILE_ADDED": "{file} added: {name}",
    "HASH_CHECKED": "{file} hash checked, {result}",
    "CASE_REOPENED": "Case reopened: {reason}",
}


def summary(entry) -> str:
    try:
        result = "it matches" if entry.details.get("matches") else "it does not match"
        return SENTENCES[entry.action].format(**{"result": result} | entry.details)
    except (KeyError, TypeError, AttributeError):
        # Someone changed the entry in the database. The page must still open and show this.
        return f"{entry.action} (this entry cannot be read)"
