from datetime import datetime, timedelta

from django import forms

from administrator.models import Reservasi, User


class ReservasiForm(forms.ModelForm):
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

    jam_kunjungan = forms.ChoiceField(
        label="Jam kunjungan",
        choices=(),
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Reservasi
        fields = ("layanan", "jam_kunjungan", "keluhan")
        widgets = {
            "layanan": forms.Select(attrs={"class": "form-select"}),
            "keluhan": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 5,
                    "placeholder": "Ceritakan keluhan atau tujuan kunjungan Anda...",
                }
            ),
        }

    def __init__(self, *args, jadwal=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.jadwal = jadwal
        self.fields["layanan"].queryset = self.fields["layanan"].queryset.filter(
            aktif=True
        ).order_by("nama")

        pilihan_jam = [("", "Pilih jam kunjungan")]
        if jadwal:
            waktu = datetime.combine(jadwal.tanggal, jadwal.jam_mulai)
            batas = datetime.combine(jadwal.tanggal, jadwal.jam_selesai)
            while waktu < batas:
                nilai = waktu.time().strftime("%H:%M")
                pilihan_jam.append((nilai, f"{nilai} WIB"))
                waktu += timedelta(minutes=15)
        self.fields["jam_kunjungan"].choices = pilihan_jam

        for name, field in self.fields.items():
            if name in self.errors:
                field.widget.attrs["class"] += " is-invalid"

    def clean_jam_kunjungan(self):
        nilai = self.cleaned_data["jam_kunjungan"]
        try:
            jam = datetime.strptime(nilai, "%H:%M").time()
        except (TypeError, ValueError) as error:
            raise forms.ValidationError("Pilih jam kunjungan yang valid.") from error

        if self.jadwal and not (
            self.jadwal.jam_mulai <= jam < self.jadwal.jam_selesai
        ):
            raise forms.ValidationError(
                "Jam kunjungan harus berada di dalam rentang praktik dokter."
            )
        return jam

    def clean_keluhan(self):
        keluhan = " ".join(self.cleaned_data["keluhan"].split())
        if len(keluhan) < 5:
            raise forms.ValidationError("Keluhan minimal terdiri dari 5 karakter.")
        return keluhan


class EditProfilPasienForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "nik",
            "tanggal_lahir",
            "jenis_kelamin",
            "email",
            "nomor_whatsapp",
            "alamat",
        )
        labels = {
            "first_name": "Nama depan",
            "last_name": "Nama belakang",
            "nik": "NIK",
            "tanggal_lahir": "Tanggal lahir",
            "jenis_kelamin": "Jenis kelamin",
            "email": "Alamat email",
            "nomor_whatsapp": "Nomor WhatsApp",
            "alamat": "Alamat lengkap",
        }
        widgets = {
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "nik": forms.TextInput(attrs={"class": "form-control", "maxlength": 16, "inputmode": "numeric"}),
            "tanggal_lahir": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "jenis_kelamin": forms.Select(attrs={"class": "form-select"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "nomor_whatsapp": forms.TextInput(
                attrs={"class": "form-control", "inputmode": "numeric"}
            ),
            "alamat": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


    def clean_nik(self):
        nik = "".join(c for c in (self.cleaned_data.get("nik") or "") if c.isdigit())
        if len(nik) != 16:
            raise forms.ValidationError("NIK harus terdiri dari tepat 16 digit.")
        if User.objects.filter(nik=nik).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("NIK sudah digunakan oleh pasien lain.")
        return nik

    def clean_nomor_whatsapp(self):
        nomor = "".join(c for c in self.cleaned_data["nomor_whatsapp"] if c.isdigit())
        if nomor.startswith("0"):
            nomor = "62" + nomor[1:]
        if not nomor.startswith("62") or not 10 <= len(nomor) <= 15:
            raise forms.ValidationError(
                "Nomor WhatsApp harus diawali 08 atau 62 dan terdiri dari 10–15 digit."
            )
        bentrok = User.objects.filter(nomor_whatsapp=nomor).exclude(pk=self.instance.pk)
        if bentrok.exists():
            raise forms.ValidationError("Nomor WhatsApp sudah digunakan oleh pengguna lain.")
        return nomor

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        bentrok = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if bentrok.exists():
            raise forms.ValidationError("Alamat email sudah digunakan oleh pengguna lain.")
        return email
