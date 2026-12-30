from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm

from . import services
from .models import AuthToken, User


class AccessUserCreationForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = ("username",)


class AccessUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


@admin.register(User)
class AccessUserAdmin(UserAdmin):
    form = AccessUserChangeForm
    add_form = AccessUserCreationForm
    list_display = ("username", "first_name", "last_name", "role", "is_active", "must_change_password", "locked_until")
    list_filter = ("role", "is_active", "must_change_password")
    readonly_fields = ("failed_login_attempts",)
    fieldsets = UserAdmin.fieldsets + (
        ("Rol y seguridad", {"fields": ("role", "must_change_password", "failed_login_attempts", "locked_until")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (("Rol", {"fields": ("role",)}),)
    actions = ["reset_temporary_password", "unlock_accounts"]

    @admin.action(description="Restablecer contraseña (temporal; deberá cambiarla al entrar)", permissions=["change"])
    def reset_temporary_password(self, request, queryset):
        for user in queryset:
            if user.pk == request.user.pk:
                self.message_user(request, "No puedes restablecer tu propia contraseña aquí: usa el cambio de contraseña.",
                                  messages.WARNING)
                continue
            temporary = services.reset_password_temporary(user)
            self.log_change(request, user, "Contraseña restablecida (temporal)")
            self.message_user(
                request,
                f"{user.username}: contraseña temporal {temporary}. Se muestra una sola vez; entrégala en persona.",
                messages.SUCCESS,
            )

    @admin.action(description="Desbloquear cuentas", permissions=["change"])
    def unlock_accounts(self, request, queryset):
        for user in queryset:
            services.unlock(user)
            self.log_change(request, user, "Cuenta desbloqueada")
        self.message_user(request, f"{queryset.count()} cuenta(s) desbloqueada(s).", messages.SUCCESS)


@admin.register(AuthToken)
class AuthTokenAdmin(admin.ModelAdmin):
    """Solo consulta: muestra quién tiene sesión abierta. La huella no sirve para iniciar sesión."""

    list_display = ("user", "created")
    list_filter = ("created",)
    readonly_fields = ("key_hash", "user", "created")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
