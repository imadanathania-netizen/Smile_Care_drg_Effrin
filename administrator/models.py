from datetime import datetime, time, timedelta

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMINISTRATOR = "ADMINISTRATOR", "Administrator"
        PETUGAS = "PETUGAS", "Petugas"
        DOKTER = "DOKTER", "Dokter"
        PASIEN = "PASIEN", "Pasien"

    class StatusVerifikasi(models.TextChoices):
        MENUNGGU = "MENUNGGU", "Menunggu verifikasi"
        DITERIMA = "DITERIMA", "Diterima"
        DITOLAK = "DITOLAK", "Ditolak"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.PASIEN,
        verbose_name="Hak akses",
    )

    nik = models.CharField(
        max_length=16,
        unique=True,
        null=True,
        blank=True,
        verbose_name="NIK",
        help_text="Nomor Induk Kependudukan terdiri dari 16 digit.",
    )

    nomor_whatsapp = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="Nomor WhatsApp",
    )

    alamat = models.TextField(
        blank=True,
        verbose_name="Alamat",
    )

    tanggal_lahir = models.DateField(
        null=True,
        blank=True,
        verbose_name="Tanggal lahir",
    )

    jenis_kelamin = models.CharField(
        max_length=20,
        choices=[
            ("LAKI_LAKI", "Laki-laki"),
            ("PEREMPUAN", "Perempuan"),
        ],
        blank=True,
        verbose_name="Jenis kelamin",
    )

    sudah_diverifikasi = models.BooleanField(
        default=False,
        verbose_name="Sudah diverifikasi",
    )

    status_verifikasi = models.CharField(
        max_length=20,
        choices=StatusVerifikasi.choices,
        default=StatusVerifikasi.MENUNGGU,
        verbose_name="Status verifikasi",
    )

    alasan_verifikasi = models.TextField(
        blank=True,
        verbose_name="Catatan verifikasi",
    )

    verifikasi_oleh = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="akun_yang_diverifikasi",
        limit_choices_to={"role": "PETUGAS"},
        verbose_name="Diverifikasi oleh",
    )

    verifikasi_pada = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Diverifikasi pada",
    )

    class Meta:
        verbose_name = "Pengguna"
        verbose_name_plural = "Pengguna"

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.lower().strip()

        if self.nik:
            self.nik = "".join(karakter for karakter in self.nik if karakter.isdigit())

        if self.is_superuser:
            self.role = self.Role.ADMINISTRATOR
            self.sudah_diverifikasi = True
            self.status_verifikasi = self.StatusVerifikasi.DITERIMA
            self.is_active = True

        super().save(*args, **kwargs)

    @property
    def nama_lengkap(self):
        return self.get_full_name() or self.username

    @property
    def nama_role(self):
        return self.get_role_display()

    @property
    def whatsapp(self):
        return self.nomor_whatsapp

    @property
    def status_verifikasi_label(self):
        return self.get_status_verifikasi_display()

    def __str__(self):
        return self.nama_lengkap


class ProfilDokter(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="profil_dokter",
        limit_choices_to={
            "role": User.Role.DOKTER,
        },
        verbose_name="Akun dokter",
    )

    nomor_sip = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Nomor SIP",
    )

    spesialisasi = models.CharField(
        max_length=150,
        default="Dokter Gigi Umum",
        verbose_name="Spesialisasi",
    )

    biografi = models.TextField(
        blank=True,
        verbose_name="Biografi",
    )

    foto = models.ImageField(
        upload_to="dokter/",
        blank=True,
        null=True,
        verbose_name="Foto",
    )

    aktif = models.BooleanField(
        default=True,
        verbose_name="Aktif",
    )

    dibuat_pada = models.DateTimeField(
        auto_now_add=True,
    )

    diperbarui_pada = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "Profil Dokter"
        verbose_name_plural = "Profil Dokter"
        ordering = [
            "user__first_name",
            "user__last_name",
        ]

    @property
    def nama_dokter(self):
        return f"drg. {self.user.nama_lengkap}"

    @property
    def foto_url(self):
        if self.foto:
            return self.foto.url
        return None

    @property
    def nama_dan_spesialisasi(self):
        return (
            f"{self.nama_dokter} "
            f"({self.spesialisasi})"
        )

    def __str__(self):
        return self.nama_dokter

