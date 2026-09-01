"""Authentication and identity API views."""

from __future__ import annotations

import logging

from django.contrib.auth import authenticate, login, logout
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.identity.api.serializers import (
    LoginSerializer,
    SessionSerializer,
    UserPreferenceSerializer,
    UserSerializer,
)
from apps.identity.constants import FunctionalRole
from apps.identity.models import User, UserPreference
from apps.identity.validators import normalize_username
from common.security.owner_scoping import (
    get_owned_one_to_one_for_actor,
    log_super_admin_cross_access,
)
from common.security.throttling import (
    LoginRateLimitExceeded,
    enforce_login_throttle,
    record_failed_login,
)

logger = logging.getLogger(__name__)

INVALID_CREDENTIALS_MESSAGE = "Invalid credentials."


def _client_ip(request: Request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


class CsrfBootstrapView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @method_decorator(ensure_csrf_cookie)
    def get(self, request: Request) -> Response:
        return Response({"detail": "CSRF cookie set."})


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request: Request) -> Response:
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        username = normalize_username(serializer.validated_data["username"])
        password = serializer.validated_data["password"]
        origin_ip = _client_ip(request)

        try:
            enforce_login_throttle(origin_ip=origin_ip, username=username)
        except LoginRateLimitExceeded:
            return Response(
                {"detail": "Too many login attempts. Try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        user = authenticate(request, username=username, password=password)
        if user is None or not user.is_active:
            record_failed_login(origin_ip=origin_ip, username=username)
            logger.info(
                "Failed login attempt",
                extra={"origin_ip": origin_ip, "username": username},
            )
            return Response(
                {"detail": INVALID_CREDENTIALS_MESSAGE},
                status=status.HTTP_400_BAD_REQUEST,
            )

        login(request, user)
        preferences = user.preferences
        payload = SessionSerializer(
            {"user": user, "preferences": preferences},
        ).data
        return Response(payload, status=status.HTTP_200_OK)


class LogoutView(APIView):
    def post(self, request: Request) -> Response:
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SessionView(APIView):
    def get(self, request: Request) -> Response:
        user: User = request.user
        preferences = user.preferences
        payload = SessionSerializer(
            {"user": user, "preferences": preferences},
        ).data
        return Response(payload)


class MeView(APIView):
    def get(self, request: Request) -> Response:
        return Response(UserSerializer(request.user).data)


class MePreferencesView(APIView):
    def get(self, request: Request) -> Response:
        preferences = get_owned_one_to_one_for_actor(
            UserPreference,
            request.user,
        )
        log_super_admin_cross_access(
            request.user,
            preferences.user_id,
            "preferences.read",
        )
        return Response(UserPreferenceSerializer(preferences).data)

    def patch(self, request: Request) -> Response:
        preferences = get_owned_one_to_one_for_actor(
            UserPreference,
            request.user,
        )
        if "functional_role" in request.data:
            return Response(status=status.HTTP_400_BAD_REQUEST)
        serializer = UserPreferenceSerializer(
            preferences,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(revision=preferences.revision + 1)
        log_super_admin_cross_access(
            request.user,
            preferences.user_id,
            "preferences.update",
        )
        return Response(UserPreferenceSerializer(preferences).data)


class UserPreferencesDetailView(APIView):
    """Explicit owner-scoped read path, including super-admin cross-user access."""

    def get(self, request: Request, user_id: int) -> Response:
        actor: User = request.user
        if actor.functional_role == FunctionalRole.SUPER_ADMIN:
            preferences = get_object_or_404(UserPreference, user_id=user_id)
            log_super_admin_cross_access(
                actor,
                preferences.user_id,
                "preferences.read.cross_user",
            )
            return Response(UserPreferenceSerializer(preferences).data)
        if actor.pk != user_id:
            get_object_or_404(UserPreference, user_id=user_id, user=actor)
        preferences = actor.preferences
        return Response(UserPreferenceSerializer(preferences).data)
