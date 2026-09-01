"""Identity API routes."""

from __future__ import annotations

from django.urls import path

from apps.identity.api.views import (
    CsrfBootstrapView,
    LoginView,
    LogoutView,
    MePreferencesView,
    MeView,
    SessionView,
    UserPreferencesDetailView,
)

urlpatterns = [
    path("auth/csrf/", CsrfBootstrapView.as_view(), name="auth-csrf"),
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/session/", SessionView.as_view(), name="auth-session"),
    path("me/", MeView.as_view(), name="me"),
    path("me/preferences/", MePreferencesView.as_view(), name="me-preferences"),
    path(
        "users/<int:user_id>/preferences/",
        UserPreferencesDetailView.as_view(),
        name="user-preferences-detail",
    ),
]
