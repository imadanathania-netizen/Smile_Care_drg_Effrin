from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.urls import reverse
from django.views.decorators.http import require_POST

from .decorators import role_required
from .forms import RegistrasiPasienForm
from .models import (
    JadwalDokter,
    Layanan,
    ProfilDokter,
    Reservasi,
    User,
)


def home(request):
    layanan = Layanan.objects.filter(
        aktif=True
    ).order_by("nama")

    dokter = ProfilDokter.objects.filter(
        aktif=True,
        user__is_active=True,
    ).select_related("user")

    context = {
        "layanan": layanan,
        "dokter": dokter,
    }

    return render(
        request,
        "home.html",
        context,
    )


def registrasi_pasien(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegistrasiPasienForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                (
                    "Registrasi berhasil. Akun Anda sedang "
                    "menunggu verifikasi administrator."
                ),
            )

            return redirect("login")
    else:
        form = RegistrasiPasienForm()

    return render(
        request,
        "registration/registrasi.html",
        {"form": form},
    )


class LoginBerdasarkanRoleView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        user = self.request.user

        if user.is_superuser:
            return reverse("administrator:dashboard")

        if user.role == User.Role.ADMINISTRATOR:
            return reverse("administrator:dashboard")

        if user.role == User.Role.DOKTER:
            return reverse("dokter:dashboard")

        if user.role == User.Role.PASIEN:
            return reverse("pasien:dashboard")

        raise PermissionDenied(
            "Hak akses pengguna tidak dikenali."
        )


@login_required
def dashboard_redirect(request):
    user = request.user

    if user.is_superuser:
        return redirect("administrator:dashboard")

    if user.role == User.Role.ADMINISTRATOR:
        return redirect("administrator:dashboard")

    if user.role == User.Role.DOKTER:
        return redirect("dokter:dashboard")

    if user.role == User.Role.PASIEN:
        return redirect("pasien:dashboard")

    raise PermissionDenied(
        "Hak akses pengguna tidak dikenali."
    )


@require_POST
def logout_view(request):
    logout(request)

    messages.success(
        request,
        "Anda berhasil keluar dari aplikasi.",
    )

    return redirect("home")


@role_required(User.Role.ADMINISTRATOR)
def dashboard_administrator(request):
    pasien_menunggu = User.objects.filter(
        role=User.Role.PASIEN,
        sudah_diverifikasi=False,
    ).order_by("-date_joined")

    reservasi_terbaru = (
        Reservasi.objects
        .select_related(
            "pasien",
            "layanan",
            "jadwal",
            "jadwal__dokter",
            "jadwal__dokter__user",
        )
        .order_by("-dibuat_pada")[:10]
    )

    context = {
        "jumlah_pasien": User.objects.filter(
            role=User.Role.PASIEN,
        ).count(),
        "jumlah_dokter": User.objects.filter(
            role=User.Role.DOKTER,
            is_active=True,
        ).count(),
        "jumlah_layanan": Layanan.objects.filter(
            aktif=True,
        ).count(),
        "jumlah_reservasi": Reservasi.objects.count(),
        "pasien_menunggu": pasien_menunggu,
        "reservasi_terbaru": reservasi_terbaru,
    }

    return render(
        request,
        "administrator/dashboard.html",
        context,
    )


@require_POST
@role_required(User.Role.ADMINISTRATOR)
def aktifkan_pasien(request, user_id):
    pasien = get_object_or_404(
        User,
        pk=user_id,
        role=User.Role.PASIEN,
    )

    pasien.is_active = True
    pasien.sudah_diverifikasi = True

    pasien.save(
        update_fields=[
            "is_active",
            "sudah_diverifikasi",
        ]
    )

    messages.success(
        request,
        (
            f"Akun pasien {pasien.nama_lengkap} "
            "berhasil diaktifkan."
        ),
    )

    return redirect("administrator:dashboard")