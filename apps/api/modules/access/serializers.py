from rest_framework import serializers

from .models import User


class LoginRequestSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(max_length=256, trim_whitespace=False, write_only=True)


class SessionSerializer(serializers.Serializer):
    token = serializers.CharField(help_text="Se muestra una sola vez; no se puede volver a consultar")
    role = serializers.ChoiceField(choices=User.Role.choices)
    display_name = serializers.CharField()
    expires_at = serializers.DateTimeField()
    must_change_password = serializers.BooleanField(
        help_text="Si es verdadero, la interfaz debe llevar a la persona a cambiar su contraseña"
    )


class ChangePasswordRequestSerializer(serializers.Serializer):
    current_password = serializers.CharField(max_length=256, trim_whitespace=False, write_only=True)
    new_password = serializers.CharField(max_length=256, trim_whitespace=False, write_only=True)
