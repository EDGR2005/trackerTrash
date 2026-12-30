"""
Backend de autenticación con bloqueo por cuenta.

Se usa tanto en la API como en el panel /admin/, porque ambos pasan por `authenticate()`.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.core.exceptions import PermissionDenied

from . import lockout


class LockoutBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        if username is None:
            username = kwargs.get(UserModel.USERNAME_FIELD)
        if username is None or password is None:
            return None

        user = UserModel._default_manager.filter(**{UserModel.USERNAME_FIELD: username}).first()
        if user is not None and lockout.is_locked(user):
            raise PermissionDenied  # detiene la autenticación aunque la contraseña sea correcta

        # Se llama siempre, existan o no el usuario: así tarda lo mismo y no revela qué cuentas existen.
        result = super().authenticate(request, username=username, password=password, **kwargs)
        if user is not None:
            if result is None:
                lockout.register_failure(user.pk)
            else:
                lockout.reset(user)
        return result
