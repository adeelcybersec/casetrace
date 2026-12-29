from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    read = serializers.SerializerMethodField()

    class Meta:
        model = Notification
        fields = ["id", "kind", "text", "link", "created_at", "read"]

    def get_read(self, notice) -> bool:
        return notice.read_at is not None


class ReadInput(serializers.Serializer):
    """No ids: all of them."""

    ids = serializers.ListField(child=serializers.IntegerField(), max_length=200, required=False)
