"""Addresses for cases. Each view checks access and input, then calls one service."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response

from audit.serializers import entry_data
from config.inputs import checked
from config.pagination import StandardPagination
from tasks.serializers import task_data

from . import services
from .dashboard import cases_of, overview, tasks_of
from .filters import CaseFilter
from .models import Case
from .permissions import EVERYONE, MANAGER_ONLY, get_case_for
from .serializers import (
    MemberInput,
    NewCaseInput,
    NoteInput,
    ReasonInput,
    CaseSummarySerializer,
    case_data,
    member_data,
    note_data,
)


@api_view(["GET"])
def dashboard(request):
    cases = cases_of(request.user).exclude(state=Case.State.CLOSED)
    open_cases = CaseSummarySerializer(cases, many=True, context={"request": request}).data
    figures = overview(request.user)
    figures["my_tasks"] = [task_data(one) for one in figures["my_tasks"]]
    figures["activity"] = [entry_data(one) for one in figures["activity"]]
    return Response({"tasks": tasks_of(request.user), "open_cases": open_cases} | figures)


class CaseList(generics.ListCreateAPIView):
    """GET: my cases, filtered and a page at a time. POST: open a case."""

    serializer_class = CaseSummarySerializer
    pagination_class = StandardPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = CaseFilter

    def get_queryset(self):
        return cases_of(self.request.user)

    def create(self, request, *args, **kwargs):
        services.require_can_open(request.user)
        case = services.open_case(request.user, **checked(NewCaseInput, request))
        return Response(case_data(get_case_for(request.user, case.pk, EVERYONE)), status=201)


@api_view(["GET"])
def case_detail(request, case_id):
    return Response(case_data(get_case_for(request.user, case_id, EVERYONE)))


@api_view(["POST"])
def members(request, case_id):
    get_case_for(request.user, case_id, MANAGER_ONLY)
    member = services.add_member(case_id, request.user, **checked(MemberInput, request))
    return Response(member_data(member), status=201)


@api_view(["POST"])
def reopen(request, case_id):
    get_case_for(request.user, case_id, MANAGER_ONLY)
    services.reopen_case(case_id, request.user, checked(ReasonInput, request)["reason"])
    return Response(case_data(get_case_for(request.user, case_id, EVERYONE)))


@api_view(["GET", "POST"])
def notes(request, case_id):
    if request.method == "POST":
        get_case_for(request.user, case_id, EVERYONE)
        note = services.add_note(case_id, request.user, **checked(NoteInput, request))
        return Response(note_data(note), status=201)
    case = get_case_for(request.user, case_id, EVERYONE)
    found = case.notes.select_related("author", "exhibit").order_by("pk")
    return Response([note_data(note) for note in found])
