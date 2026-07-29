from datetime import datetime, timedelta

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from administrator.models import (
    JadwalDokter,
    Layanan,
    ProfilDokter,
    Reservasi,
    RiwayatStatusReservasi,
    User,
)

from .forms import CekStatusReservasiForm, ReservasiPublikForm


def _dokter_aktif():
    return (
        ProfilDokter.objects.filter(
            aktif=True,
            user__is_active=True,
        )
        .select_related("user")
        .order_by("user__first_name", "user__last_name")
    )


def _dokter_utama():
    return _dokter_aktif().order_by("pk").first()


def _nama_pasien(nama):
    bagian = nama.split(maxsplit=1)
    nama_depan = bagian[0]
    nama_belakang = bagian[1] if len(bagian) > 1 else ""
    return nama_depan, nama_belakang


def _username_pasien(nomor_hp):
    dasar = f"pasien_{nomor_hp}"
    username = dasar
    urutan = 1

    while User.objects.filter(username=username).exclude(
        role=User.Role.PASIEN,
        nomor_whatsapp=nomor_hp,
    ).exists():
        urutan += 1
        username = f"{dasar}_{urutan}"

    return username


def home(request):
    layanan = Layanan.objects.filter(aktif=True).order_by("nama")[:4]
    dokter = _dokter_utama()

    return render(
        request,
        "website/home.html",
        {
            "layanan_list": layanan,
            "dokter": dokter,
            "jumlah_dokter": _dokter_aktif().count(),
        },
    )


def dokter(request):
    dokter_list = _dokter_aktif()
    return render(
        request,
        "website/dokter.html",
        {
            "dokter": dokter_list.first(),
            "dokter_list": dokter_list,
        },
    )


def layanan(request):
    return render(
        request,
        "website/layanan.html",
        {
            "layanan_list": Layanan.objects.filter(aktif=True).order_by("nama"),
        },
    )


def jadwal(request):
    dokter_list = _dokter_aktif()
    jadwal_list = (
        JadwalDokter.objects.filter(
            dokter__in=dokter_list,
            aktif=True,
            tanggal__gte=timezone.localdate(),
        )
        .select_related("dokter", "dokter__user")
        .order_by("tanggal", "jam_mulai")[:30]
    )

    return render(
        request,
        "website/jadwal.html",
        {
            "dokter": dokter_list.first(),
            "dokter_list": dokter_list,
            "jadwal_list": jadwal_list,
        },
    )


