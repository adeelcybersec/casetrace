"""One plain sentence for each kind of custody entry."""

SENTENCES = {
    "CASE_OPENED": "Case opened",
    "MEMBER_ADDED": "{name} added to the case",
    "CASE_REOPENED": "Case reopened: {reason}",
}


def summary(entry) -> str:
    try:
        return SENTENCES[entry.action].format(**entry.details)
    except (KeyError, TypeError, IndexError):
        # Someone changed the entry in the database. The page must still open and show this.
        return f"{entry.action} (this entry cannot be read)"
