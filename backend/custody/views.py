"""Addresses for the custody record and for handovers."""

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from cases.permissions import EVERYONE, get_case_for
from config.inputs import checked
from evidence.serializers import handover_data
from evidence.views import exhibit_for
from export.checkpoints import check_record

from . import handovers
from .models import Handover
from .serializers import HandoverInput, RejectionInput
from .summaries import summary


def entry_data(entry) -> dict:
    return {
        "sequence": entry.sequence,
        "action": entry.action,
        "summary": summary(entry),
        "actor": entry.actor.name,
        "occurred_at": entry.occurred_at,
        "entry_hash": entry.entry_hash,
    }


@api_view(["GET"])
def custody_record(request, case_id):
    case = get_case_for(request.user, case_id, EVERYONE)
    result = check_record(case_id)
    entries = case.entries.select_related("actor").order_by("sequence")
    return Response(
        {
            "entries": [entry_data(entry) for entry in entries],
            "valid": result["valid"],
            "broken_at": result.get("broken_at"),
            "changed_item": result.get("changed_item"),
        }
    )


def handover_for(user, handover_id) -> Handover:
    parts = ("exhibit__case", "sender", "receiver")
    handover = get_object_or_404(Handover.objects.select_related(*parts), pk=handover_id)
    get_case_for(user, handover.exhibit.case_id, EVERYONE)
    return handover


@api_view(["GET"])
def my_handovers(request):
    return Response([handover_data(one) for one in handovers.waiting_for(request.user)])


@api_view(["POST"])
def send(request, exhibit_id):
    exhibit_for(request.user, exhibit_id, EVERYONE)
    handover = handovers.send_handover(exhibit_id, request.user, **checked(HandoverInput, request))
    return Response(handover_data(handover), status=201)


@api_view(["POST"])
def accept(request, handover_id):
    handover_for(request.user, handover_id)
    entry = handovers.accept_handover(handover_id, request.user)
    handover = handover_for(request.user, handover_id)
    return Response(handover_data(handover) | {"entry": entry.sequence})


@api_view(["POST"])
def reject(request, handover_id):
    handover_for(request.user, handover_id)
    reason = checked(RejectionInput, request)["reason"]
    handovers.reject_handover(handover_id, request.user, reason)
    return Response(handover_data(handover_for(request.user, handover_id)))


@api_view(["POST"])
def cancel(request, handover_id):
    handover_for(request.user, handover_id)
    handovers.cancel_handover(handover_id, request.user)
    return Response(handover_data(handover_for(request.user, handover_id)))
