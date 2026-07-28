from django.urls import path

from . import doctor_portal_views

app_name = "doctor"

urlpatterns = [
    path(
        "",
        doctor_portal_views.dashboard,
        name="dashboard",
    ),

    path(
        "jadwal/",
        doctor_portal_views.schedule_list,
        name="schedule_list",
    ),

    path(
        "reservasi/",
        doctor_portal_views.reservation_list,
        name="reservation_list",
    ),

    path(
        "reservasi/<int:pk>/",
        doctor_portal_views.reservation_detail,
        name="reservation_detail",
    ),

    path(
        "rekam-medis/<int:pk>/",
        doctor_portal_views.medical_record,
        name="medical_record",
    ),

    path(
        "profil/",
        doctor_portal_views.profile,
        name="profile",
    ),
]