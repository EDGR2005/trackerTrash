from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm

from . import services
from .admin_roles import RoleScopedAdmin
from .models import AuthToken, User

ADMIN_ONLY = (User.Role.ADMIN,)


class AccessUserCreationForm(AdminUserCreationForm):
    class Meta(AdminUserCreationForm.Meta):
        model = User
        fields = ("username",)


class AccessUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


@admin.register(User)
class AccessUserAdmin(RoleScopedAdmin, UserAdmin):
    """
    Cuentas del personal, solo para administradores. Desde aquí se crean gestores y operadores, nunca otros
    administradores (esas cuentas se crean y se recuperan desde la consola del servidor) y no se borra nada:
    una cuenta de baja se desactiva para conservar su historial.
    """

    view_roles = ADMIN_ONLY
    change_roles = ADMIN_ONLY
    form = AccessUserChangeForm
    add_form = AccessUserCreationForm
    list_display = ("username", "first_name", "last_name", "role", "is_active", "must_change_password", "locked_until")
    list_filter = ("role", "is_active", "must_change_password")
    # Sin la sección de permisos de Django: el rol es lo único que decide qué puede hacer una cuenta.
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Datos personales", {"fields": ("first_name", "last_name", "email")}),
        ("Estado", {"fields": ("is_active",)}),
        ("Rol y seguridad", {"fields": ("role", "must_change_password", "failed_login_attempts", "locked_until")}),
        ("Fechas", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": ("username", "usable_password", "password1", "password2")}),
                     ("Rol", {"fields": ("role",)}))
    actions = ["reset_temporary_password", "unlock_accounts"]

    def has_delete_permission(self, request, obj=None) -> bool:
        return False

    def has_change_permission(self, request, obj=None) -> bool:
        if not super().has_change_permission(request, obj):
            return False
        # Las cuentas de otros administradores no se tocan desde el panel.
        return obj is None or obj.role != User.Role.ADMIN or obj.pk == request.user.pk

    def get_readonly_fields(self, request, obj=None):
        readonly = ("failed_login_attempts", "last_login", "date_joined")
        return readonly + ("role",) if obj is not None and obj.role == User.Role.ADMIN else readonly

    def formfield_for_choice_field(self, db_field, request, **kwargs):
        if db_field.name == "role":
            kwargs["choices"] = [c for c in User.Role.choices if c[0] != User.Role.ADMIN]
        return super().formfield_for_choice_field(db_field, request, **kwargs)

    @admin.action(description="Restablecer contraseña (temporal; deberá cambiarla al entrar)", permissions=["change"])
    def reset_temporary_password(self, request, queryset):
        for user in queryset:
            if user.role == User.Role.ADMIN:
                self.message_user(request, f"{user.username}: las cuentas de administrador se restablecen desde la consola.",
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
        done = 0
        for user in queryset.exclude(role=User.Role.ADMIN):
            services.unlock(user)
            self.log_change(request, user, "Cuenta desbloqueada")
            done += 1
        self.message_user(request, f"{done} cuenta(s) desbloqueada(s).", messages.SUCCESS)


@admin.register(AuthToken)
class AuthTokenAdmin(RoleScopedAdmin, admin.ModelAdmin):
    """Solo consulta: muestra quién tiene sesión abierta. La huella no sirve para iniciar sesión."""

    view_roles = ADMIN_ONLY
    change_roles = ()
    list_display = ("user", "created")
    list_filter = ("created",)
    readonly_fields = ("key_hash", "user", "created")