class Layanan(models.Model):
    nama = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Nama layanan",
    )

    deskripsi = models.TextField(
        blank=True,
        verbose_name="Deskripsi",
    )

    estimasi_durasi = models.PositiveIntegerField(
        default=30,
        help_text="Durasi dalam menit.",
        verbose_name="Estimasi durasi",
    )

    harga = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        verbose_name="Harga",
    )

    aktif = models.BooleanField(
        default=True,
        verbose_name="Aktif",
    )

    dibuat_pada = models.DateTimeField(
        auto_now_add=True,
    )

    diperbarui_pada = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "Layanan"
        verbose_name_plural = "Layanan"
        ordering = [
            "nama",
        ]

    @property
    def harga_format(self):
        return f"Rp {self.harga:,.0f}".replace(",", ".")

    @property
    def durasi_format(self):
        return f"{self.estimasi_durasi} menit"

    @property
    def status(self):
        return "Aktif" if self.aktif else "Tidak Aktif"

    def __str__(self):
        return self.nama

class JadwalDokter(models.Model):
    dokter = models.ForeignKey(
        ProfilDokter,
        on_delete=models.PROTECT,
        related_name="jadwal_praktik",
        verbose_name="Dokter",
    )

    tanggal = models.DateField(
        verbose_name="Tanggal praktik",
    )

    jam_mulai = models.TimeField(
        verbose_name="Jam mulai",
    )

    jam_selesai = models.TimeField(
        verbose_name="Jam selesai",
    )

    kuota = models.PositiveIntegerField(
        default=1,
        verbose_name="Kuota pasien",
    )

    aktif = models.BooleanField(
        default=True,
        verbose_name="Aktif",
    )

    dibuat_pada = models.DateTimeField(
        auto_now_add=True,
    )

    diperbarui_pada = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "Jadwal Dokter"
        verbose_name_plural = "Jadwal Dokter"
        ordering = [
            "tanggal",
            "jam_mulai",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "dokter",
                    "tanggal",
                    "jam_mulai",
                    "jam_selesai",
                ],
                name="jadwal_dokter_tidak_boleh_sama",
            ),
        ]

    def clean(self):
        if (
            self.jam_mulai
            and self.jam_selesai
            and self.jam_selesai <= self.jam_mulai
        ):
            raise ValidationError(
                "Jam selesai harus lebih besar daripada jam mulai."
            )

        if (
            self.tanggal
            and self.tanggal < timezone.localdate()
        ):
            raise ValidationError(
                "Tanggal praktik tidak boleh di masa lalu."
            )

        if self.kuota < 1:
            raise ValidationError(
                "Kuota minimal satu pasien."
            )

        if self.jam_mulai and self.jam_mulai < time(12, 0):
            raise ValidationError(
                "Jam praktik Smile Care dimulai paling awal pukul 12.00 WIB."
            )

        if self.jam_selesai and self.jam_selesai > time(21, 0):
            raise ValidationError(
                "Jam praktik Smile Care berakhir paling lambat pukul 21.00 WIB."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def jumlah_reservasi_aktif(self):
        return self.reservasi.exclude(
            status__in=[
                Reservasi.Status.DITOLAK,
                Reservasi.Status.DIBATALKAN,
            ]
        ).count()

    @property
    def sisa_kuota(self):
        return max(
            self.kuota - self.jumlah_reservasi_aktif,
            0,
        )

    @property
    def masih_tersedia(self):
        return (
            self.aktif
            and self.sisa_kuota > 0
        )

    @property
    def jam_praktik(self):
        return (
            f"{self.jam_mulai.strftime('%H:%M')} - "
            f"{self.jam_selesai.strftime('%H:%M')}"
        )

    @property
    def tanggal_format(self):
        return self.tanggal.strftime("%d-%m-%Y")

    @property
    def jadwal_lengkap(self):
        return (
            f"{self.tanggal_format} | "
            f"{self.jam_praktik}"
        )

    def __str__(self):
        return (
            f"{self.dokter.nama_dokter} | "
            f"{self.jadwal_lengkap}"
        )

class Reservasi(models.Model):

    class Status(models.TextChoices):
        MENUNGGU = "MENUNGGU", "Menunggu konfirmasi"
        DITERIMA = "DITERIMA", "Diterima"
        DITOLAK = "DITOLAK", "Ditolak"
        DIJADWALKAN_ULANG = (
            "DIJADWALKAN_ULANG",
            "Dijadwalkan ulang",
        )
        PASIEN_HADIR = "PASIEN_HADIR", "Pasien hadir"
        DIPERIKSA = "DIPERIKSA", "Sedang diperiksa"
        SELESAI = "SELESAI", "Selesai"
        DIBATALKAN = "DIBATALKAN", "Dibatalkan"

    pasien = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reservasi_pasien",
        limit_choices_to={
            "role": User.Role.PASIEN,
        },
        verbose_name="Pasien",
    )

    layanan = models.ForeignKey(
        Layanan,
        on_delete=models.PROTECT,
        related_name="reservasi",
        verbose_name="Layanan",
    )

    jadwal = models.ForeignKey(
        JadwalDokter,
        on_delete=models.PROTECT,
        related_name="reservasi",
        verbose_name="Jadwal",
    )

    jam_kunjungan = models.TimeField(
        null=True,
        blank=True,
        verbose_name="Jam kunjungan",
        help_text="Jam kedatangan pasien di dalam rentang jadwal praktik dokter.",
    )

    keluhan = models.TextField(
        verbose_name="Keluhan pasien",
    )

    nomor_whatsapp = models.CharField(
        max_length=20,
        verbose_name="Nomor WhatsApp",
    )

    nomor_antrean = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Nomor antrean",
    )

    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.MENUNGGU,
        verbose_name="Status",
    )

    alasan = models.TextField(
        blank=True,
        verbose_name="Catatan petugas",
    )

    diproses_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reservasi_diproses",
        limit_choices_to={
            "role": User.Role.PETUGAS,
        },
        verbose_name="Diproses oleh petugas",
    )

    diproses_pada = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="Diproses pada",
    )

    dibuat_pada = models.DateTimeField(
        auto_now_add=True,
    )

    diperbarui_pada = models.DateTimeField(
        auto_now=True,
    )    

    class Meta:
        verbose_name = "Registrasi Kunjungan"
        verbose_name_plural = "Registrasi Kunjungan"

        ordering = [
            "-jadwal__tanggal",
            "-jam_kunjungan",
        ]

    def clean(self):
        if not self.jadwal_id:
            return

        if not self.jam_kunjungan:
            self.jam_kunjungan = self.jadwal.jam_mulai

        if self.jam_kunjungan.minute % 15 != 0 or self.jam_kunjungan.second != 0:
            raise ValidationError(
                {
                    "jam_kunjungan": (
                        "Jam kunjungan harus menggunakan interval 15 menit, "
                        "misalnya 12.00, 12.15, atau 12.30."
                    )
                }
            )

        if not (
            self.jadwal.jam_mulai
            <= self.jam_kunjungan
            < self.jadwal.jam_selesai
        ):
            raise ValidationError(
                {
                    "jam_kunjungan": (
                        "Jam kunjungan harus berada di dalam rentang "
                        f"praktik {self.jadwal.jam_mulai.strftime('%H:%M')}–"
                        f"{self.jadwal.jam_selesai.strftime('%H:%M')} WIB."
                    )
                }
            )

        waktu_mulai = datetime.combine(
            self.jadwal.tanggal,
            self.jam_kunjungan,
        )
        waktu_selesai = waktu_mulai + timedelta(
            minutes=self.layanan.estimasi_durasi
        )
        batas_selesai = datetime.combine(
            self.jadwal.tanggal,
            self.jadwal.jam_selesai,
        )

        if waktu_selesai > batas_selesai:
            raise ValidationError(
                {
                    "jam_kunjungan": (
                        "Waktu layanan melewati jam selesai praktik. "
                        "Silakan pilih jam yang lebih awal."
                    )
                }
            )

        reservasi_aktif = (
            self.jadwal.reservasi
            .exclude(pk=self.pk)
            .exclude(
                status__in=[
                    self.Status.DITOLAK,
                    self.Status.DIBATALKAN,
                ]
            )
            .count()
        )

        if (
            self.status
            not in [
                self.Status.DITOLAK,
                self.Status.DIBATALKAN,
            ]
            and reservasi_aktif >= self.jadwal.kuota
        ):
            raise ValidationError(
                "Kuota pada jadwal praktik tersebut sudah penuh."
            )

        reservasi_lain = (
            Reservasi.objects.filter(
                jadwal__dokter=self.jadwal.dokter,
                jadwal__tanggal=self.jadwal.tanggal,
            )
            .exclude(pk=self.pk)
            .exclude(
                status__in=[
                    self.Status.DITOLAK,
                    self.Status.DIBATALKAN,
                ]
            )
            .select_related("jadwal", "layanan")
        )

        for reservasi in reservasi_lain:
            jam_lain = (
                reservasi.jam_kunjungan
                or reservasi.jadwal.jam_mulai
            )
            mulai_lain = datetime.combine(
                reservasi.jadwal.tanggal,
                jam_lain,
            )
            selesai_lain = mulai_lain + timedelta(
                minutes=reservasi.layanan.estimasi_durasi
            )

            if waktu_mulai < selesai_lain and waktu_selesai > mulai_lain:
                raise ValidationError(
                    {
                        "jam_kunjungan": (
                            "Jam tersebut bertabrakan dengan registrasi kunjungan lain. "
                            "Silakan pilih waktu yang berbeda."
                        )
                    }
                )

    def save(self, *args, **kwargs):
        if self.jadwal_id and not self.jam_kunjungan:
            self.jam_kunjungan = self.jadwal.jam_mulai
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def kode_reservasi(self):
        return f"SC-{self.pk:06d}" if self.pk else "SC-000000"

    @property
    def dokter(self):
        return self.jadwal.dokter

    @property
    def tanggal_reservasi(self):
        return self.jadwal.tanggal

    @property
    def jam_reservasi(self):
        jam_mulai = self.jam_kunjungan or self.jadwal.jam_mulai
        waktu_mulai = datetime.combine(
            self.jadwal.tanggal,
            jam_mulai,
        )
        waktu_selesai = waktu_mulai + timedelta(
            minutes=self.layanan.estimasi_durasi
        )
        return (
            f"{jam_mulai.strftime('%H:%M')} - "
            f"{waktu_selesai.time().strftime('%H:%M')}"
        )

    @property
    def jam_kunjungan_format(self):
        jam = self.jam_kunjungan or self.jadwal.jam_mulai
        return jam.strftime("%H:%M")

    @property
    def status_label(self):
        return self.get_status_display()

    @property
    def boleh_dibatalkan(self):
        return self.status in [
            self.Status.MENUNGGU,
            self.Status.DITERIMA,
        ]    

    def __str__(self):
        return (
            f"{self.pasien.nama_lengkap} | "
            f"{self.layanan.nama} | "
            f"{self.jadwal.tanggal.strftime('%d-%m-%Y')}"
        )

