"""Casos de uso de Acceso: sesión, cambio de contraseña y contraseñas temporales."""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from shared.errors import AppError

from . import lockout
from .models import AuthToken, User
from .tokens import hash_token, new_token

# Sin caracteres que se confunden al leerlos (0/O, 1/l/I).
_TEMP_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"


def _locked_error(user: User) -> AppError:
    return AppError(
        f"Cuenta bloqueada temporalmente por demasiados intentos. Intenta de nuevo en {lockout.minutes_left(user)} min "
        "o pide a un administrador que la desbloquee.",
        "locked",
    )


def _issue_token(user: User) -> tuple[str, datetime]:
    """Crea una sesión y devuelve el token en claro, que no se vuelve a poder consultar."""
    raw = new_token()
    token = AuthToken.objects.create(key_hash=hash_token(raw), user=user)
    return raw, token.created + timedelta(hours=settings.TOKEN_TTL_HOURS)


def revoke_all_tokens(user: User) -> None:
    AuthToken.objects.filter(user=user).delete()


def login(username: str, password: str) -> tuple[str, User, datetime]:
    """Inicia una sesión nueva y cierra las anteriores del mismo usuario."""
    existing = User.objects.filter(username=username).first()
    if existing is not None and lockout.is_locked(existing):
        raise _locked_error(existing)

    user = authenticate(username=username, password=password)
    if user is None:
        # Mismo mensaje para usuario inexistente y contraseña errónea.
        raise AppError("Usuario o contraseña incorrectos", "unauthorized")

    with transaction.atomic():
        AuthToken.objects.filter(created__lt=timezone.now() - timedelta(hours=settings.TOKEN_TTL_HOURS)).delete()
        revoke_all_tokens(user)
        raw, expires_at = _issue_token(user)
    return raw, user, expires_at


def logout(user: User) -> None:
    revoke_all_tokens(user)


def change_password(user: User, current_password: str, new_password: str) -> tuple[str, datetime]:
    """
    Cambia la contraseña del propio usuario. Cierra todas sus sesiones y entrega una nueva.
    Una contraseña actual equivocada cuenta como intento fallido: un token robado no sirve para adivinarla.
    Lanza `django.core.exceptions.ValidationError` si la nueva no cumple la política.
    """
    if lockout.is_locked(user):
        raise _locked_error(user)
    if not user.check_password(current_password):
        lockout.register_failure(user.pk)
        raise AppError("La contraseña actual no es correcta", "validation")
    if current_password == new_password:
        raise AppError("La contraseña nueva debe ser distinta de la actual", "validation")
    validate_password(new_password, user)

    with transaction.atomic():
        user.set_password(new_password)
        user.must_change_password = False
        user.save(update_fields=["password", "must_change_password"])
        lockout.reset(user)
        revoke_all_tokens(user)
        return _issue_token(user)


def generate_temporary_password(user: User | None = None, length: int = 12) -> str:
    """Contraseña aleatoria que cumple la política de contraseñas."""
    for _ in range(25):
        candidate = "".join(secrets.choice(_TEMP_ALPHABET) for _ in range(length))
        try:
            validate_password(candidate, user)
        except ValidationError:
            continue
        return candidate
    raise RuntimeError("No se pudo generar una contraseña temporal válida")


def reset_password_temporary(user: User) -> str:
    """
    Restablece la contraseña con una temporal. El usuario deberá cambiarla al entrar.
    Cierra sus sesiones y levanta el bloqueo. Devuelve la contraseña, que no se guarda en claro.
    """
    temporary = generate_temporary_password(user)
    with transaction.atomic():
        user.set_password(temporary)
        user.must_change_password = True
        user.save(update_fields=["password", "must_change_password"])
        lockout.reset(user)
        revoke_all_tokens(user)
    return temporary


def unlock(user: User) -> None:
    lockout.reset(user)
