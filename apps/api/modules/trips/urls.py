from django.urls import path

from . import views

urlpatterns = [
    path("operator/assignment", views.AssignmentView.as_view(), name="operator-assignment"),
    path("operator/trips/start", views.StartTripView.as_view(), name="trip-start"),
    path("operator/trips/<int:trip_id>/pause", views.PauseTripView.as_view(), name="trip-pause"),
    path("operator/trips/<int:trip_id>/resume", views.ResumeTripView.as_view(), name="trip-resume"),
    path("operator/trips/<int:trip_id>/finish", views.FinishTripView.as_view(), name="trip-finish"),
    path("operator/trips/<int:trip_id>/incidents", views.IncidentCreateView.as_view(), name="trip-incidents"),
]
