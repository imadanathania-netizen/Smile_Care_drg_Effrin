from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def sinkronkan_status_verifikasi(apps, schema_editor):
    User = apps.get_model("administrator", "User")
    User.objects.filter(sudah_diverifikasi=True).update(status_verifikasi="DITERIMA")
    User.objects.filter(sudah_diverifikasi=False).update(status_verifikasi="MENUNGGU")


class Migration(migrations.Migration):
    dependencies = [
        ("administrator", "0005_alter_reservasi_options_reservasi_jam_kunjungan"),
    ]

    operations = [
        migrations.AlterField(
            model_name="user",
            name="role",
            field=models.CharField(
                choices=[
                    ("ADMINISTRATOR", "Administrator"),
                    ("PETUGAS", "Petugas"),
                    ("DOKTER", "Dokter"),
                    ("PASIEN", "Pasien"),
                ],
                default="PASIEN",
                max_length=20,
                verbose_name="Hak akses",
            ),
        ),
        migrations.AddField(
            model_name="user",
            name="nik",
            field=models.CharField(
                blank=True,
                help_text="Nomor Induk Kependudukan terdiri dari 16 digit.",
                max_length=16,
                null=True,
                unique=True,
                verbose_name="NIK",
            ),
        ),
        migrations.AddField(
            model_name="user",
            name="status_verifikasi",
            field=models.CharField(
                choices=[
                    ("MENUNGGU", "Menunggu verifikasi"),
                    ("DITERIMA", "Diterima"),
                    ("DITOLAK", "Ditolak"),
                ],
                default="MENUNGGU",
                max_length=20,
                verbose_name="Status verifikasi",
            ),
        ),
        migrations.AddField(
            model_name="user",
            name="alasan_verifikasi",
            field=models.TextField(blank=True, verbose_name="Catatan verifikasi"),
        ),
        migrations.AddField(
            model_name="user",
            name="verifikasi_pada",
            field=models.DateTimeField(blank=True, null=True, verbose_name="Diverifikasi pada"),
        ),
        migrations.AddField(
            model_name="user",
            name="verifikasi_oleh",
            field=models.ForeignKey(
                blank=True,
                limit_choices_to={"role": "PETUGAS"},
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="akun_yang_diverifikasi",
                to=settings.AUTH_USER_MODEL,
                verbose_name="Diverifikasi oleh",
            ),
        ),
        migrations.RunPython(sinkronkan_status_verifikasi, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="reservasi",
            name="alasan",
            field=models.TextField(blank=True, verbose_name="Catatan petugas"),
        ),
        migrations.AlterField(
            model_name="reservasi",
            name="diproses_oleh",
            field=models.ForeignKey(
                blank=True,
                limit_choices_to={"role": "PETUGAS"},
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="reservasi_diproses",
                to=settings.AUTH_USER_MODEL,
                verbose_name="Diproses oleh petugas",
            ),
        ),
        migrations.AlterField(
            model_name="rekammedis",
            name="dibuat_oleh",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="rekam_medis",
                to="administrator.profildokter",
                verbose_name="Dokter penanggung jawab",
            ),
        ),
        migrations.AddField(
            model_name="rekammedis",
            name="diinput_oleh",
            field=models.ForeignKey(
                blank=True,
                limit_choices_to={"role": "PETUGAS"},
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="rekam_medis_diinput",
                to=settings.AUTH_USER_MODEL,
                verbose_name="Diinput oleh petugas",
            ),
        ),
        migrations.AlterField(
            model_name="riwayatjabatan",
            name="jabatan",
            field=models.CharField(
                choices=[
                    ("ADMINISTRATOR", "Administrator"),
                    ("PETUGAS", "Petugas"),
                    ("DOKTER", "Dokter"),
                ],
                max_length=20,
                verbose_name="Jabatan",
            ),
        ),
    ]
