from django.urls import path

from . import views

urlpatterns = [
    path("public/zones/<int:zone_id>/status", views.ZoneStatusView.as_view(), name="public-zone-status"),
    path("public/units/active", views.ActiveUnitsView.as_view(), name="public-active-units"),
    path("operator/trips/<int:trip_id>/positions", views.PositionBatchView.as_view(), name="trip-positions"),
    path("operator/trips/<int:trip_id>/progress", views.TripProgressView.as_view(), name="trip-progress"),
    path("admin/trips/active", views.AdminActiveTripsView.as_view(), name="admin-active-trips"),
]
