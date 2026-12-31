from .models import User


class RoleScopedAdmin:
    """
    Reparte el panel de Django por rol, sin depender de grupos ni de permisos sueltos por usuario.
    `view_roles` ven el modelo; `change_roles` lo crean, editan y borran. Sin rol permitido, el modelo ni aparece.
    Va antes de `ModelAdmin` en la herencia, también en los inlines.
    """

    view_roles: tuple[str, ...] = (User.Role.MANAGER,)
    change_roles: tuple[str, ...] = (User.Role.MANAGER,)

    @staticmethod
    def _role(request) -> str | None:
        user = request.user
        return user.role if user.is_authenticated else None

    def has_module_permission(self, request) -> bool:
        return self._role(request) in self.view_roles

    def has_view_permission(self, request, obj=None) -> bool:
        return self._role(request) in self.view_roles

    def has_add_permission(self, request, obj=None) -> bool:
        return self._role(request) in self.change_roles

    def has_change_permission(self, request, obj=None) -> bool:
        return self._role(request) in self.change_roles

    def has_delete_permission(self, request, obj=None) -> bool:
        return self._role(request) in self.change_roles
