from django.urls import path

from . import views

app_name = "dokter"

urlpatterns = [
    path(
        "",
        views.dashboard_dokter,
        name="dashboard",
    ),

    path(
        "pasien/<int:pk>/",
        views.pasien_detail,
        name="pasien_detail",
    ),
]