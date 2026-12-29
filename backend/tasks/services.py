"""Rules for investigation tasks."""

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import PermissionDenied, ValidationError

from cases.models import Case, CaseMember, Role
from audit.services import record
from cases.permissions import lock_case, require_state
from notifications.services import notify

from .models import Task


@transaction.atomic
def create_task(case_id, creator, *, assignee, **fields) -> Task:
    case = lock_case(case_id)
    require_state(case, Case.State.OPEN)
    member = CaseMember.objects.filter(case=case, user_id=assignee).first()
    if member is None or member.role == Role.MANAGER:
        raise ValidationError({"assignee": "Choose an investigator or analyst of this case."})
    task = Task.objects.create(case=case, created_by=creator, assignee_id=assignee, **fields)
    record(creator, "TASK_CREATED", f"Task given to {member.user.name}: {task.title}", case.pk)
    if member.user_id != creator.pk:
        text = f"{creator.name} gave you a task in {case.number}: {task.title}"
        notify(member.user, "TASK_ASSIGNED", text, f"/cases/{case.pk}")
    return task


@transaction.atomic
def update_task(task_id, user, *, status, method, tool, my_role) -> Task:
    """Only the assignee or the case manager may move a task."""
    task = Task.objects.get(pk=task_id)
    require_state(lock_case(task.case_id), Case.State.OPEN)
    task = Task.objects.get(pk=task_id)  # read again, now that the case is locked
    if task.assignee_id != user.pk and my_role != Role.MANAGER:
        raise PermissionDenied("Only the person doing this task or the case manager can change it.")
    task.status, task.method, task.tool = status, method, tool
    task.done_at = timezone.now() if status == Task.Status.DONE else None
    task.save()
    record(
        user,
        "TASK_UPDATED",
        f"Task {task.status.replace('_', ' ').lower()}: {task.title}",
        task.case_id,
    )
    return task


def open_tasks_of(user):
    """Tasks of this person that are not done, the nearest deadline first."""
    waiting = Task.objects.filter(assignee=user).exclude(status=Task.Status.DONE)
    return waiting.select_related("case", "assignee").order_by("deadline", "pk")
