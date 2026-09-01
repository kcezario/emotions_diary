"""Django Admin integration for identity."""

from __future__ import annotations

from django import forms
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.core.exceptions import PermissionDenied

from apps.identity.constants import FunctionalRole
from apps.identity.models import User, UserHistoricalEditingPolicy, UserPreference


class UserAdminForm(forms.ModelForm):
    class Meta:
        model = User
        fields = "__all__"

    def clean_functional_role(self) -> str:
        role = self.cleaned_data["functional_role"]
        actor = self._actor
        if role in {FunctionalRole.ADMIN, FunctionalRole.SUPER_ADMIN}:
            if actor.functional_role != FunctionalRole.SUPER_ADMIN:
                raise forms.ValidationError(
                    "Only a super_admin may assign administrative roles."
                )
        return role

    def __init__(self, *args, actor: User | None = None, **kwargs) -> None:
        self._actor = actor
        super().__init__(*args, **kwargs)


class UserPreferenceInline(admin.StackedInline):
    model = UserPreference
    can_delete = False
    extra = 0
    readonly_fields = ("revision",)


class UserHistoricalEditingPolicyInline(admin.StackedInline):
    model = UserHistoricalEditingPolicy
    can_delete = False
    extra = 0


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    form = UserAdminForm
    inlines = (UserPreferenceInline, UserHistoricalEditingPolicyInline)
    ordering = ("username",)
    list_display = ("username", "email", "functional_role", "is_active", "is_staff")
    list_filter = ("functional_role", "is_active", "is_staff")
    search_fields = ("username", "email")
    readonly_fields = ("last_login", "date_joined")
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Contact", {"fields": ("email", "whatsapp")}),
        (
            "Authorization",
            {
                "fields": (
                    "functional_role",
                    "is_active",
                    "is_staff",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "whatsapp",
                    "functional_role",
                    "password1",
                    "password2",
                    "is_active",
                    "is_staff",
                ),
            },
        ),
    )

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if obj is None:
            return form

        class RequestBoundUserAdminForm(form):
            def __init__(self, *args, **inner_kwargs):
                inner_kwargs["actor"] = request.user
                super().__init__(*args, **inner_kwargs)

        return RequestBoundUserAdminForm

    def has_module_permission(self, request) -> bool:
        return request.user.is_authenticated and request.user.is_application_admin

    def has_view_permission(self, request, obj=None) -> bool:
        return self.has_module_permission(request)

    def has_add_permission(self, request) -> bool:
        return (
            request.user.is_authenticated
            and request.user.functional_role == FunctionalRole.SUPER_ADMIN
        )

    def has_change_permission(self, request, obj=None) -> bool:
        if not self.has_module_permission(request):
            return False
        if obj is None:
            return True
        if request.user.functional_role == FunctionalRole.SUPER_ADMIN:
            return True
        return obj.pk == request.user.pk

    def has_delete_permission(self, request, obj=None) -> bool:
        return (
            request.user.is_authenticated
            and request.user.functional_role == FunctionalRole.SUPER_ADMIN
        )

    def get_inlines(self, request, obj=None):
        if obj is None:
            return []
        return super().get_inlines(request, obj)

    def save_model(self, request, obj, form, change) -> None:
        if (
            obj.functional_role in {FunctionalRole.ADMIN, FunctionalRole.SUPER_ADMIN}
            and request.user.functional_role != FunctionalRole.SUPER_ADMIN
        ):
            raise PermissionDenied(
                "Only a super_admin may assign administrative roles."
            )
        if obj.functional_role == FunctionalRole.ADMIN and not obj.is_staff:
            obj.is_staff = True
        super().save_model(request, obj, form, change)
