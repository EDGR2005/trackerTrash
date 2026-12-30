"""Bloqueo temporal de cuentas tras demasiados intentos fallidos seguidos."""
from __future__ import annotations

import math
from datetime import datetime, timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import User


def is_locked(user: User, now: datetime | None = None) -> bool:
    now = now or timezone.now()
    return user.locked_until is not None and user.locked_until > now


def minutes_left(user: User, now: datetime | None = None) -> int:
    now = now or timezone.now()
    if user.locked_until is None:
        return 0
    return max(1, math.ceil((user.locked_until - now).total_seconds() / 60))


def register_failure(user_id: int, now: datetime | None = None) -> None:
    """Suma un intento fallido. Al llegar al límite bloquea la cuenta y vuelve el contador a cero."""
    now = now or timezone.now()
    with transaction.atomic():
        user = User.objects.select_for_update().filter(pk=user_id).first()
        if user is None or is_locked(user, now):
            return  # una cuenta ya bloqueada no acumula más
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= settings.LOGIN_MAX_FAILURES:
            user.locked_until = now + timedelta(minutes=settings.LOGIN_LOCKOUT_MINUTES)
            user.failed_login_attempts = 0
        user.save(update_fields=["failed_login_attempts", "locked_until"])


def reset(user: User) -> None:
    """Tras un acceso correcto, un cambio de contraseña o un desbloqueo."""
    if user.failed_login_attempts or user.locked_until:
        User.objects.filter(pk=user.pk).update(failed_login_attempts=0, locked_until=None)
        user.failed_login_attempts, user.locked_until = 0, None
