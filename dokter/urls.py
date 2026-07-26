from django.urls import path

from . import views

app_name = "dokter"

urlpatterns = [
    # =====================================
    # Dashboard
    # =====================================

    path(
        "",
        views.dashboard_dokter,
        name="dashboard",
    ),

    # =====================================
    # Profil Dokter
    # =====================================

    path(
        "profil/edit/",
        views.edit_profil_dokter,
        name="edit_profil",
    ),

    # =====================================
    # Jadwal Praktik
    # =====================================

    path(
        "jadwal/",
        views.jadwal_list,
        name="jadwal_list",
    ),

    # =====================================
    # Reservasi Pasien
    # =====================================

    path(
        "reservasi/",
        views.reservasi_list,
        name="reservasi_list",
    ),

    path(
        "reservasi/<int:pk>/",
        views.reservasi_detail,
        name="reservasi_detail",
    ),

    # =====================================
    # Rekam Medis
    # =====================================

    path(
        "reservasi/<int:pk>/hadir/",
        views.tandai_pasien_hadir,
        name="tandai_pasien_hadir",
    ),

    path(
        "reservasi/<int:pk>/mulai/",
        views.mulai_pemeriksaan,
        name="mulai_pemeriksaan",
    ),

    path(
        "reservasi/<int:pk>/rekam-medis/",
        views.rekam_medis,
        name="rekam_medis",
    ),
]