class RiwayatStatusReservasi(models.Model):
    reservasi = models.ForeignKey(
        Reservasi,
        on_delete=models.CASCADE,
        related_name="riwayat_status",
        verbose_name="Registrasi Kunjungan",
    )

    status_sebelumnya = models.CharField(
        max_length=30,
        choices=Reservasi.Status.choices,
        blank=True,
        verbose_name="Status sebelumnya",
    )

    status_baru = models.CharField(
        max_length=30,
        choices=Reservasi.Status.choices,
        verbose_name="Status baru",
    )

    dilakukan_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="perubahan_status_reservasi",
        verbose_name="Dilakukan oleh",
    )

    catatan = models.TextField(
        blank=True,
        verbose_name="Catatan",
    )

    dibuat_pada = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Riwayat Status Registrasi Kunjungan"
        verbose_name_plural = "Riwayat Status Registrasi Kunjungan"

        ordering = [
            "-dibuat_pada",
        ]

    @property
    def nama_petugas(self):
        if self.dilakukan_oleh:
            return self.dilakukan_oleh.nama_lengkap
        return "-"

    @property
    def perubahan_status(self):
        if self.status_sebelumnya:
            return (
                f"{self.get_status_sebelumnya_display()} → "
                f"{self.get_status_baru_display()}"
            )
        return self.get_status_baru_display()

    def __str__(self):
        return (
            f"{self.reservasi.pasien.nama_lengkap} - "
            f"{self.get_status_baru_display()}"
        )

