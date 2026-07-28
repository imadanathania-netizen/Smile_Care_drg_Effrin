from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from administrator.decorators import role_required
from administrator.models import ProfilDokter, RekamMedis, Reservasi, User


def _profil_dokter(user):
    return get_object_or_404(
        ProfilDokter.objects.select_related("user"),
        user=user,
        aktif=True,
    )


@role_required(User.Role.DOKTER)
def dashboard_dokter(request):
    profil = _profil_dokter(request.user)
    hari_ini = timezone.localdate()
    pasien_hari_ini = (
        Reservasi.objects.filter(
            jadwal__dokter=profil,
            jadwal__tanggal=hari_ini,
            status__in=[
                Reservasi.Status.DITERIMA,
                Reservasi.Status.DIJADWALKAN_ULANG,
                Reservasi.Status.PASIEN_HADIR,
                Reservasi.Status.DIPERIKSA,
                Reservasi.Status.SELESAI,
            ],
        )
        .select_related("pasien", "layanan", "jadwal")
        .order_by("jam_kunjungan")
    )
    context = {
        "profil_dokter": profil,
        "tanggal_hari_ini": hari_ini,
        "jumlah_pasien": pasien_hari_ini.count(),
        "menunggu": pasien_hari_ini.filter(
            status__in=[Reservasi.Status.DITERIMA, Reservasi.Status.DIJADWALKAN_ULANG]
        ).count(),
        "hadir": pasien_hari_ini.filter(status=Reservasi.Status.PASIEN_HADIR).count(),
        "selesai": pasien_hari_ini.filter(status=Reservasi.Status.SELESAI).count(),
        "pasien_hari_ini": pasien_hari_ini,
    }
    return render(request, "dokter/dashboard.html", context)


@role_required(User.Role.DOKTER)
def pasien_detail(request, pk):
    profil = _profil_dokter(request.user)
    reservasi = get_object_or_404(
        Reservasi.objects.select_related(
            "pasien", "layanan", "jadwal", "jadwal__dokter", "jadwal__dokter__user"
        ).prefetch_related("riwayat_status"),
        pk=pk,
        jadwal__dokter=profil,
        jadwal__tanggal=timezone.localdate(),
    )
    rekam_medis = RekamMedis.objects.filter(reservasi=reservasi).select_related("diinput_oleh").first()
    return render(
        request,
        "dokter/pasien_detail.html",
        {"reservasi": reservasi, "rekam_medis": rekam_medis},
    )
