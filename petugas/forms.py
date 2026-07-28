from django import forms

from administrator.models import RekamMedis, Reservasi, User


class VerifikasiRegistrasiForm(forms.Form):
    keputusan = forms.ChoiceField(
        label="Keputusan petugas",
        choices=(
            (User.StatusVerifikasi.DITERIMA, "Terima registrasi"),
            (User.StatusVerifikasi.DITOLAK, "Tolak registrasi"),
        ),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    catatan = forms.CharField(
        label="Catatan untuk pasien",
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Contoh: Data sudah sesuai. Akun dapat digunakan untuk login.",
            }
        ),
    )

    def clean(self):
        data = super().clean()
        if data.get("keputusan") == User.StatusVerifikasi.DITOLAK and not data.get("catatan", "").strip():
            self.add_error("catatan", "Alasan wajib diisi ketika registrasi ditolak.")
        return data


class StatusReservasiPetugasForm(forms.Form):
    status = forms.ChoiceField(
        label="Status registrasi kunjungan",
        choices=(
            (Reservasi.Status.DITERIMA, "Diterima"),
            (Reservasi.Status.DITOLAK, "Ditolak"),
            (Reservasi.Status.DIJADWALKAN_ULANG, "Dijadwalkan ulang"),
            (Reservasi.Status.DIBATALKAN, "Dibatalkan"),
        ),
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    alasan = forms.CharField(
        label="Catatan untuk pasien",
        required=False,
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "Contoh: Registrasi kunjungan diterima. Harap hadir 15 menit lebih awal.",
            }
        ),
    )

    def clean(self):
        data = super().clean()
        if data.get("status") in {
            Reservasi.Status.DITOLAK,
            Reservasi.Status.DIJADWALKAN_ULANG,
            Reservasi.Status.DIBATALKAN,
        } and not data.get("alasan", "").strip():
            self.add_error("alasan", "Alasan wajib diisi untuk keputusan tersebut.")
        return data


class RekamMedisPetugasForm(forms.ModelForm):
    class Meta:
        model = RekamMedis
        fields = (
            "diagnosis",
            "tindakan",
            "resep_obat",
            "catatan_pasien",
            "catatan_internal",
        )
        widgets = {
            "diagnosis": forms.Textarea(attrs={"rows": 4}),
            "tindakan": forms.Textarea(attrs={"rows": 4}),
            "resep_obat": forms.Textarea(attrs={"rows": 3}),
            "catatan_pasien": forms.Textarea(attrs={"rows": 3}),
            "catatan_internal": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["catatan_internal"].label = "Catatan Petugas (opsional)"
        self.fields["catatan_internal"].help_text = (
            "Catatan administratif untuk petugas, misalnya berkas belum lengkap. "
            "Catatan ini tidak ditampilkan kepada pasien."
        )
        self.fields["catatan_pasien"].label = "Catatan untuk Pasien (opsional)"
        self.fields["catatan_pasien"].help_text = (
            "Saran atau informasi lanjutan yang boleh dibaca pasien pada dashboard."
        )
        for nama, field in self.fields.items():
            field.widget.attrs["class"] = "form-control" + (" is-invalid" if nama in self.errors else "")

    def clean_diagnosis(self):
        diagnosis = " ".join(self.cleaned_data["diagnosis"].split())
        if len(diagnosis) < 3:
            raise forms.ValidationError("Diagnosis minimal 3 karakter.")
        return diagnosis

    def clean_tindakan(self):
        tindakan = " ".join(self.cleaned_data["tindakan"].split())
        if len(tindakan) < 3:
            raise forms.ValidationError("Tindakan minimal 3 karakter.")
        return tindakan
