from django.urls import path

from . import views

urlpatterns = [
    path("public/content/guide", views.GuideView.as_view(), name="public-guide"),
    path("public/content/tips", views.TipsView.as_view(), name="public-tips"),
    path("public/content/drop-off-points", views.DropOffPointsView.as_view(), name="public-drop-off-points"),
]
