"""Errores de aplicación. La capa HTTP los traduce a códigos de estado."""
from __future__ import annotations

from typing import Literal

ErrorCode = Literal[
    "validation", "not_found", "forbidden", "conflict", "unauthorized", "locked", "password_change_required"
]


class AppError(Exception):
    def __init__(self, message: str, code: ErrorCode) -> None:
        super().__init__(message)
        self.code = code
