from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from djoser.views import TokenCreateView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.permissions import AllowAny

from .views import TokenLogoutView


urlpatterns = [
    path("", RedirectView.as_view(url="/api/ascents/", permanent=False)),
    path("admin/", admin.site.urls),
    path("auth/", include("djoser.urls")),
    path("auth/token/login/", TokenCreateView.as_view(), name="token-login"),
    path("auth/token/logout/", TokenLogoutView.as_view(), name="token-logout"),
    path("api-auth/", include("rest_framework.urls")),
    path("api/schema/", SpectacularAPIView.as_view(permission_classes=[AllowAny]), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(
        url_name="schema", permission_classes=[AllowAny],
    ), name="swagger-ui"),
    path("api/", include("climbing.urls")),
    path("practice/warriors/", include("practical_work_3_2.urls")),
]
