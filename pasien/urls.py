from django.urls import path

from . import views

app_name = "pasien"

urlpatterns = [
    # ==========================
    # Dashboard
    # ==========================

    path(
        "",
        views.dashboard_pasien,
        name="dashboard",
    ),

    # ==========================
    # Dokter
    # ==========================

    path(
        "dokter/",
        views.dokter_list,
        name="dokter_list",
    ),

    path(
        "dokter/<int:pk>/",
        views.dokter_detail,
        name="dokter_detail",
    ),

    # ==========================
    # Registrasi Kunjungan
    # ==========================

    path(
        "registrasi-kunjungan/tambah/<int:jadwal_id>/",
        views.reservasi_create,
        name="reservasi_create",
    ),

    path(
        "registrasi-kunjungan/",
        views.reservasi_list,
        name="reservasi_list",
    ),

    path(
        "registrasi-kunjungan/<int:pk>/",
        views.reservasi_detail,
        name="reservasi_detail",
    ),

    # ==========================
    # Rekam Medis
    # ==========================

    path(
        "rekam-medis/",
        views.rekam_medis_list,
        name="rekam_medis_list",
    ),

    # ==========================
    # Profil
    # ==========================

    path(
        "profil/edit/",
        views.edit_profil,
        name="edit_profil",
    ),
]