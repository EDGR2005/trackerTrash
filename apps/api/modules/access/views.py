from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .serializers import ChangePasswordRequestSerializer, LoginRequestSerializer, SessionSerializer


def _session_response(user, token: str, expires_at) -> Response:
    return Response(SessionSerializer({
        "token": token, "role": user.role, "display_name": user.display_name, "expires_at": expires_at,
        "must_change_password": user.must_change_password,
    }).data)


class LoginView(APIView):
    authentication_classes: list = []  # un token vencido en la cabecera no debe impedir iniciar sesión
    permission_classes = [AllowAny]
    throttle_scope = "login"

    @extend_schema(request=LoginRequestSerializer, responses=SessionSerializer, tags=["Acceso"],
                   summary="Iniciar sesión")
    def post(self, request):
        data = LoginRequestSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        token, user, expires_at = services.login(data.validated_data["username"], data.validated_data["password"])
        return _session_response(user, token, expires_at)


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(request=None, responses={204: None}, tags=["Acceso"], summary="Cerrar sesión")
    def post(self, request):
        services.logout(request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChangePasswordView(APIView):
    # Solo exige sesión: debe poder usarse aunque la cuenta tenga el cambio de contraseña pendiente.
    permission_classes = [IsAuthenticated]
    throttle_scope = "login"

    @extend_schema(
        request=ChangePasswordRequestSerializer, responses=SessionSerializer, tags=["Acceso"],
        summary="Cambiar la propia contraseña",
        description="Cierra todas las sesiones de la persona y devuelve una nueva.",
    )
    def post(self, request):
        data = ChangePasswordRequestSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        try:
            token, expires_at = services.change_password(
                request.user, data.validated_data["current_password"], data.validated_data["new_password"]
            )
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"new_password": list(exc.messages)}) from exc
        request.user.refresh_from_db()
        return _session_response(request.user, token, expires_at)
