"""Addresses for reports. Each view checks access and input, then calls one service."""

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from cases.permissions import EVERYONE, REVIEWER_ONLY, WORKERS, get_case_for
from config.errors import Conflict
from config.inputs import checked
from evidence import storage
from evidence.services import hashes_match
from export.checkpoints import check_record

from . import services
from .models import Report
from .serializers import CommentInput, DraftInput, report_data


def report_for(user, report_id, roles) -> Report:
    report = get_object_or_404(Report.objects.select_related("case", "author"), pk=report_id)
    get_case_for(user, report.case_id, roles)
    return report


@api_view(["GET", "POST"])
def reports(request, case_id):
    if request.method == "POST":
        get_case_for(request.user, case_id, WORKERS)
        return Response(report_data(services.start_version(case_id, request.user)), status=201)
    case = get_case_for(request.user, case_id, EVERYONE)
    return Response([report_data(one) for one in case.reports.order_by("version")])


@api_view(["GET", "PUT"])
def report_detail(request, report_id):
    report = report_for(request.user, report_id, EVERYONE)
    if request.method == "PUT":
        get_case_for(request.user, report.case_id, WORKERS)
        services.save_draft(report_id, request.user, **checked(DraftInput, request))
        return Response(report_data(report_for(request.user, report_id, EVERYONE)))
    checks = {
        "custody_unchanged": check_record(report.case_id)["valid"],
        "hashes_match": hashes_match(report.case_id),
        "not_author": not services.wrote_any_version(request.user, report.case_id),
    }
    return Response(report_data(report) | {"checks": checks})


@api_view(["POST"])
def send(request, report_id):
    report_for(request.user, report_id, WORKERS)
    services.send_for_review(report_id, request.user)
    return Response(report_data(report_for(request.user, report_id, EVERYONE)))


@api_view(["POST"])
def approve(request, report_id):
    report_for(request.user, report_id, REVIEWER_ONLY)
    services.approve_report(report_id, request.user)
    return Response(report_data(report_for(request.user, report_id, EVERYONE)))


@api_view(["POST"])
def return_to_author(request, report_id):
    report_for(request.user, report_id, REVIEWER_ONLY)
    comment = checked(CommentInput, request)["comment"]
    services.return_report(report_id, request.user, comment)
    return Response(report_data(report_for(request.user, report_id, EVERYONE)))


@api_view(["GET"])
def pdf(request, report_id):
    report = report_for(request.user, report_id, EVERYONE)
    if not report.pdf_key:
        raise Conflict("Only an approved report has a PDF.")
    name = f"{report.case.number}-report-v{report.version}.pdf"
    return Response({"link": storage.make_link(report.case_id, report.pdf_key, name)})
