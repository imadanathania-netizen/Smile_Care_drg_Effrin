from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from administrator.decorators import role_required
from administrator.models import RekamMedis, Reservasi, RiwayatStatusReservasi, User

from .forms import RekamMedisPetugasForm, StatusReservasiPetugasForm, VerifikasiRegistrasiForm


@role_required(User.Role.PETUGAS)
def dashboard(request):
    hari_ini = timezone.localdate()
    pasien_hari_ini = (
        Reservasi.objects.filter(
            jadwal__tanggal=hari_ini,
            status__in=[
                Reservasi.Status.DITERIMA,
                Reservasi.Status.DIJADWALKAN_ULANG,
                Reservasi.Status.PASIEN_HADIR,
                Reservasi.Status.DIPERIKSA,
                Reservasi.Status.SELESAI,
            ],
        )
        .select_related("pasien", "layanan", "jadwal", "jadwal__dokter", "jadwal__dokter__user")
        .order_by("jam_kunjungan")
    )
    context = {
        "registrasi_menunggu": User.objects.filter(
            role=User.Role.PASIEN,
            status_verifikasi=User.StatusVerifikasi.MENUNGGU,
        ).count(),
        "reservasi_menunggu": Reservasi.objects.filter(status=Reservasi.Status.MENUNGGU).count(),
        "pasien_hari_ini_count": pasien_hari_ini.count(),
        "rekam_medis_belum": pasien_hari_ini.exclude(status=Reservasi.Status.SELESAI).count(),
        "pasien_hari_ini": pasien_hari_ini,
        "registrasi_terbaru": User.objects.filter(
            role=User.Role.PASIEN,
            status_verifikasi=User.StatusVerifikasi.MENUNGGU,
        ).order_by("-date_joined")[:5],
        "reservasi_terbaru": Reservasi.objects.filter(status=Reservasi.Status.MENUNGGU)
        .select_related("pasien", "layanan", "jadwal")
        .order_by("-dibuat_pada")[:5],
    }
    return render(request, "petugas/dashboard.html", context)


@role_required(User.Role.PETUGAS)
def registrasi_list(request):
    keyword = request.GET.get("keyword", "").strip()
    status = request.GET.get("status", "").strip()
    pasien = User.objects.filter(role=User.Role.PASIEN).order_by("-date_joined")
    if keyword:
        pasien = pasien.filter(
            Q(first_name__icontains=keyword)
            | Q(last_name__icontains=keyword)
            | Q(username__icontains=keyword)
            | Q(nik__icontains=keyword)
            | Q(nomor_whatsapp__icontains=keyword)
        )
    if status in dict(User.StatusVerifikasi.choices):
        pasien = pasien.filter(status_verifikasi=status)
    page_obj = Paginator(pasien, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "petugas/registrasi_list.html",
        {"page_obj": page_obj, "keyword": keyword, "status": status, "status_list": User.StatusVerifikasi.choices},
    )


@role_required(User.Role.PETUGAS)
def registrasi_detail(request, pk):
    pasien = get_object_or_404(User, pk=pk, role=User.Role.PASIEN)
    form = VerifikasiRegistrasiForm(
        initial={"keputusan": pasien.status_verifikasi, "catatan": pasien.alasan_verifikasi}
    )
    return render(request, "petugas/registrasi_detail.html", {"pasien": pasien, "form": form})


@require_POST
@role_required(User.Role.PETUGAS)
def registrasi_update(request, pk):
    pasien = get_object_or_404(User, pk=pk, role=User.Role.PASIEN)
    form = VerifikasiRegistrasiForm(request.POST)
    if form.is_valid():
        keputusan = form.cleaned_data["keputusan"]
        pasien.status_verifikasi = keputusan
        pasien.alasan_verifikasi = form.cleaned_data["catatan"].strip()
        pasien.verifikasi_oleh = request.user
        pasien.verifikasi_pada = timezone.now()
        pasien.sudah_diverifikasi = keputusan == User.StatusVerifikasi.DITERIMA
        pasien.is_active = keputusan == User.StatusVerifikasi.DITERIMA
        pasien.save()
        messages.success(request, f"Registrasi {pasien.nama_lengkap} berhasil {pasien.get_status_verifikasi_display().lower()}.")
        return redirect("petugas:registrasi_list")
    return render(request, "petugas/registrasi_detail.html", {"pasien": pasien, "form": form})


@role_required(User.Role.PETUGAS)
def reservasi_list(request):
    keyword = request.GET.get("keyword", "").strip()
    status = request.GET.get("status", "").strip()
    reservasi = Reservasi.objects.select_related(
        "pasien", "layanan", "jadwal", "jadwal__dokter", "jadwal__dokter__user"
    ).order_by("-dibuat_pada")
    if keyword:
        reservasi = reservasi.filter(
            Q(pasien__first_name__icontains=keyword)
            | Q(pasien__last_name__icontains=keyword)
            | Q(pasien__nik__icontains=keyword)
            | Q(layanan__nama__icontains=keyword)
        )
    if status in dict(Reservasi.Status.choices):
        reservasi = reservasi.filter(status=status)
    page_obj = Paginator(reservasi, 10).get_page(request.GET.get("page"))
    return render(request, "petugas/reservasi_list.html", {
        "page_obj": page_obj, "keyword": keyword, "status": status, "status_list": Reservasi.Status.choices,
    })


