from datetime import time, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from administrator.models import JadwalDokter, Layanan, ProfilDokter, RekamMedis, Reservasi, User


class Command(BaseCommand):
    help = "Menyiapkan drg. Effrin sebagai dokter awal dan layanan awal Smile Care."

    @transaction.atomic
    def handle(self, *args, **options):
        admin_user, admin_dibuat = User.objects.get_or_create(
            username="adminsmile",
            defaults={
                "first_name": "Administrator",
                "email": "admin@smilecare.local",
                "role": User.Role.ADMINISTRATOR,
                "is_active": True,
                "is_staff": True,
                "sudah_diverifikasi": True,
            },
        )
        admin_user.role = User.Role.ADMINISTRATOR
        admin_user.is_active = True
        admin_user.is_staff = True
        admin_user.sudah_diverifikasi = True
        admin_user.status_verifikasi = User.StatusVerifikasi.DITERIMA
        admin_user.set_password("AdminSmile123!")
        admin_user.save()


        petugas_user, _ = User.objects.get_or_create(
            username="petugassmile",
            defaults={
                "first_name": "Petugas",
                "last_name": "Smile Care",
                "email": "petugas@smilecare.local",
                "nomor_whatsapp": "628123456700",
                "role": User.Role.PETUGAS,
                "is_active": True,
                "sudah_diverifikasi": True,
                "status_verifikasi": User.StatusVerifikasi.DITERIMA,
            },
        )
        petugas_user.first_name = "Petugas"
        petugas_user.last_name = "Smile Care"
        petugas_user.email = "petugas@smilecare.local"
        petugas_user.nomor_whatsapp = "628123456700"
        petugas_user.role = User.Role.PETUGAS
        petugas_user.is_active = True
        petugas_user.sudah_diverifikasi = True
        petugas_user.status_verifikasi = User.StatusVerifikasi.DITERIMA
        petugas_user.set_password("PetugasSmile123!")
        petugas_user.save()

        # Sinkronkan data contoh lama agar sesuai pembagian hak akses terbaru.
        Reservasi.objects.filter(
            diproses_oleh__role=User.Role.ADMINISTRATOR,
        ).update(diproses_oleh=petugas_user)
        RekamMedis.objects.filter(diinput_oleh__isnull=True).update(
            diinput_oleh=petugas_user
        )

        dokter_user, dibuat = User.objects.get_or_create(
            username="effrin",
            defaults={
                "first_name": "Effrin",
                "email": "effrin@gmail.com",
                "nomor_whatsapp": "628123456789",
                "role": User.Role.DOKTER,
                "is_active": True,
                "sudah_diverifikasi": True,
            },
        )

        dokter_user.first_name = "Effrin"
        dokter_user.last_name = ""
        dokter_user.email = "effrin@gmail.com"
        dokter_user.nomor_whatsapp = "628123456789"
        dokter_user.role = User.Role.DOKTER
        dokter_user.is_active = True
        dokter_user.sudah_diverifikasi = True
        dokter_user.status_verifikasi = User.StatusVerifikasi.DITERIMA
        dokter_user.set_password("Effrin123!")
        dokter_user.save()

        pasien_demo, _ = User.objects.get_or_create(
            username="sitirahma",
            defaults={
                "first_name": "Siti",
                "last_name": "Rahma",
                "email": "siti.rahma@example.com",
                "nomor_whatsapp": "628123400001",
                "nik": "3513014401010001",
                "alamat": "Jl. Sehat No. 10, Probolinggo",
                "role": User.Role.PASIEN,
                "is_active": True,
                "sudah_diverifikasi": True,
            },
        )
        pasien_demo.first_name = "Siti"
        pasien_demo.last_name = "Rahma"
        pasien_demo.email = "siti.rahma@example.com"
        pasien_demo.nomor_whatsapp = "628123400001"
        pasien_demo.nik = "3513014401010001"
        pasien_demo.alamat = "Jl. Sehat No. 10, Probolinggo"
        pasien_demo.role = User.Role.PASIEN
        pasien_demo.is_active = True
        pasien_demo.sudah_diverifikasi = True
        pasien_demo.status_verifikasi = User.StatusVerifikasi.DITERIMA
        pasien_demo.verifikasi_oleh = petugas_user
        pasien_demo.verifikasi_pada = timezone.now()
        pasien_demo.set_password("PasienSmile123!")
        pasien_demo.save()

        profil, _ = ProfilDokter.objects.update_or_create(
            user=dokter_user,
            defaults={
                "nomor_sip": "SIP-001-SMILECARE",
                "spesialisasi": "Dokter Gigi Umum",
                "biografi": (
                    "Dokter gigi yang memberikan pemeriksaan, konsultasi, "
                    "dan perawatan gigi umum di Smile Care."
                ),
                "foto": "dokter/dokter-effrin.jpg",
                "aktif": True,
            },
        )

        layanan_awal = [
            ("Konsultasi Gigi", 30, 75000),
            ("Pemeriksaan Gigi", 30, 100000),
            ("Pembersihan Karang Gigi", 45, 250000),
            ("Penambalan Gigi", 45, 300000),
            ("Pencabutan Gigi", 60, 350000),
            ("Bleaching Gigi", 60, 500000),
        ]

        for nama, durasi, harga in layanan_awal:
            Layanan.objects.update_or_create(
                nama=nama,
                defaults={
                    "deskripsi": f"Layanan {nama.lower()} di Smile Care.",
                    "estimasi_durasi": durasi,
                    "harga": harga,
                    "aktif": True,
                },
            )


        # Buat contoh jadwal praktik mulai pukul 12.00 WIB.
        # Jadwal adalah rentang praktik; pasien tetap memilih jam kunjungan yang tepat.
        tanggal = timezone.localdate() + timedelta(days=1)
        jadwal_dibuat = 0
        while jadwal_dibuat < 3:
            if tanggal.weekday() != 6:  # Klinik libur hari Minggu.
                JadwalDokter.objects.get_or_create(
                    dokter=profil,
                    tanggal=tanggal,
                    jam_mulai=time(12, 0),
                    jam_selesai=time(21, 0),
                    defaults={
                        "kuota": 12,
                        "aktif": True,
                    },
                )
                jadwal_dibuat += 1
            tanggal += timedelta(days=1)

        self.stdout.write(
            self.style.SUCCESS(
                f"Smile Care siap digunakan dengan dokter {profil.nama_dokter}."
            )
        )
