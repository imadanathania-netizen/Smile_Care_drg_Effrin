from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("dokter/", views.dokter, name="dokter"),
    path("layanan/", views.layanan, name="layanan"),
    path("jadwal/", views.jadwal, name="jadwal"),
    path("registrasi-kunjungan/", views.reservasi, name="reservasi"),
    path("reservasi/", views.reservasi, name="reservasi_lama"),
    path("cek-status/", views.cek_status_reservasi, name="cek_status_reservasi"),
    path(
        "registrasi-kunjungan-berhasil/",
        views.reservasi_berhasil,
        name="reservasi_berhasil",
    ),
]
