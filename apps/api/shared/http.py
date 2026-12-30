"""Traduce los errores de aplicación a respuestas HTTP."""
from __future__ import annotations

from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from shared.errors import AppError

_STATUS = {
    "validation": 400, "unauthorized": 401, "forbidden": 403, "not_found": 404, "conflict": 409,
    "locked": 429, "password_change_required": 403,
}


def exception_handler(exc, context):
    if isinstance(exc, AppError):
        return Response({"detail": str(exc), "code": exc.code}, status=_STATUS[exc.code])
    return drf_exception_handler(exc, context)