class RekamMedis(models.Model):
    reservasi = models.OneToOneField(
        Reservasi,
        on_delete=models.PROTECT,
        related_name="rekam_medis",
        verbose_name="Registrasi Kunjungan",
    )

    diagnosis = models.TextField(
        verbose_name="Diagnosis",
    )

    tindakan = models.TextField(
        verbose_name="Tindakan",
    )

    resep_obat = models.TextField(
        blank=True,
        verbose_name="Resep obat",
    )

    catatan_pasien = models.TextField(
        blank=True,
        help_text="Catatan yang dapat dilihat pasien.",
        verbose_name="Catatan pasien",
    )

    catatan_internal = models.TextField(
        blank=True,
        help_text="Catatan ini hanya dapat dilihat dokter dan petugas.",
        verbose_name="Catatan internal",
    )

    dibuat_oleh = models.ForeignKey(
        ProfilDokter,
        on_delete=models.PROTECT,
        related_name="rekam_medis",
        verbose_name="Dokter penanggung jawab",
    )

    diinput_oleh = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="rekam_medis_diinput",
        limit_choices_to={"role": User.Role.PETUGAS},
        verbose_name="Diinput oleh petugas",
    )

    dibuat_pada = models.DateTimeField(
        auto_now_add=True,
    )

    diperbarui_pada = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "Rekam Medis"
        verbose_name_plural = "Rekam Medis"

    def clean(self):
        if (
            self.reservasi_id
            and self.dibuat_oleh_id
            and self.reservasi.jadwal.dokter_id != self.dibuat_oleh_id
        ):
            raise ValidationError(
                "Rekam medis hanya boleh dibuat oleh dokter yang menangani pasien."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def pasien(self):
        return self.reservasi.pasien

    @property
    def dokter(self):
        return self.dibuat_oleh

    @property
    def layanan(self):
        return self.reservasi.layanan

    @property
    def tanggal_pemeriksaan(self):
        return self.reservasi.jadwal.tanggal

    def __str__(self):
        return (
            f"Rekam Medis - "
            f"{self.pasien.nama_lengkap}"
        )

class RiwayatJabatan(models.Model):
    class Jabatan(models.TextChoices):
        ADMINISTRATOR = "ADMINISTRATOR", "Administrator"
        PETUGAS = "PETUGAS", "Petugas"
        DOKTER = "DOKTER", "Dokter"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="riwayat_jabatan",
        verbose_name="Pengguna",
    )

    jabatan = models.CharField(
        max_length=20,
        choices=Jabatan.choices,
        verbose_name="Jabatan",
    )

    tanggal_mulai = models.DateField(
        verbose_name="Tanggal mulai",
    )

    tanggal_selesai = models.DateField(
        null=True,
        blank=True,
        verbose_name="Tanggal selesai",
    )

    masih_aktif = models.BooleanField(
        default=True,
        verbose_name="Masih aktif",
    )

    keterangan = models.TextField(
        blank=True,
        verbose_name="Keterangan",
    )

    dibuat_pada = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Riwayat Jabatan"
        verbose_name_plural = "Riwayat Jabatan"
        ordering = [
            "-tanggal_mulai",
        ]

    def clean(self):
        if (
            self.tanggal_selesai
            and self.tanggal_selesai < self.tanggal_mulai
        ):
            raise ValidationError(
                "Tanggal selesai tidak boleh sebelum tanggal mulai."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def status_jabatan(self):
        return (
            "Aktif"
            if self.masih_aktif
            else "Tidak Aktif"
        )

    @property
    def nama_jabatan(self):
        return self.get_jabatan_display()

    def __str__(self):
        return (
            f"{self.user.nama_lengkap} - "
            f"{self.nama_jabatan}"
        )

class LogNotifikasi(models.Model):
    penerima = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="log_notifikasi",
        verbose_name="Penerima",
    )

    reservasi = models.ForeignKey(
        Reservasi,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="log_notifikasi",
        verbose_name="Registrasi Kunjungan",
    )

    nomor_tujuan = models.CharField(
        max_length=20,
        verbose_name="Nomor tujuan",
    )

    pesan = models.TextField(
        verbose_name="Pesan",
    )

    berhasil = models.BooleanField(
        default=False,
        verbose_name="Berhasil",
    )

    respons_api = models.TextField(
        blank=True,
        verbose_name="Respons API",
    )

    dibuat_pada = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        verbose_name = "Log Notifikasi"
        verbose_name_plural = "Log Notifikasi"

        ordering = [
            "-dibuat_pada",
        ]

    @property
    def status_pengiriman(self):
        return (
            "Berhasil"
            if self.berhasil
            else "Gagal"
        )

    @property
    def nama_penerima(self):
        if self.penerima:
            return self.penerima.nama_lengkap
        return self.nomor_tujuan

    def __str__(self):
        return (
            f"{self.nama_penerima} - "
            f"{self.status_pengiriman}"
        )