"""Autenticación de la API: token de sesión con vencimiento, guardado solo como huella."""
from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from .models import AuthToken
from .tokens import hash_token


class ExpiringTokenAuthentication(BaseAuthentication):
    keyword = "Token"

    def authenticate(self, request):
        header = get_authorization_header(request).split()
        if not header or header[0].lower() != self.keyword.lower().encode():
            return None
        if len(header) != 2:
            raise AuthenticationFailed("Cabecera de autorización inválida.")
        try:
            raw = header[1].decode()
        except UnicodeError as exc:
            raise AuthenticationFailed("Cabecera de autorización inválida.") from exc

        token = AuthToken.objects.select_related("user").filter(key_hash=hash_token(raw)).first()
        if token is None:
            raise AuthenticationFailed("Sesión inválida. Inicia sesión de nuevo.")
        if token.created < timezone.now() - timedelta(hours=settings.TOKEN_TTL_HOURS):
            token.delete()
            raise AuthenticationFailed("La sesión venció. Inicia sesión de nuevo.")
        if not token.user.is_active:
            raise AuthenticationFailed("La cuenta está desactivada.")
        return token.user, token

    def authenticate_header(self, request):
        return self.keyword
