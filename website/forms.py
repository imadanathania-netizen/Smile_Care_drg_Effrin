from datetime import datetime, time, timedelta

from django import forms
from django.utils import timezone

from administrator.models import JadwalDokter, Layanan, ProfilDokter, User


class ReservasiPublikForm(forms.Form):
    JENIS_KELAMIN = [
        ("LAKI_LAKI", "Laki-laki"),
        ("PEREMPUAN", "Perempuan"),
    ]

    nama = forms.CharField(
        label="",
        max_length=150,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Nama lengkap",
                "autocomplete": "name",
            }
        ),
    )

    nik = forms.CharField(
        label="",
        max_length=16,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "16 digit NIK",
                "autocomplete": "off",
                "inputmode": "numeric",
                "maxlength": "16",
            }
        ),
    )

    tanggal_lahir = forms.DateField(
        label="",
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": "form-control",
            }
        ),
    )

    jenis_kelamin = forms.ChoiceField(
        label="",
        choices=JENIS_KELAMIN,
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    alamat = forms.CharField(
        label="",
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "placeholder": "Alamat lengkap",
            }
        ),
    )

    no_hp = forms.CharField(
        label="",
        max_length=20,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "08xxxxxxxxxx",
                "autocomplete": "tel",
                "inputmode": "numeric",
            }
        ),
    )

    dokter = forms.ModelChoiceField(
        label="",
        queryset=ProfilDokter.objects.none(),
        empty_label="Pilih dokter",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    layanan = forms.ModelChoiceField(
        label="",
        queryset=Layanan.objects.none(),
        empty_label="Pilih layanan",
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    tanggal = forms.DateField(
        label="",
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": "form-control",
            }
        ),
    )

    jam = forms.TimeField(
        label="",
        widget=forms.TimeInput(
            attrs={
                "type": "time",
                "class": "form-control",
                "step": "900",
                "min": "12:00",
                "max": "20:45",
            }
        ),
    )

    keluhan = forms.CharField(
        label="",
        min_length=5,
        max_length=1000,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Tuliskan keluhan yang dirasakan...",
            }
        ),
    )

    persetujuan = forms.BooleanField(
        required=True,
        label=(
            "Saya memastikan data yang diisi sudah benar dan bersedia "
            "dihubungi Smile Care terkait registrasi kunjungan."
        ),
        error_messages={
            "required": "Persetujuan wajib dicentang sebelum mengirim registrasi kunjungan."
        },
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        dokter_queryset = (
            ProfilDokter.objects.filter(
                aktif=True,
                user__is_active=True,
            )
            .select_related("user")
            .order_by("user__first_name", "user__last_name")
        )
        self.fields["dokter"].queryset = dokter_queryset
        if dokter_queryset.count() == 1:
            self.fields["dokter"].initial = dokter_queryset.first()

        self.fields["layanan"].queryset = Layanan.objects.filter(
            aktif=True
        ).order_by("nama")
        self.fields["tanggal"].widget.attrs["min"] = (
            timezone.localdate().isoformat()
        )

        for nama, field in self.fields.items():
            if nama in self.errors:
                field.widget.attrs["class"] += " is-invalid"

    def clean_nik(self):
        nik = "".join(
            karakter for karakter in self.cleaned_data["nik"] if karakter.isdigit()
        )
        if len(nik) != 16:
            raise forms.ValidationError("NIK harus terdiri dari tepat 16 digit.")
        pengguna = User.objects.filter(nik=nik).first()
        if pengguna and pengguna.role != User.Role.PASIEN:
            raise forms.ValidationError("NIK sudah digunakan oleh pengguna lain.")
        return nik

    def clean_nama(self):
        nama = " ".join(self.cleaned_data["nama"].split())
        if len(nama) < 3:
            raise forms.ValidationError("Nama lengkap minimal 3 karakter.")
        return nama

    def clean_no_hp(self):
        nomor = "".join(
            karakter
            for karakter in self.cleaned_data["no_hp"]
            if karakter.isdigit()
        )

        if nomor.startswith("0"):
            nomor = "62" + nomor[1:]

        if not nomor.startswith("62"):
            raise forms.ValidationError(
                "Nomor HP harus diawali 08 atau 62."
            )

        if len(nomor) < 10 or len(nomor) > 15:
            raise forms.ValidationError("Nomor HP tidak valid.")

        return nomor

    def clean_tanggal_lahir(self):
        tanggal_lahir = self.cleaned_data["tanggal_lahir"]
        if tanggal_lahir >= timezone.localdate():
            raise forms.ValidationError(
                "Tanggal lahir harus lebih awal dari hari ini."
            )
        return tanggal_lahir

    def clean_tanggal(self):
        tanggal = self.cleaned_data["tanggal"]
        if tanggal < timezone.localdate():
            raise forms.ValidationError(
                "Tanggal registrasi kunjungan tidak boleh di masa lalu."
            )
        return tanggal

    def clean(self):
        cleaned_data = super().clean()
        jam = cleaned_data.get("jam")
        layanan = cleaned_data.get("layanan")
        dokter = cleaned_data.get("dokter")
        tanggal = cleaned_data.get("tanggal")
        nik = cleaned_data.get("nik")
        nomor = cleaned_data.get("no_hp")
        tanggal_lahir = cleaned_data.get("tanggal_lahir")

        if nik:
            pasien = User.objects.filter(role=User.Role.PASIEN, nik=nik).first()
            if pasien:
                if pasien.nomor_whatsapp and nomor and pasien.nomor_whatsapp != nomor:
                    self.add_error(
                        "no_hp",
                        "Nomor WhatsApp tidak cocok dengan pasien yang memiliki NIK tersebut.",
                    )
                if pasien.tanggal_lahir and tanggal_lahir and pasien.tanggal_lahir != tanggal_lahir:
                    self.add_error(
                        "tanggal_lahir",
                        "Tanggal lahir tidak cocok dengan pasien yang memiliki NIK tersebut.",
                    )

        if not jam:
            return cleaned_data

        if jam.minute % 15 != 0 or jam.second != 0:
            self.add_error(
                "jam",
                "Pilih jam dengan interval 15 menit, misalnya 12.00, 12.15, atau 12.30.",
            )
            return cleaned_data

        if jam < time(12, 0) or jam >= time(21, 0):
            self.add_error(
                "jam",
                "Jam praktik Smile Care adalah pukul 12.00–21.00 WIB.",
            )
            return cleaned_data

        if layanan and tanggal:
            mulai = datetime.combine(tanggal, jam)
            selesai = mulai + timedelta(minutes=layanan.estimasi_durasi)
            if selesai.time() > time(21, 0):
                self.add_error(
                    "jam",
                    "Pilih jam yang masih memungkinkan layanan selesai sebelum 21.00 WIB.",
                )
                return cleaned_data

            if dokter and not JadwalDokter.objects.filter(
                dokter=dokter,
                tanggal=tanggal,
                aktif=True,
                jam_mulai__lte=jam,
                jam_selesai__gte=selesai.time(),
            ).exists():
                self.add_error(
                    "jam",
                    "Dokter tidak memiliki jadwal praktik pada tanggal dan jam tersebut.",
                )

        return cleaned_data


class CekStatusReservasiForm(forms.Form):
    kode_reservasi = forms.CharField(
        label="Kode registrasi",
        max_length=20,
        widget=forms.TextInput(
            attrs={
                "class": "form-control form-control-lg",
                "placeholder": "Contoh: SC-000001",
                "autocomplete": "off",
            }
        ),
    )
    nomor_whatsapp = forms.CharField(
        label="Nomor WhatsApp",
        max_length=20,
        widget=forms.TextInput(
            attrs={
                "class": "form-control form-control-lg",
                "placeholder": "Nomor yang digunakan saat registrasi kunjungan",
                "inputmode": "numeric",
                "autocomplete": "tel",
            }
        ),
    )

    def clean_kode_reservasi(self):
        kode = self.cleaned_data["kode_reservasi"].upper().strip()
        kode = kode.replace(" ", "")
        if not kode.startswith("SC-") or not kode[3:].isdigit():
            raise forms.ValidationError(
                "Format kode registrasi tidak valid. Contoh: SC-000001."
            )
        return kode

    def clean_nomor_whatsapp(self):
        nomor = "".join(
            karakter
            for karakter in self.cleaned_data["nomor_whatsapp"]
            if karakter.isdigit()
        )
        if nomor.startswith("0"):
            nomor = "62" + nomor[1:]
        if not nomor.startswith("62") or not 10 <= len(nomor) <= 15:
            raise forms.ValidationError("Nomor WhatsApp tidak valid.")
        return nomor
