"""Root URL configuration."""

from __future__ import annotations

from django.contrib import admin
from django.urls import include, path

from common.http.health import health

urlpatterns = [
    path("health/", health, name="health"),
    path("admin/", admin.site.urls),
    path("api/v1/", include("apps.identity.api.urls")),
]
