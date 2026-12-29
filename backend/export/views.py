"""Addresses for closing a case and downloading the signed file."""

from django.http import HttpResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response

from cases.permissions import EVERYONE, MANAGER_ONLY, get_case_for
from cases.serializers import case_data

from . import services
from .signing import fingerprint


@api_view(["GET"])
def closing(request, case_id):
    case = get_case_for(request.user, case_id, MANAGER_ONLY)
    return Response({"conditions": services.closing_checks(case), "fingerprint": fingerprint()})


@api_view(["POST"])
def close(request, case_id):
    get_case_for(request.user, case_id, MANAGER_ONLY)
    services.close_case(case_id, request.user)
    return Response(case_data(get_case_for(request.user, case_id, EVERYONE)))


@api_view(["GET"])
def export(request, case_id):
    case = get_case_for(request.user, case_id, MANAGER_ONLY)
    answer = HttpResponse(services.build_export(case_id), content_type="application/zip")
    answer["Content-Disposition"] = f'attachment; filename="{case.number}.zip"'
    return answer
