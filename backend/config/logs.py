"""Keep private data out of the logs."""

import logging
import traceback


class SafeFormatter(logging.Formatter):
    """Log where an error happened, but not its text, which may hold private data."""

    def formatException(self, exc_info):
        kind, _, trace = exc_info
        places = [f"{one.filename}:{one.lineno}" for one in traceback.extract_tb(trace)]
        return f"{kind.__name__} at " + " > ".join(places[-4:])
