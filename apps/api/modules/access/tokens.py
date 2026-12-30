"""Generación y huella de los tokens de sesión."""
import hashlib
import secrets


def new_token() -> str:
    """Token aleatorio de 256 bits. Se entrega una sola vez y no se guarda."""
    return secrets.token_urlsafe(32)


def hash_token(raw: str) -> str:
    """
    SHA-256 basta aquí: el token ya es aleatorio y de alta entropía, así que no hay nada que adivinar
    por fuerza bruta (a diferencia de una contraseña, que necesita un hash lento).
    """
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
