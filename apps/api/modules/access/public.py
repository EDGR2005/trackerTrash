"""Lo único que otros módulos pueden importar de Acceso."""

from .admin_roles import RoleScopedAdmin
from .models import User
from .permissions import IsAdminRole, IsManager, IsManagerOrAdmin, IsOperator

__all__ = ["User", "RoleScopedAdmin", "IsAdminRole", "IsManager", "IsManagerOrAdmin", "IsOperator"]
