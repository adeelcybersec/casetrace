"""Input checks that more than one app uses."""

from rest_framework import serializers


def required_text(message: str, max_length: int = 200) -> serializers.CharField:
    """Text that must not be empty. Spaces at both ends are removed."""
    return serializers.CharField(
        max_length=max_length,
        error_messages={"required": message, "blank": message, "null": message},
    )


def checked(serializer_class, request) -> dict:
    """Return the checked input, or stop with 400."""
    serializer = serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data


class SearchInput(serializers.Serializer):
    search = serializers.CharField(max_length=200, allow_blank=True, default="")


def search_text(request) -> str:
    serializer = SearchInput(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data["search"]
