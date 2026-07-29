from django.urls import path

from . import views
from . import doctor_views
from . import service_views
from . import schedule_views
from . import reservation_views
from . import user_views

app_name = "administrator"

urlpatterns = [
    # Dashboard
    path(
        "",
        views.dashboard_administrator,
        name="dashboard",
    ),

    # Aktivasi Pasien
    path(
        "pasien/<int:user_id>/aktifkan/",
        views.aktifkan_pasien,
        name="aktifkan_pasien",
    ),

    # ==========================
# CRUD PENGGUNA
# ==========================

    path(
        "pengguna/",
        user_views.user_list,
        name="user_list",
    ),

    path(
        "pengguna/tambah/",
        user_views.user_create,
        name="user_create",
    ),

    path(
        "pengguna/<int:pk>/edit/",
        user_views.user_update,
        name="user_update",
    ),

    path(
        "pengguna/<int:pk>/status/",
        user_views.user_toggle,
        name="user_toggle",
    ),

    path(
        "pengguna/<int:pk>/hapus/",
        user_views.user_delete,
        name="user_delete",
    ),

    # ==========================
    # CRUD DOKTER
    # ==========================

    path(
        "dokter/",
        doctor_views.doctor_list,
        name="doctor_list",
    ),

    path(
        "dokter/tambah/",
        doctor_views.doctor_create,
        name="doctor_create",
    ),

    path(
        "dokter/<int:pk>/edit/",
        doctor_views.doctor_update,
        name="doctor_update",
    ),

    path(
        "dokter/<int:pk>/status/",
        doctor_views.doctor_toggle,
        name="doctor_toggle",
    ),

    path(
        "dokter/<int:pk>/hapus/",
        doctor_views.doctor_delete,
        name="doctor_delete",
    ),

    # ==========================
    # CRUD LAYANAN
    # ==========================

    path(
        "layanan/",
        service_views.service_list,
        name="service_list",
    ),

    path(
        "layanan/tambah/",
        service_views.service_create,
        name="service_create",
    ),

    path(
        "layanan/<int:pk>/edit/",
        service_views.service_update,
        name="service_update",
    ),

    path(
        "layanan/<int:pk>/hapus/",
        service_views.service_delete,
        name="service_delete",
    ),

    # ==========================
    # CRUD JADWAL DOKTER
    # ==========================

    path(
        "jadwal/",
        schedule_views.schedule_list,
        name="schedule_list",
    ),

    path(
        "jadwal/tambah/",
        schedule_views.schedule_create,
        name="schedule_create",
    ),

    path(
        "jadwal/<int:pk>/edit/",
        schedule_views.schedule_update,
        name="schedule_update",
    ),

    path(
        "jadwal/<int:pk>/hapus/",
        schedule_views.schedule_delete,
        name="schedule_delete",
    ),

     # ==========================
    # CRUD RESERVASI
    # ==========================

    path(
        "reservasi/",
        reservation_views.reservation_list,
        name="reservation_list",
    ),

    path(
        "reservasi/<int:pk>/",
        reservation_views.reservation_detail,
        name="reservation_detail",
    ),

    path(
        "reservasi/<int:pk>/status/",
        reservation_views.reservation_update_status,
        name="reservation_update_status",
    ),

    path(
        "reservasi/<int:pk>/hapus/",
        reservation_views.reservation_delete,
        name="reservation_delete",
    ),
]

    