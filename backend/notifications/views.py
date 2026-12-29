"""Addresses for the person's own notices. Nobody reads another person's notices."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.response import Response

from config.inputs import checked
from config.pagination import StandardPagination

from . import services
from .filters import NotificationFilter
from .serializers import NotificationSerializer, ReadInput


class NotificationList(generics.ListAPIView):
    """My notices, newest first, a page at a time, with how many are unread in all."""

    serializer_class = NotificationSerializer
    pagination_class = StandardPagination
    filter_backends = [DjangoFilterBackend]
    filterset_class = NotificationFilter

    def get_queryset(self):
        return services.notices_of(self.request.user)

    def list(self, request, *args, **kwargs):
        answer = super().list(request, *args, **kwargs)
        answer.data["unread"] = services.unread_count(request.user)
        return answer


@api_view(["POST"])
def read(request, notice_id):
    services.mark_read(request.user, [notice_id])
    return Response(status=204)


@api_view(["POST"])
def read_many(request):
    services.mark_read(request.user, checked(ReadInput, request).get("ids"))
    return Response(status=204)
