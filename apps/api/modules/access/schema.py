"""Le dice a drf-spectacular cómo describir nuestra autenticación en el esquema OpenAPI."""
from drf_spectacular.authentication import TokenScheme


class ExpiringTokenScheme(TokenScheme):
    target_class = "modules.access.authentication.ExpiringTokenAuthentication"
    name = "tokenAuth"
