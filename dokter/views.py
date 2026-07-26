from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from administrator.decorators import role_required
from administrator.models import (
    JadwalDokter,
    ProfilDokter,
    RekamMedis,
    Reservasi,
    RiwayatStatusReservasi,
    User,
)

from .forms import AkunDokterForm, ProfilDokterForm


def _profil_dokter(user):
    return get_object_or_404(
        ProfilDokter.objects.select_related("user"),
        user=user,
        aktif=True,
    )


@role_required(User.Role.DOKTER)
def dashboard_dokter(request):
    profil = ProfilDokter.objects.filter(user=request.user).first()
    if profil:
        reservasi = (
            Reservasi.objects.filter(jadwal__dokter=profil)
            .select_related("pasien", "layanan", "jadwal")
            .order_by("jadwal__tanggal", "jam_kunjungan")
        )
    else:
        reservasi = Reservasi.objects.none()

    hari_ini = timezone.localdate()
    context = {
        "profil_dokter": profil,
        "jumlah_reservasi": reservasi.count(),
        "pasien_hari_ini": reservasi.filter(jadwal__tanggal=hari_ini).count(),
        "menunggu_pemeriksaan": reservasi.filter(
            status__in=[
                Reservasi.Status.DITERIMA,
                Reservasi.Status.DIJADWALKAN_ULANG,
                Reservasi.Status.PASIEN_HADIR,
            ]
        ).count(),
        "sedang_diperiksa": reservasi.filter(
            status=Reservasi.Status.DIPERIKSA
        ).count(),
        "reservasi": reservasi.filter(
            jadwal__tanggal__gte=hari_ini
        )[:10],
    }
    return render(request, "dokter/dashboard.html", context)


@role_required(User.Role.DOKTER)
def edit_profil_dokter(request):
    profil = _profil_dokter(request.user)
    if request.method == "POST":
        akun_form = AkunDokterForm(request.POST, instance=request.user)
        profil_form = ProfilDokterForm(
            request.POST,
            request.FILES,
            instance=profil,
        )
        if akun_form.is_valid() and profil_form.is_valid():
            with transaction.atomic():
                akun_form.save()
                profil_form.save()
            messages.success(request, "Profil berhasil diperbarui.")
            return redirect("dokter:dashboard")
    else:
        akun_form = AkunDokterForm(instance=request.user)
        profil_form = ProfilDokterForm(instance=profil)

    return render(
        request,
        "dokter/edit_profil.html",
        {
            "akun_form": akun_form,
            "profil_form": profil_form,
            "profil": profil,
        },
    )


@role_required(User.Role.DOKTER)
def jadwal_list(request):
    profil = _profil_dokter(request.user)
    jadwal = (
        JadwalDokter.objects.filter(dokter=profil)
        .order_by("-tanggal", "jam_mulai")
    )
    return render(request, "dokter/jadwal_list.html", {"jadwal": jadwal})


@role_required(User.Role.DOKTER)
def reservasi_list(request):
    profil = _profil_dokter(request.user)
    keyword = request.GET.get("keyword", "").strip()
    status = request.GET.get("status", "").strip()

    reservasi = (
        Reservasi.objects.filter(jadwal__dokter=profil)
        .select_related(
            "pasien",
            "layanan",
            "jadwal",
            "jadwal__dokter",
            "jadwal__dokter__user",
        )
        .order_by("-jadwal__tanggal", "jam_kunjungan")
    )
    if keyword:
        reservasi = reservasi.filter(
            Q(pasien__first_name__icontains=keyword)
            | Q(pasien__last_name__icontains=keyword)
            | Q(pasien__username__icontains=keyword)
            | Q(layanan__nama__icontains=keyword)
        )
    if status in dict(Reservasi.Status.choices):
        reservasi = reservasi.filter(status=status)

    return render(
        request,
        "dokter/reservasi_list.html",
        {
            "reservasi": reservasi,
            "keyword": keyword,
            "status": status,
            "status_list": Reservasi.Status.choices,
        },
    )


@role_required(User.Role.DOKTER)
def reservasi_detail(request, pk):
    profil = _profil_dokter(request.user)
    reservasi = get_object_or_404(
        Reservasi.objects.select_related(
            "pasien",
            "layanan",
            "jadwal",
            "jadwal__dokter",
            "jadwal__dokter__user",
        ).prefetch_related("riwayat_status"),
        pk=pk,
        jadwal__dokter=profil,
    )
    rekam_medis = RekamMedis.objects.filter(reservasi=reservasi).first()
    return render(
        request,
        "dokter/reservasi_detail.html",
        {"reservasi": reservasi, "rekam_medis": rekam_medis},
    )


