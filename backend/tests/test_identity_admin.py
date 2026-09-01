"""Tests for Django Admin integration of identity."""

from __future__ import annotations

import pytest
from django.contrib.admin.sites import AdminSite
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import RequestFactory
from django.urls import reverse

from apps.identity.admin import UserAdmin, UserAdminForm
from apps.identity.constants import FunctionalRole
from apps.identity.models import User


@pytest.mark.django_db
def test_regular_user_cannot_access_admin_site(make_user, django_client) -> None:
    user = make_user(username="plainuser")
    django_client.force_login(user)

    response = django_client.get("/admin/")

    assert response.status_code == 302
    assert "login" in response.url


@pytest.mark.django_db
def test_super_admin_can_open_user_changelist(make_user, django_client) -> None:
    super_admin = make_user(username="root", functional_role=FunctionalRole.SUPER_ADMIN)
    django_client.force_login(super_admin)

    response = django_client.get("/admin/identity/user/")

    assert response.status_code == 200


@pytest.mark.django_db
def test_account_creation_requires_email() -> None:
    with pytest.raises(ValueError, match="Email is required."):
        User.objects.create_user(username="noemail", email="", password="pass")


@pytest.mark.django_db
def test_admin_cannot_assign_administrative_roles(make_user) -> None:
    admin = make_user(username="limitedadmin", functional_role=FunctionalRole.ADMIN)
    form = UserAdminForm(actor=admin)
    form.cleaned_data = {"functional_role": FunctionalRole.ADMIN}

    with pytest.raises(ValidationError):
        form.clean_functional_role()


@pytest.mark.django_db
def test_super_admin_can_assign_admin_role(make_user) -> None:
    super_admin = make_user(username="root", functional_role=FunctionalRole.SUPER_ADMIN)
    form = UserAdminForm(actor=super_admin)
    form.cleaned_data = {"functional_role": FunctionalRole.ADMIN}

    assert form.clean_functional_role() == FunctionalRole.ADMIN


@pytest.mark.django_db
def test_admin_module_permission_requires_application_admin(make_user) -> None:
    regular = make_user(username="regular")
    admin = make_user(username="staffadmin", functional_role=FunctionalRole.ADMIN)
    site = AdminSite()
    model_admin = UserAdmin(User, site)

    anonymous_request = RequestFactory().get(reverse("admin:index"))
    anonymous_request.user = AnonymousUser()
    regular_request = RequestFactory().get(reverse("admin:index"))
    regular_request.user = regular
    admin_request = RequestFactory().get(reverse("admin:index"))
    admin_request.user = admin

    assert model_admin.has_module_permission(anonymous_request) is False
    assert model_admin.has_module_permission(regular_request) is False
    assert model_admin.has_module_permission(admin_request) is True


@pytest.mark.django_db
def test_only_super_admin_may_add_users(make_user) -> None:
    admin = make_user(username="staffadmin", functional_role=FunctionalRole.ADMIN)
    super_admin = make_user(username="root", functional_role=FunctionalRole.SUPER_ADMIN)
    site = AdminSite()
    model_admin = UserAdmin(User, site)
    admin_request = RequestFactory().get("/admin/identity/user/add/")
    admin_request.user = admin
    super_request = RequestFactory().get("/admin/identity/user/add/")
    super_request.user = super_admin

    assert model_admin.has_add_permission(admin_request) is False
    assert model_admin.has_add_permission(super_request) is True


@pytest.mark.django_db
def test_save_model_blocks_admin_promotion_by_non_super_admin(make_user) -> None:
    admin = make_user(username="limitedadmin", functional_role=FunctionalRole.ADMIN)
    target = User(username="target", email="target@example.com")
    target.functional_role = FunctionalRole.ADMIN
    site = AdminSite()
    model_admin = UserAdmin(User, site)
    request = RequestFactory().get("/admin/identity/user/add/")
    request.user = admin
    form = UserAdminForm(instance=target, actor=admin)

    with pytest.raises(PermissionDenied):
        model_admin.save_model(request, target, form, change=False)
