from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

admin.site.site_header = "Camión Recolector: administración"
admin.site.site_title = "Camión Recolector"
admin.site.index_title = "Panel administrativo"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("modules.access.urls")),
    path("api/", include("modules.fleet.urls")),
    path("api/", include("modules.trips.urls")),
    path("api/", include("modules.tracking.urls")),
    path("api/", include("modules.content.urls")),
]

# El esquema y la documentación interactiva solo se exponen en desarrollo.
if settings.DEBUG:
    urlpatterns += [
        path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
        path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    ]
