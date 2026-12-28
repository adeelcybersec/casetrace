"""One plain sentence for each kind of custody entry."""

SENTENCES = {
    "CASE_OPENED": "Case opened",
    "MEMBER_ADDED": "{name} added to the case",
    "EXHIBIT_REGISTERED": "{exhibit} registered, seal {seal_number}",
    "FILE_ADDED": "{file} added: {name}",
    "HASH_CHECKED": "{file} hash checked, {result}",
    "FILE_EXAMINED": "{file} examined: {files} files, {deleted} deleted, {alert_count} alerts",
    "FILE_RECOVERED": "{file} recovered from {from_file}: {path}",
    "HANDOVER_ACCEPTED": "{exhibit} handed from {from[name]} to {to[name]}",
    "OUTCOME_RECORDED": "{exhibit} {outcome_text} {note}",
    "REPORT_APPROVED": "Report version {version} approved",
    "CASE_CLOSED": "Case closed",
    "CASE_REOPENED": "Case reopened: {reason}",
}


OUTCOMES = {"RETURNED": "returned to", "KEPT": "kept in", "DISPOSED": "disposed of by"}


def summary(entry) -> str:
    try:
        words = {
            "result": "it matches" if entry.details.get("matches") else "it does not match",
            "outcome_text": OUTCOMES.get(entry.details.get("outcome")),
        }
        return SENTENCES[entry.action].format(**words | entry.details)
    except (KeyError, TypeError, AttributeError):
        # Someone changed the entry in the database. The page must still open and show this.
        return f"{entry.action} (this entry cannot be read)"
