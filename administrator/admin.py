from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import (
    JadwalDokter,
    Layanan,
    LogNotifikasi,
    ProfilDokter,
    RekamMedis,
    Reservasi,
    RiwayatJabatan,
    RiwayatStatusReservasi,
    User,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Informasi Smile Care",
            {
                "fields": (
                    "role",
                    "nik",
                    "nomor_whatsapp",
                    "alamat",
                    "status_verifikasi",
                    "alasan_verifikasi",
                    "verifikasi_oleh",
                    "verifikasi_pada",
                    "sudah_diverifikasi",
                )
            },
        ),
    )

    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        (
            "Informasi Smile Care",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "email",
                    "role",
                    "nik",
                    "nomor_whatsapp",
                    "alamat",
                    "status_verifikasi",
                    "sudah_diverifikasi",
                )
            },
        ),
    )

    list_display = (
        "username",
        "first_name",
        "last_name",
        "role",
        "nik",
        "nomor_whatsapp",
        "sudah_diverifikasi",
        "is_active",
    )

    list_filter = (
        "role",
        "status_verifikasi",
        "sudah_diverifikasi",
        "is_active",
        "is_staff",
    )

    search_fields = (
        "username",
        "first_name",
        "last_name",
        "email",
        "nik",
        "nomor_whatsapp",
    )


@admin.register(ProfilDokter)
class ProfilDokterAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "nomor_sip",
        "spesialisasi",
        "aktif",
    )

    list_filter = (
        "aktif",
        "spesialisasi",
    )

    search_fields = (
        "user__username",
        "user__first_name",
        "user__last_name",
        "nomor_sip",
    )


@admin.register(Layanan)
class LayananAdmin(admin.ModelAdmin):
    list_display = (
        "nama",
        "estimasi_durasi",
        "harga",
        "aktif",
    )

    list_filter = ("aktif",)
    search_fields = ("nama",)


@admin.register(JadwalDokter)
class JadwalDokterAdmin(admin.ModelAdmin):
    list_display = (
        "dokter",
        "tanggal",
        "jam_mulai",
        "jam_selesai",
        "kuota",
        "sisa_kuota",
        "aktif",
    )

    list_filter = (
        "tanggal",
        "aktif",
    )

    search_fields = (
        "dokter__user__first_name",
        "dokter__user__last_name",
    )


@admin.register(Reservasi)
class ReservasiAdmin(admin.ModelAdmin):
    list_display = (
        "pasien",
        "nama_dokter",
        "layanan",
        "tanggal_kunjungan",
        "jam_kunjungan",
        "nomor_antrean",
        "status",
    )

    list_filter = (
        "status",
        "layanan",
        "jadwal__tanggal",
    )

    search_fields = (
        "pasien__username",
        "pasien__first_name",
        "pasien__last_name",
    )

    readonly_fields = (
        "dibuat_pada",
        "diperbarui_pada",
    )

    @admin.display(description="Dokter")
    def nama_dokter(self, obj):
        return obj.jadwal.dokter

    @admin.display(description="Tanggal")
    def tanggal_kunjungan(self, obj):
        return obj.jadwal.tanggal

    @admin.display(description="Jam")
    def jam_kunjungan(self, obj):
        return obj.jam_kunjungan or obj.jadwal.jam_mulai


@admin.register(RekamMedis)
class RekamMedisAdmin(admin.ModelAdmin):
    list_display = (
        "reservasi",
        "dibuat_oleh",
        "diinput_oleh",
        "dibuat_pada",
    )

    search_fields = (
        "reservasi__pasien__first_name",
        "reservasi__pasien__last_name",
    )


@admin.register(RiwayatStatusReservasi)
class RiwayatStatusReservasiAdmin(admin.ModelAdmin):
    list_display = (
        "reservasi",
        "status_sebelumnya",
        "status_baru",
        "dilakukan_oleh",
        "dibuat_pada",
    )

    list_filter = (
        "status_baru",
        "dibuat_pada",
    )

    readonly_fields = (
        "reservasi",
        "status_sebelumnya",
        "status_baru",
        "dilakukan_oleh",
        "catatan",
        "dibuat_pada",
    )


@admin.register(RiwayatJabatan)
class RiwayatJabatanAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "jabatan",
        "tanggal_mulai",
        "tanggal_selesai",
        "masih_aktif",
    )

    list_filter = (
        "jabatan",
        "masih_aktif",
    )

    search_fields = (
        "user__username",
        "user__first_name",
        "user__last_name",
    )


@admin.register(LogNotifikasi)
class LogNotifikasiAdmin(admin.ModelAdmin):
    list_display = (
        "nomor_tujuan",
        "penerima",
        "reservasi",
        "berhasil",
        "dibuat_pada",
    )

    list_filter = (
        "berhasil",
        "dibuat_pada",
    )

    readonly_fields = (
        "penerima",
        "reservasi",
        "nomor_tujuan",
        "pesan",
        "berhasil",
        "respons_api",
        "dibuat_pada",
    )


admin.site.site_header = "Administrasi Smile Care"
admin.site.site_title = "Admin Smile Care"
admin.site.index_title = "Dashboard Administrasi Klinik Gigi"