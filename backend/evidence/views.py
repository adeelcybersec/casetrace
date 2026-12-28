"""Addresses for exhibits and files. Each view checks access and input, then calls one service."""

from django.db.models import Prefetch
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, parser_classes, throttle_classes
from rest_framework.exceptions import NotFound
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.throttling import UserRateThrottle

from cases.permissions import EVERYONE, WORKERS, get_case_for
from config.errors import Conflict
from config.inputs import checked

from . import services, storage
from .demo import make_demo
from .examination import examine_file, recover_file, search_file
from .indicators import linked_indicators
from .models import DigitalFile, Examination, Exhibit
from .overview import files_to_examine, open_cases, open_items
from .quick_check import check_upload, sample_path
from .serializers import (
    DemoInput,
    ExhibitInput,
    FileInput,
    OutcomeInput,
    OutsideFileInput,
    RecoverInput,
    TypedHashInput,
    WordsInput,
    check_data,
    examination_data,
    exhibit_data,
    file_data,
    quick_check_data,
)
from .timeline import case_timeline


def all_exhibits():
    parts = ("files__registered_by", "files__hash_checks__checked_by")
    # A result can be large, and a list of items needs only its summary.
    short = Examination.objects.defer("result").order_by("pk")
    examinations = Prefetch("files__examinations", queryset=short)
    found = Exhibit.objects.select_related("holder").prefetch_related(*parts, examinations)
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
        get_case_for(request.user, case_id, WORKERS)
        exhibit = services.register_exhibit(case_id, request.user, **checked(ExhibitInput, request))
        return Response(exhibit_data(exhibit), status=201)
    get_case_for(request.user, case_id, EVERYONE)
    return Response([exhibit_data(one) for one in all_exhibits().filter(case_id=case_id)])


@api_view(["GET"])
def exhibit_detail(request, exhibit_id):
    return Response(exhibit_data(exhibit_for(request.user, exhibit_id, EVERYONE)))


@api_view(["POST"])
@parser_classes([MultiPartParser])
def files(request, exhibit_id):
    exhibit = exhibit_for(request.user, exhibit_id, WORKERS)
    file = services.add_file(exhibit, request.user, checked(FileInput, request)["file"])
    return Response(file_data(file), status=201)


@api_view(["POST"])
def outside_files(request, exhibit_id):
    exhibit = exhibit_for(request.user, exhibit_id, WORKERS)
    file = services.add_outside_file(exhibit, request.user, **checked(OutsideFileInput, request))
    return Response(file_data(file), status=201)


@api_view(["POST"])
def hash_checks(request, file_id):
    file = file_for(request.user, file_id, EVERYONE)
    typed = {}
    if file.kind == DigitalFile.Kind.OUTSIDE:
        get_case_for(request.user, file.case_id, WORKERS)
        typed = checked(TypedHashInput, request)
    return Response(check_data(services.check_hash(file, request.user, **typed)), status=201)


@api_view(["GET", "POST"])
def examination(request, file_id):
    if request.method == "POST":
        file = file_for(request.user, file_id, WORKERS)
        return Response(examination_data(examine_file(file, request.user)), status=201)
    file = file_for(request.user, file_id, EVERYONE)
    last = file.examinations.order_by("pk").last()
    if last is None:
        raise Conflict("This file was not examined yet.")
    last.file = file  # it already knows the case and the role of this person
    return Response(examination_data(last))


@api_view(["POST"])
def search(request, file_id):
    file = file_for(request.user, file_id, EVERYONE)
    return Response(search_file(file, checked(WordsInput, request)["words"]))


@api_view(["GET"])
def examinations(request):
    user = request.user
    places = {"items": open_items(user), "cases": open_cases(user)}
    return Response(places | {"files": files_to_examine(user)})


class QuickCheckLimit(UserRateThrottle):
    """Everyone with an account may check files, so we limit how many checks one person starts."""

    scope = "quick-check"
    rate = "10/min"


@api_view(["POST"])
@parser_classes([MultiPartParser])
@throttle_classes([QuickCheckLimit])
def quick_checks(request):
    """Every person with an account may check a file. It is not evidence, so no case is needed."""
    return Response(quick_check_data(check_upload(checked(FileInput, request)["file"])))


@api_view(["GET"])
def sample(request, name):
    kind = "application/octet-stream"
    file = sample_path(name).open("rb")
    return FileResponse(file, as_attachment=True, filename=name, content_type=kind)


@api_view(["POST"])
def demo(request):
    case, complete = make_demo(request.user, **checked(DemoInput, request))
    return Response({"case_id": case.pk, "complete": complete}, status=201)


@api_view(["GET"])
def indicators(request, case_id):
    get_case_for(request.user, case_id, EVERYONE)
    return Response(linked_indicators(case_id, request.user))


@api_view(["GET"])
def timeline(request, case_id):
    get_case_for(request.user, case_id, EVERYONE)
    return Response(case_timeline(case_id))


@api_view(["POST"])
def recoveries(request, file_id):
    file = file_for(request.user, file_id, WORKERS)
    recovered = recover_file(file, request.user, **checked(RecoverInput, request))
    return Response(file_data(recovered), status=201)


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
        raise NotFound("The stored file is missing. Tell the case lead.") from error
    return FileResponse(file, as_attachment=True, filename=link["name"], content_type=kind)


@api_view(["POST"])
def outcome(request, exhibit_id):
    exhibit_for(request.user, exhibit_id, EVERYONE)
    services.record_outcome(exhibit_id, request.user, **checked(OutcomeInput, request))
    return Response(exhibit_data(exhibit_for(request.user, exhibit_id, EVERYONE)))
