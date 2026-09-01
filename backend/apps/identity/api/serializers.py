"""DRF serializers for identity and authentication."""

from __future__ import annotations

from rest_framework import serializers

from apps.identity.constants import LanguageCode
from apps.identity.models import User, UserPreference


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=32)
    password = serializers.CharField(trim_whitespace=False)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "whatsapp", "functional_role")
        read_only_fields = fields


class UserPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPreference
        fields = (
            "language_code",
            "timezone",
            "day_boundary_time",
            "preferred_round_limit",
            "revision",
        )
        read_only_fields = ("revision",)

    def validate_language_code(self, value: str) -> str:
        if value not in LanguageCode.values:
            raise serializers.ValidationError("Unsupported language code.")
        return value

    def validate_preferred_round_limit(self, value: int) -> int:
        if value < 1:
            raise serializers.ValidationError("Round limit must be positive.")
        return value


class SessionSerializer(serializers.Serializer):
    user = UserSerializer()
    preferences = UserPreferenceSerializer()
