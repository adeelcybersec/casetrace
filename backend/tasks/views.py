"""Addresses for tasks. Each view checks access and input, then calls one service."""

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response

from cases.permissions import EVERYONE, PLANNERS, get_case_for
from config.inputs import checked

from . import services
from .models import Task
from .serializers import TaskInput, TaskUpdateInput, task_data


@api_view(["GET", "POST"])
def tasks(request, case_id):
    if request.method == "POST":
        get_case_for(request.user, case_id, PLANNERS)
        task = services.create_task(case_id, request.user, **checked(TaskInput, request))
        return Response(task_data(task), status=201)
    case = get_case_for(request.user, case_id, EVERYONE)
    found = case.tasks.select_related("case", "assignee").order_by("status", "deadline", "pk")
    return Response([task_data(one) for one in found])


@api_view(["POST"])
def task_detail(request, task_id):
    task = get_object_or_404(Task, pk=task_id)
    case = get_case_for(request.user, task.case_id, EVERYONE)
    fields = checked(TaskUpdateInput, request)
    task = services.update_task(task_id, request.user, my_role=case.my_role, **fields)
    return Response(task_data(task))