def reservasi(request):
    if request.method == "POST":
        form = ReservasiPublikForm(request.POST)

        if form.is_valid():
            try:
                with transaction.atomic():
                    dokter_obj = form.cleaned_data["dokter"]
                    nama_depan, nama_belakang = _nama_pasien(
                        form.cleaned_data["nama"]
                    )
                    nomor_hp = form.cleaned_data["no_hp"]
                    nik = form.cleaned_data["nik"]

                    # NIK menjadi penghubung utama antara registrasi kunjungan publik
                    # dan akun pasien. Nomor WhatsApp dipakai sebagai pemeriksaan tambahan.
                    pasien = User.objects.filter(
                        role=User.Role.PASIEN,
                        nik=nik,
                    ).first()

                    pasien_nomor = User.objects.filter(
                        role=User.Role.PASIEN,
                        nomor_whatsapp=nomor_hp,
                    ).first()

                    if pasien and pasien_nomor and pasien.pk != pasien_nomor.pk:
                        raise ValidationError(
                            "NIK dan nomor WhatsApp terhubung ke dua data pasien yang berbeda. "
                            "Silakan hubungi petugas Smile Care."
                        )

                    if pasien is None and pasien_nomor:
                        if pasien_nomor.nik and pasien_nomor.nik != nik:
                            raise ValidationError(
                                "Nomor WhatsApp sudah terhubung dengan NIK pasien lain."
                            )
                        pasien = pasien_nomor

                    pasien_baru_publik = pasien is None
                    if pasien_baru_publik:
                        pasien = User(
                            username=_username_pasien(nomor_hp),
                            role=User.Role.PASIEN,
                            nik=nik,
                        )
                        pasien.set_unusable_password()

                    pasien.first_name = nama_depan
                    pasien.last_name = nama_belakang
                    pasien.nik = nik
                    pasien.nomor_whatsapp = nomor_hp
                    pasien.alamat = form.cleaned_data["alamat"]
                    pasien.tanggal_lahir = form.cleaned_data["tanggal_lahir"]
                    pasien.jenis_kelamin = form.cleaned_data["jenis_kelamin"]
                    if pasien_baru_publik:
                        # Data pasien publik belum memiliki akun login, tetapi tetap
                        # memakai baris pengguna yang sama agar dapat ditautkan ketika
                        # pasien membuat akun menggunakan NIK yang sama.
                        pasien.is_active = False
                        pasien.sudah_diverifikasi = True
                        pasien.status_verifikasi = User.StatusVerifikasi.DITERIMA
                        pasien.alasan_verifikasi = (
                            "Data pasien dibuat melalui registrasi kunjungan tanpa akun login."
                        )
                    pasien.save()

                    layanan_obj = form.cleaned_data["layanan"]
                    tanggal = form.cleaned_data["tanggal"]
                    jam_mulai = form.cleaned_data["jam"]
                    waktu_mulai = datetime.combine(tanggal, jam_mulai)
                    waktu_selesai = waktu_mulai + timedelta(
                        minutes=layanan_obj.estimasi_durasi
                    )

                    jadwal_obj = (
                        JadwalDokter.objects.filter(
                            dokter=dokter_obj,
                            tanggal=tanggal,
                            aktif=True,
                            jam_mulai__lte=jam_mulai,
                            jam_selesai__gte=waktu_selesai.time(),
                        )
                        .order_by("jam_mulai")
                        .first()
                    )

                    if jadwal_obj is None:
                        raise ValidationError(
                            "Dokter tidak memiliki jadwal praktik pada tanggal dan jam tersebut."
                        )

                    if not jadwal_obj.masih_tersedia:
                        raise ValidationError(
                            "Kuota praktik pada tanggal tersebut sudah penuh."
                        )

                    reservasi_obj = Reservasi.objects.create(
                        pasien=pasien,
                        layanan=layanan_obj,
                        jadwal=jadwal_obj,
                        jam_kunjungan=jam_mulai,
                        keluhan=form.cleaned_data["keluhan"],
                        nomor_whatsapp=nomor_hp,
                        status=Reservasi.Status.MENUNGGU,
                    )

                    RiwayatStatusReservasi.objects.create(
                        reservasi=reservasi_obj,
                        status_sebelumnya="",
                        status_baru=Reservasi.Status.MENUNGGU,
                        catatan="Registrasi kunjungan dibuat melalui halaman depan Smile Care.",
                    )

                    request.session["reservasi_terakhir_id"] = reservasi_obj.pk

                messages.success(
                    request,
                    "Registrasi kunjungan berhasil dikirim dan menunggu konfirmasi petugas.",
                )
                return redirect("reservasi_berhasil")

            except (ValidationError, IntegrityError) as error:
                pesan = (
                    error.messages[0]
                    if isinstance(error, ValidationError)
                    else "Data registrasi kunjungan bentrok. Silakan pilih jadwal lain."
                )
                form.add_error(None, pesan)
    else:
        form = ReservasiPublikForm()

    return render(
        request,
        "website/reservasi.html",
        {
            "form": form,
            "dokter": _dokter_utama(),
            "jumlah_dokter": _dokter_aktif().count(),
        },
    )


def reservasi_berhasil(request):
    reservasi_id = request.session.get("reservasi_terakhir_id")
    reservasi_obj = None

    if reservasi_id:
        reservasi_obj = (
            Reservasi.objects.filter(pk=reservasi_id)
            .select_related(
                "pasien",
                "layanan",
                "jadwal",
                "jadwal__dokter",
                "jadwal__dokter__user",
            )
            .first()
        )

    return render(
        request,
        "website/reservasi_berhasil.html",
        {
            "reservasi": reservasi_obj,
        },
    )


def cek_status_reservasi(request):
    reservasi_obj = None

    if request.method == "POST":
        form = CekStatusReservasiForm(request.POST)
        if form.is_valid():
            kode = form.cleaned_data["kode_reservasi"]
            nomor = form.cleaned_data["nomor_whatsapp"]
            reservasi_id = int(kode.split("-", 1)[1])

            reservasi_obj = (
                Reservasi.objects.filter(
                    pk=reservasi_id,
                    nomor_whatsapp=nomor,
                )
                .select_related(
                    "pasien",
                    "layanan",
                    "jadwal",
                    "jadwal__dokter",
                    "jadwal__dokter__user",
                )
                .prefetch_related("riwayat_status")
                .first()
            )

            if reservasi_obj is None:
                form.add_error(
                    None,
                    "Kode registrasi dan nomor WhatsApp tidak cocok. Periksa kembali data Anda.",
                )
    else:
        initial = {}
        reservasi_id = request.session.get("reservasi_terakhir_id")
        if reservasi_id:
            terakhir = Reservasi.objects.filter(pk=reservasi_id).first()
            if terakhir:
                initial = {
                    "kode_reservasi": terakhir.kode_reservasi,
                    "nomor_whatsapp": terakhir.nomor_whatsapp,
                }
        form = CekStatusReservasiForm(initial=initial)

    return render(
        request,
        "website/cek_status.html",
        {
            "form": form,
            "reservasi": reservasi_obj,
        },
    )
