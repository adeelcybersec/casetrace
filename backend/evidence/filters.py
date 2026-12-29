"""The filters of the evidence list. An unknown type is refused with 400."""

import django_filters
from django.db.models import Q

from .models import Exhibit
from .serializers import KINDS


class EvidenceFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="by_text", max_length=200)
    kind = django_filters.ChoiceFilter(choices=[(kind, kind) for kind in KINDS])

    class Meta:
        model = Exhibit
        fields = ["kind"]

    def by_text(self, found, name, value):
        matches = Q(number__icontains=value) | Q(serial_number__icontains=value)
        matches |= Q(make_model__icontains=value) | Q(case__number__icontains=value)
        return found.filter(matches)
