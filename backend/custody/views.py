"""Address for the custody record of a case."""

from rest_framework.decorators import api_view
from rest_framework.response import Response

from cases.permissions import EVERYONE, get_case_for

from .services import verify_chain
from .summaries import summary


def entry_data(entry) -> dict:
    return {
        "sequence": entry.sequence,
        "summary": summary(entry),
        "actor": entry.actor.name,
        "occurred_at": entry.occurred_at,
        "entry_hash": entry.entry_hash,
    }


@api_view(["GET"])
def custody_record(request, case_id):
    case = get_case_for(request.user, case_id, EVERYONE)
    result = verify_chain(case_id)
    entries = case.entries.select_related("actor").order_by("sequence")
    return Response(
        {
            "entries": [entry_data(entry) for entry in entries],
            "valid": result["valid"],
            "broken_at": result.get("broken_at"),
        }
    )
