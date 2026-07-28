from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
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

from .forms import EditProfilPasienForm, ReservasiForm


@role_required(User.Role.PASIEN)
def dashboard_pasien(request):
    hari_ini = timezone.localdate()
    reservasi = (
        Reservasi.objects.filter(pasien=request.user)
        .select_related(
            "jadwal", "jadwal__dokter", "jadwal__dokter__user", "layanan", "diproses_oleh"
        )
        .order_by("-jadwal__tanggal", "-jam_kunjungan")
    )
    kunjungan_berikutnya = (
        reservasi.filter(
            jadwal__tanggal__gte=hari_ini,
            status__in=[Reservasi.Status.DITERIMA, Reservasi.Status.DIJADWALKAN_ULANG],
        )
        .order_by("jadwal__tanggal", "jam_kunjungan")
        .first()
    )
    notifikasi_status = (
        RiwayatStatusReservasi.objects.filter(reservasi__pasien=request.user)
        .select_related("reservasi", "dilakukan_oleh")
        .order_by("-dibuat_pada")[:6]
    )
    context = {
        "jumlah_reservasi": reservasi.count(),
        "reservasi_menunggu": reservasi.filter(status=Reservasi.Status.MENUNGGU).count(),
        "reservasi_diterima": reservasi.filter(
            status__in=[Reservasi.Status.DITERIMA, Reservasi.Status.DIJADWALKAN_ULANG]
        ).count(),
        "reservasi_aktif": reservasi.filter(
            status__in=[
                Reservasi.Status.MENUNGGU,
                Reservasi.Status.DITERIMA,
                Reservasi.Status.DIJADWALKAN_ULANG,
                Reservasi.Status.PASIEN_HADIR,
                Reservasi.Status.DIPERIKSA,
            ]
        ).count(),
        "jumlah_rekam_medis": RekamMedis.objects.filter(
            reservasi__pasien=request.user,
            reservasi__status=Reservasi.Status.SELESAI,
        ).count(),
        "reservasi_terbaru": reservasi[:5],
        "kunjungan_berikutnya": kunjungan_berikutnya,
        "notifikasi_status": notifikasi_status,
        "akun_diverifikasi": request.user.status_verifikasi == User.StatusVerifikasi.DITERIMA,
    }
    return render(request, "pasien/dashboard.html", context)


@role_required(User.Role.PASIEN)
def dokter_list(request):
    dokter = (
        ProfilDokter.objects.filter(
            aktif=True,
            user__is_active=True,
        )
        .select_related("user")
        .order_by("user__first_name", "user__last_name")
    )
    return render(request, "pasien/dokter_list.html", {"dokter": dokter})


@role_required(User.Role.PASIEN)
def dokter_detail(request, pk):
    dokter = get_object_or_404(
        ProfilDokter.objects.select_related("user"),
        pk=pk,
        aktif=True,
        user__is_active=True,
    )
    jadwal = (
        JadwalDokter.objects.filter(
            dokter=dokter,
            aktif=True,
            tanggal__gte=timezone.localdate(),
        )
        .order_by("tanggal", "jam_mulai")
    )
    return render(
        request,
        "pasien/dokter_detail.html",
        {"dokter": dokter, "jadwal": jadwal},
    )


@role_required(User.Role.PASIEN)
def reservasi_create(request, jadwal_id):
    jadwal = get_object_or_404(
        JadwalDokter.objects.select_related("dokter", "dokter__user"),
        pk=jadwal_id,
        aktif=True,
        tanggal__gte=timezone.localdate(),
        dokter__aktif=True,
        dokter__user__is_active=True,
    )

    if not jadwal.masih_tersedia:
        messages.warning(
            request,
            "Kuota jadwal tersebut sudah penuh. Silakan pilih jadwal lain.",
        )
        return redirect("pasien:dokter_detail", pk=jadwal.dokter_id)

    if request.method == "POST":
        form = ReservasiForm(request.POST, jadwal=jadwal)
        if form.is_valid():
            try:
                with transaction.atomic():
                    reservasi = form.save(commit=False)
                    reservasi.pasien = request.user
                    reservasi.jadwal = jadwal
                    reservasi.nomor_whatsapp = request.user.nomor_whatsapp
                    reservasi.status = Reservasi.Status.MENUNGGU
                    reservasi.save()

                messages.success(
                    request,
                    "Registrasi kunjungan berhasil dibuat dan sedang menunggu konfirmasi petugas.",
                )
                return redirect("pasien:reservasi_detail", pk=reservasi.pk)
            except ValidationError as error:
                pesan = error.messages[0] if error.messages else "Registrasi kunjungan tidak dapat disimpan."
                messages.warning(request, pesan)
    else:
        form = ReservasiForm(jadwal=jadwal)

    return render(
        request,
        "pasien/reservasi_form.html",
        {"form": form, "jadwal": jadwal},
    )


@role_required(User.Role.PASIEN)
def reservasi_list(request):
    status = request.GET.get("status", "").strip()
    reservasi = (
        Reservasi.objects.filter(pasien=request.user)
        .select_related(
            "jadwal",
            "jadwal__dokter",
            "jadwal__dokter__user",
            "layanan",
        )
        .order_by("-jadwal__tanggal", "-jam_kunjungan")
    )
    if status in dict(Reservasi.Status.choices):
        reservasi = reservasi.filter(status=status)

    return render(
        request,
        "pasien/reservasi_list.html",
        {
            "reservasi": reservasi,
            "status": status,
            "status_list": Reservasi.Status.choices,
        },
    )


@role_required(User.Role.PASIEN)
def reservasi_detail(request, pk):
    reservasi = get_object_or_404(
        Reservasi.objects.select_related(
            "pasien",
            "layanan",
            "jadwal",
            "jadwal__dokter",
            "jadwal__dokter__user",
        ).prefetch_related("riwayat_status"),
        pk=pk,
        pasien=request.user,
    )
    rekam_medis = RekamMedis.objects.filter(reservasi=reservasi).first()
    return render(
        request,
        "pasien/reservasi_detail.html",
        {"reservasi": reservasi, "rekam_medis": rekam_medis},
    )


@role_required(User.Role.PASIEN)
def rekam_medis_list(request):
    rekam_medis = (
        RekamMedis.objects.filter(
            reservasi__pasien=request.user,
            reservasi__status=Reservasi.Status.SELESAI,
        )
        .select_related(
            "reservasi",
            "reservasi__jadwal",
            "reservasi__jadwal__dokter",
            "reservasi__jadwal__dokter__user",
            "reservasi__layanan",
            "dibuat_oleh",
            "dibuat_oleh__user",
        )
        .order_by("-reservasi__jadwal__tanggal")
    )
    return render(
        request,
        "pasien/rekam_medis.html",
        {"rekam_medis": rekam_medis},
    )


@role_required(User.Role.PASIEN)
def edit_profil(request):
    if request.method == "POST":
        form = EditProfilPasienForm(request.POST, instance=request.user)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, "Profil berhasil diperbarui.")
            return redirect("pasien:dashboard")
    else:
        form = EditProfilPasienForm(instance=request.user)

    return render(request, "pasien/edit_profil.html", {"form": form})
