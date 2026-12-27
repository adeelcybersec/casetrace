"""What a person sees first: their open cases and what is waiting for them."""

from django.db.models import Q

from .models import Case


def cases_of(user):
    """Only the cases this person belongs to, newest first."""
    mine = Case.objects.filter(members__user=user)
    return mine.prefetch_related("members__user", "exhibits").order_by("-pk")


def search_cases(user, search: str):
    matches = Q(number__icontains=search) | Q(title__icontains=search)
    matches |= Q(exhibits__serial_number__icontains=search)
    return cases_of(user).filter(matches).distinct()
