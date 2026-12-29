"""The audit log screen. Only an administrator reads the whole log, and nobody can change it."""

from rest_framework import generics

from accounts.views import require_administrator
from config.pagination import AuditPagination

from .serializers import AuditEntrySerializer
from .services import entries


class AuditLog(generics.ListAPIView):
    serializer_class = AuditEntrySerializer
    pagination_class = AuditPagination

    def get_queryset(self):
        require_administrator(self.request.user)
        return entries()
