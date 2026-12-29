from rest_framework import serializers

from .models import AuditEntry


class AuditEntrySerializer(serializers.ModelSerializer):
    actor = serializers.SerializerMethodField()
    case_number = serializers.CharField(source="case.number", default=None)

    class Meta:
        model = AuditEntry
        fields = ["id", "actor", "action", "summary", "case_id", "case_number", "at"]

    def get_actor(self, entry) -> str:
        return (entry.actor.name or entry.actor.email) if entry.actor else "System"


def entry_data(entry) -> dict:
    return AuditEntrySerializer(entry).data