@role_required(User.Role.PETUGAS)
def reservasi_detail(request, pk):
    reservasi = get_object_or_404(
        Reservasi.objects.select_related(
            "pasien", "layanan", "jadwal", "jadwal__dokter", "jadwal__dokter__user", "diproses_oleh"
        ).prefetch_related("riwayat_status"),
        pk=pk,
    )
    status_form = StatusReservasiPetugasForm(initial={"status": reservasi.status, "alasan": reservasi.alasan})
    rekam = RekamMedis.objects.filter(reservasi=reservasi).first()
    return render(request, "petugas/reservasi_detail.html", {"reservasi": reservasi, "status_form": status_form, "rekam_medis": rekam})


@require_POST
@role_required(User.Role.PETUGAS)
def reservasi_update_status(request, pk):
    reservasi = get_object_or_404(Reservasi, pk=pk)
    form = StatusReservasiPetugasForm(request.POST)
    if not form.is_valid():
        rekam = RekamMedis.objects.filter(reservasi=reservasi).first()
        return render(request, "petugas/reservasi_detail.html", {"reservasi": reservasi, "status_form": form, "rekam_medis": rekam})

    status_lama = reservasi.status
    status_baru = form.cleaned_data["status"]
    alasan = form.cleaned_data["alasan"].strip()
    with transaction.atomic():
        reservasi.status = status_baru
        reservasi.alasan = alasan
        reservasi.diproses_oleh = request.user
        reservasi.diproses_pada = timezone.now()
        if status_baru == Reservasi.Status.DITERIMA and reservasi.nomor_antrean is None:
            terakhir = Reservasi.objects.filter(
                jadwal=reservasi.jadwal, nomor_antrean__isnull=False
            ).exclude(pk=reservasi.pk).order_by("-nomor_antrean").first()
            reservasi.nomor_antrean = terakhir.nomor_antrean + 1 if terakhir else 1
        reservasi.save()
        RiwayatStatusReservasi.objects.create(
            reservasi=reservasi,
            status_sebelumnya=status_lama,
            status_baru=status_baru,
            dilakukan_oleh=request.user,
            catatan=alasan,
        )
    messages.success(request, "Keputusan registrasi kunjungan berhasil disimpan dan dapat dilihat pasien.")
    return redirect("petugas:reservasi_detail", pk=pk)


def _ubah_status_pelayanan(request, reservasi, status_baru, status_diizinkan, pesan):
    if reservasi.status not in status_diizinkan:
        messages.error(request, "Status registrasi kunjungan tidak dapat diproses pada tahap ini.")
        return
    status_lama = reservasi.status
    reservasi.status = status_baru
    reservasi.diproses_oleh = request.user
    reservasi.diproses_pada = timezone.now()
    reservasi.save()
    RiwayatStatusReservasi.objects.create(
        reservasi=reservasi,
        status_sebelumnya=status_lama,
        status_baru=status_baru,
        dilakukan_oleh=request.user,
        catatan=pesan,
    )
    messages.success(request, pesan)


@require_POST
@role_required(User.Role.PETUGAS)
def tandai_hadir(request, pk):
    reservasi = get_object_or_404(Reservasi, pk=pk)
    _ubah_status_pelayanan(
        request, reservasi, Reservasi.Status.PASIEN_HADIR,
        {Reservasi.Status.DITERIMA, Reservasi.Status.DIJADWALKAN_ULANG},
        "Kehadiran pasien berhasil dicatat oleh petugas.",
    )
    return redirect("petugas:reservasi_detail", pk=pk)


@require_POST
@role_required(User.Role.PETUGAS)
def mulai_pemeriksaan(request, pk):
    reservasi = get_object_or_404(Reservasi, pk=pk)
    _ubah_status_pelayanan(
        request, reservasi, Reservasi.Status.DIPERIKSA,
        {Reservasi.Status.PASIEN_HADIR, Reservasi.Status.DITERIMA},
        "Pasien sedang diperiksa oleh dokter.",
    )
    return redirect("petugas:reservasi_detail", pk=pk)


@role_required(User.Role.PETUGAS)
def rekam_medis(request, pk):
    reservasi = get_object_or_404(
        Reservasi.objects.select_related("pasien", "layanan", "jadwal", "jadwal__dokter", "jadwal__dokter__user"),
        pk=pk,
    )
    if reservasi.status not in {Reservasi.Status.DIPERIKSA, Reservasi.Status.SELESAI}:
        messages.warning(request, "Rekam medis dapat diinput setelah pemeriksaan dimulai.")
        return redirect("petugas:reservasi_detail", pk=pk)

    instance = RekamMedis.objects.filter(reservasi=reservasi).first()
    if request.method == "POST":
        form = RekamMedisPetugasForm(request.POST, instance=instance)
        if form.is_valid():
            with transaction.atomic():
                rekam = form.save(commit=False)
                rekam.reservasi = reservasi
                rekam.dibuat_oleh = reservasi.jadwal.dokter
                rekam.diinput_oleh = request.user
                rekam.save()
                status_lama = reservasi.status
                reservasi.status = Reservasi.Status.SELESAI
                reservasi.diproses_oleh = request.user
                reservasi.diproses_pada = timezone.now()
                reservasi.save()
                if status_lama != Reservasi.Status.SELESAI:
                    RiwayatStatusReservasi.objects.create(
                        reservasi=reservasi,
                        status_sebelumnya=status_lama,
                        status_baru=Reservasi.Status.SELESAI,
                        dilakukan_oleh=request.user,
                        catatan="Rekam medis dari dokter telah diinput petugas dan pelayanan selesai.",
                    )
            messages.success(request, "Rekam medis berhasil disimpan oleh petugas.")
            return redirect("petugas:reservasi_detail", pk=pk)
    else:
        form = RekamMedisPetugasForm(instance=instance)
    return render(request, "petugas/rekam_medis.html", {"reservasi": reservasi, "form": form})
