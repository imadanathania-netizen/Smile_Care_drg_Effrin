from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from administrator import views as auth_views


urlpatterns = [
    path(
        "registrasi/",
        auth_views.registrasi_pasien,
        name="registrasi",
    ),
    path(
        "login/",
        auth_views.LoginBerdasarkanRoleView.as_view(),
        name="login",
    ),
    path(
        "logout/",
        auth_views.logout_view,
        name="logout",
    ),
    path(
        "dashboard/",
        auth_views.dashboard_redirect,
        name="dashboard",
    ),
    path(
        "admin/",
        admin.site.urls,
    ),
    path(
        "administrator/",
        include("administrator.urls"),
    ),
    path(
        "dokter/portal/",
        include("dokter.urls"),
    ),
    path(
        "petugas/",
        include("petugas.urls"),
    ),
    path(
        "pasien/",
        include("pasien.urls"),
    ),
    path(
        "",
        include("website.urls"),
    ),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