def _ubah_status_pelayanan(request, pk, status_baru, status_diizinkan, pesan):
    profil = _profil_dokter(request.user)
    reservasi = get_object_or_404(
        Reservasi,
        pk=pk,
        jadwal__dokter=profil,
    )
    if request.method != "POST":
        return redirect("dokter:reservasi_detail", pk=pk)

    if reservasi.status not in status_diizinkan:
        messages.error(
            request,
            "Status reservasi tidak dapat diproses pada tahap ini.",
        )
        return redirect("dokter:reservasi_detail", pk=pk)

    status_lama = reservasi.status
    with transaction.atomic():
        reservasi.status = status_baru
        reservasi.save()
        RiwayatStatusReservasi.objects.create(
            reservasi=reservasi,
            status_sebelumnya=status_lama,
            status_baru=status_baru,
            dilakukan_oleh=request.user,
            catatan=pesan,
        )

    messages.success(request, pesan)
    return redirect("dokter:reservasi_detail", pk=pk)


@role_required(User.Role.DOKTER)
def tandai_pasien_hadir(request, pk):
    return _ubah_status_pelayanan(
        request,
        pk,
        Reservasi.Status.PASIEN_HADIR,
        {
            Reservasi.Status.DITERIMA,
            Reservasi.Status.DIJADWALKAN_ULANG,
        },
        "Kehadiran pasien berhasil dicatat.",
    )


@role_required(User.Role.DOKTER)
def mulai_pemeriksaan(request, pk):
    return _ubah_status_pelayanan(
        request,
        pk,
        Reservasi.Status.DIPERIKSA,
        {
            Reservasi.Status.PASIEN_HADIR,
            Reservasi.Status.DITERIMA,
        },
        "Pemeriksaan pasien telah dimulai.",
    )


@role_required(User.Role.DOKTER)
def rekam_medis(request, pk):
    profil = _profil_dokter(request.user)
    reservasi = get_object_or_404(
        Reservasi,
        pk=pk,
        jadwal__dokter=profil,
    )

    if reservasi.status not in {
        Reservasi.Status.DIPERIKSA,
        Reservasi.Status.SELESAI,
    }:
        messages.warning(
            request,
            "Rekam medis dapat diisi setelah pemeriksaan dimulai.",
        )
        return redirect("dokter:reservasi_detail", pk=pk)

    rekam_medis = RekamMedis.objects.filter(reservasi=reservasi).first()

    if request.method == "POST":
        diagnosis = request.POST.get("diagnosis", "").strip()
        tindakan = request.POST.get("tindakan", "").strip()
        if not diagnosis or not tindakan:
            messages.error(
                request,
                "Diagnosis dan tindakan wajib diisi.",
            )
        else:
            with transaction.atomic():
                status_lama = reservasi.status
                rekam_medis, _ = RekamMedis.objects.update_or_create(
                    reservasi=reservasi,
                    defaults={
                        "dibuat_oleh": profil,
                        "diagnosis": diagnosis,
                        "tindakan": tindakan,
                        "resep_obat": request.POST.get("resep_obat", "").strip(),
                        "catatan_pasien": request.POST.get(
                            "catatan_pasien", ""
                        ).strip(),
                        "catatan_internal": request.POST.get(
                            "catatan_internal", ""
                        ).strip(),
                    },
                )
                reservasi.status = Reservasi.Status.SELESAI
                reservasi.save()
                if status_lama != Reservasi.Status.SELESAI:
                    RiwayatStatusReservasi.objects.create(
                        reservasi=reservasi,
                        status_sebelumnya=status_lama,
                        status_baru=Reservasi.Status.SELESAI,
                        dilakukan_oleh=request.user,
                        catatan="Pemeriksaan selesai dan rekam medis disimpan.",
                    )

            messages.success(request, "Rekam medis berhasil disimpan.")
            return redirect("dokter:reservasi_detail", pk=reservasi.pk)

    return render(
        request,
        "dokter/rekam_medis.html",
        {"reservasi": reservasi, "rekam_medis": rekam_medis},
    )
