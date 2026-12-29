"""Addresses for exhibits and files. Each view checks access and input, then calls one service."""

from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.decorators import api_view, parser_classes
from rest_framework.exceptions import NotFound
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from cases.permissions import EVERYONE, REGISTRARS, get_case_for
from config.errors import Conflict
from config.inputs import checked
from config.pagination import StandardPagination

from . import services, storage
from .filters import EvidenceFilter
from .models import DigitalFile, Exhibit
from .serializers import (
    ExhibitInput,
    FileInput,
    OutcomeInput,
    OutsideFileInput,
    TypedHashInput,
    check_data,
    exhibit_data,
    file_data,
    ListedExhibitSerializer,
)


def all_exhibits():
    parts = ("files__registered_by", "files__hash_checks__checked_by")
    found = Exhibit.objects.select_related("holder").prefetch_related(*parts)
    return found.order_by("created_at")


def exhibit_for(user, exhibit_id, roles) -> Exhibit:
    exhibit = get_object_or_404(all_exhibits(), pk=exhibit_id)
    get_case_for(user, exhibit.case_id, roles)
    return exhibit


def file_for(user, file_id, roles) -> DigitalFile:
    file = get_object_or_404(DigitalFile, pk=file_id)
    file.case = get_case_for(user, file.case_id, roles)
    return file


@api_view(["GET", "POST"])
@parser_classes([MultiPartParser])
def exhibits(request, case_id):
    if request.method == "POST":
        get_case_for(request.user, case_id, REGISTRARS)
        exhibit = services.register_exhibit(case_id, request.user, **checked(ExhibitInput, request))
        return Response(exhibit_data(exhibit), status=201)
    get_case_for(request.user, case_id, EVERYONE)
    return Response([exhibit_data(one) for one in all_exhibits().filter(case_id=case_id)])


class EvidenceList(generics.ListAPIView):
    """Items from every case this person belongs to, newest first, a page at a time."""

    serializer_class = ListedExhibitSerializer
    pagination_class = StandardPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = EvidenceFilter

    def get_queryset(self):
        mine = all_exhibits().select_related("case").filter(case__members__user=self.request.user)
        return mine.order_by("-created_at", "-pk")


@api_view(["GET"])
def exhibit_detail(request, exhibit_id):
    return Response(exhibit_data(exhibit_for(request.user, exhibit_id, EVERYONE)))


@api_view(["POST"])
@parser_classes([MultiPartParser])
def files(request, exhibit_id):
    exhibit = exhibit_for(request.user, exhibit_id, EVERYONE)
    file = services.add_file(exhibit, request.user, checked(FileInput, request)["file"])
    return Response(file_data(file), status=201)


@api_view(["POST"])
def outside_files(request, exhibit_id):
    exhibit = exhibit_for(request.user, exhibit_id, EVERYONE)
    file = services.add_outside_file(exhibit, request.user, **checked(OutsideFileInput, request))
    return Response(file_data(file), status=201)


@api_view(["POST"])
def hash_checks(request, file_id):
    file = file_for(request.user, file_id, EVERYONE)
    typed = {}
    if file.kind == DigitalFile.Kind.OUTSIDE:
        typed = checked(TypedHashInput, request)
    return Response(check_data(services.check_hash(file, request.user, **typed)), status=201)


@api_view(["GET"])
def file_link(request, file_id):
    file = file_for(request.user, file_id, EVERYONE)
    if not file.storage_key:
        raise Conflict("This file is kept outside CaseTrace.")
    return Response({"link": storage.make_link(file.case_id, file.storage_key, file.name)})


@api_view(["GET"])
def local_file(request, token):
    """Send a stored file. Used only when R2 is not set up."""
    link = storage.read_link(token)
    if link is None:
        raise NotFound("This link is too old. Open the page again.")
    get_case_for(request.user, link["case"], EVERYONE)
    kind = "application/octet-stream"
    try:
        file = storage.open_file(link["key"])
    except FileNotFoundError as error:
        raise NotFound("The stored file is missing. Tell the case manager.") from error
    return FileResponse(file, as_attachment=True, filename=link["name"], content_type=kind)


@api_view(["POST"])
def outcome(request, exhibit_id):
    exhibit_for(request.user, exhibit_id, EVERYONE)
    services.record_outcome(exhibit_id, request.user, **checked(OutcomeInput, request))
    return Response(exhibit_data(exhibit_for(request.user, exhibit_id, EVERYONE)))
