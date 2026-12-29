"""The filters of the case list. An unknown state, category or priority is refused with 400."""

import django_filters
from django.db.models import Q

from .models import Case


class CaseFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="by_text", max_length=200)

    class Meta:
        model = Case
        fields = ["state", "category", "priority"]

    def by_text(self, found, name, value):
        matches = Q(number__icontains=value) | Q(title__icontains=value)
        matches |= Q(exhibits__serial_number__icontains=value)
        return found.filter(matches).distinct()
