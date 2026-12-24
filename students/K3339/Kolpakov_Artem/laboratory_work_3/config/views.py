from djoser.views import TokenDestroyView
from drf_spectacular.utils import extend_schema, extend_schema_view


@extend_schema_view(post=extend_schema(
    tags=["auth"], summary="Выйти и удалить токен", request=None, responses={204: None},
))
class TokenLogoutView(TokenDestroyView):
    """Стандартный выход Djoser с описанием пустого ответа для Swagger."""
