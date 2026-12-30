from django.urls import path

from . import views

urlpatterns = [
    path("public/zones", views.ZoneSearchView.as_view(), name="public-zones"),
    path("public/routes/<int:route_id>/path", views.RoutePathView.as_view(), name="public-route-path"),
    path("admin/routes", views.AdminRoutesView.as_view(), name="admin-routes"),
    path("admin/routes/<int:route_id>", views.AdminRouteDetailView.as_view(), name="admin-route-detail"),
    path("admin/routes/<int:route_id>/path", views.AdminRoutePathView.as_view(), name="admin-route-path"),
]
