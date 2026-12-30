"""Lo único que otros módulos pueden importar de Acceso."""
from .models import User
from .permissions import IsAdminRole, IsOperator

__all__ = ["User", "IsAdminRole", "IsOperator"]
