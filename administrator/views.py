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
from .forms import LoginSmileCareForm, RegistrasiPasienForm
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
                    "Pendaftaran akun berhasil. Akun Anda sedang "
                    "menunggu verifikasi petugas."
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
    authentication_form = LoginSmileCareForm
    redirect_authenticated_user = True

    def get_success_url(self):
        user = self.request.user

        if user.is_superuser:
            return reverse("administrator:dashboard")

        if user.role == User.Role.ADMINISTRATOR:
            return reverse("administrator:dashboard")

        if user.role == User.Role.PETUGAS:
            return reverse("petugas:dashboard")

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

    if user.role == User.Role.PETUGAS:
        return redirect("petugas:dashboard")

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
    reservasi_terbaru = (
        Reservasi.objects
        .select_related(
            "pasien", "layanan", "jadwal", "jadwal__dokter", "jadwal__dokter__user"
        )
        .order_by("-dibuat_pada")[:8]
    )

    context = {
        "jumlah_pengguna": User.objects.count(),
        "jumlah_pasien": User.objects.filter(role=User.Role.PASIEN).count(),
        "jumlah_petugas": User.objects.filter(
            role=User.Role.PETUGAS, is_active=True
        ).count(),
        "jumlah_dokter": User.objects.filter(
            role=User.Role.DOKTER, is_active=True
        ).count(),
        "jumlah_layanan": Layanan.objects.filter(aktif=True).count(),
        "jumlah_reservasi": Reservasi.objects.count(),
        "registrasi_menunggu": User.objects.filter(
            role=User.Role.PASIEN,
            status_verifikasi=User.StatusVerifikasi.MENUNGGU,
        ).count(),
        "reservasi_menunggu": Reservasi.objects.filter(
            status=Reservasi.Status.MENUNGGU
        ).count(),
        "reservasi_terbaru": reservasi_terbaru,
    }
    return render(request, "administrator/dashboard.html", context)
