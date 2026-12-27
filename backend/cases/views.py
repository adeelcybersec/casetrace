"""Addresses for cases. Each view checks access and input, then calls one service."""

from rest_framework.decorators import api_view
from rest_framework.response import Response

from config.inputs import checked

from . import services
from .dashboard import cases_of, search_cases, tasks_of
from .models import Case
from .permissions import EVERYONE, LEAD_ONLY, WORKERS, get_case_for
from .serializers import (
    MemberInput,
    NewCaseInput,
    NoteInput,
    ReasonInput,
    case_data,
    case_summary,
    member_data,
    note_data,
)


@api_view(["GET"])
def dashboard(request):
    cases = cases_of(request.user).exclude(state=Case.State.CLOSED)
    open_cases = [case_summary(case, request.user) for case in cases]
    return Response({"tasks": tasks_of(request.user), "open_cases": open_cases})


@api_view(["GET", "POST"])
def cases(request):
    if request.method == "POST":
        services.require_can_open(request.user)
        case = services.open_case(request.user, **checked(NewCaseInput, request))
        return Response(case_data(get_case_for(request.user, case.pk, EVERYONE)), status=201)
    found = search_cases(request.user, request.query_params.get("search", "").strip())
    return Response([case_summary(case, request.user) for case in found])


@api_view(["GET"])
def case_detail(request, case_id):
    return Response(case_data(get_case_for(request.user, case_id, EVERYONE)))


@api_view(["POST"])
def members(request, case_id):
    get_case_for(request.user, case_id, LEAD_ONLY)
    member = services.add_member(case_id, request.user, **checked(MemberInput, request))
    return Response(member_data(member), status=201)


@api_view(["POST"])
def reopen(request, case_id):
    get_case_for(request.user, case_id, LEAD_ONLY)
    services.reopen_case(case_id, request.user, checked(ReasonInput, request)["reason"])
    return Response(case_data(get_case_for(request.user, case_id, EVERYONE)))


@api_view(["GET", "POST"])
def notes(request, case_id):
    if request.method == "POST":
        get_case_for(request.user, case_id, WORKERS)
        note = services.add_note(case_id, request.user, **checked(NoteInput, request))
        return Response(note_data(note), status=201)
    case = get_case_for(request.user, case_id, EVERYONE)
    found = case.notes.select_related("author", "exhibit").order_by("pk")
    return Response([note_data(note) for note in found])
