"""The input that the handover addresses accept."""

from rest_framework import serializers

from config.inputs import required_text


class HandoverInput(serializers.Serializer):
    receiver = serializers.UUIDField(error_messages={"invalid": "Choose who will receive it."})
    purpose = required_text("Enter the purpose.")


class RejectionInput(serializers.Serializer):
    reason = required_text("Give a reason for the rejection.", max_length=500)
