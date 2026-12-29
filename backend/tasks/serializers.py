"""The input that the task addresses accept, and the data they return."""

from rest_framework import serializers

from accounts.serializers import person_data
from cases.models import Case
from config.inputs import required_text

from .models import Task


class TaskInput(serializers.Serializer):
    title = required_text("Enter what must be done.")
    details = serializers.CharField(max_length=5000, allow_blank=True, default="")
    assignee = serializers.UUIDField(error_messages={"invalid": "Choose a person."})
    priority = serializers.ChoiceField(choices=Case.Priority.choices, default=Case.Priority.MEDIUM)
    deadline = serializers.DateField(error_messages={"invalid": "Enter a date."})


class TaskUpdateInput(serializers.Serializer):
    status = serializers.ChoiceField(choices=Task.Status.choices)
    method = serializers.CharField(max_length=5000, allow_blank=True, default="")
    tool = serializers.CharField(max_length=200, allow_blank=True, default="")


def task_data(task: Task) -> dict:
    return {
        "id": task.pk,
        "case_id": task.case_id,
        "case_number": task.case.number,
        "title": task.title,
        "details": task.details,
        "assignee": person_data(task.assignee),
        "priority": task.priority,
        "deadline": task.deadline,
        "status": task.status,
        "method": task.method,
        "tool": task.tool,
        "created_at": task.created_at,
        "done_at": task.done_at,
    }
