from rest_framework.permissions import BasePermission

from shared.errors import AppError

from .models import User


def _has_role(request, role: str) -> bool:
    user = request.user
    if not (user and user.is_authenticated and user.role == role):
        return False
    if user.must_change_password:
        # El cliente debe llevar a la persona a cambiar su contraseña antes de seguir.
        raise AppError("Debes cambiar tu contraseña antes de continuar", "password_change_required")
    return True


class IsOperator(BasePermission):
    message = "Solo los operadores pueden hacer esto."

    def has_permission(self, request, view) -> bool:
        return _has_role(request, User.Role.OPERATOR)


class IsAdminRole(BasePermission):
    message = "Solo los administradores pueden hacer esto."

    def has_permission(self, request, view) -> bool:
        return _has_role(request, User.Role.ADMIN)
