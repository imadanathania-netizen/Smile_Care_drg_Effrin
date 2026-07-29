from django.urls import path

from . import views

app_name = "petugas"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("pendaftaran-akun/", views.registrasi_list, name="registrasi_list"),
    path("pendaftaran-akun/<int:pk>/", views.registrasi_detail, name="registrasi_detail"),
    path("pendaftaran-akun/<int:pk>/proses/", views.registrasi_update, name="registrasi_update"),
    path("registrasi-kunjungan/", views.reservasi_list, name="reservasi_list"),
    path("registrasi-kunjungan/<int:pk>/", views.reservasi_detail, name="reservasi_detail"),
    path("registrasi-kunjungan/<int:pk>/status/", views.reservasi_update_status, name="reservasi_update_status"),
    path("registrasi-kunjungan/<int:pk>/hadir/", views.tandai_hadir, name="tandai_hadir"),
    path("registrasi-kunjungan/<int:pk>/mulai/", views.mulai_pemeriksaan, name="mulai_pemeriksaan"),
    path("registrasi-kunjungan/<int:pk>/rekam-medis/", views.rekam_medis, name="rekam_medis"),
]
