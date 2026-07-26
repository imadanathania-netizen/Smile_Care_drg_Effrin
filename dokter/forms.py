from django import forms

from administrator.models import ProfilDokter, User


class AkunDokterForm(forms.ModelForm):
    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "email",
            "nomor_whatsapp",
            "alamat",
        )

        labels = {
            "first_name": "Nama depan",
            "last_name": "Nama belakang",
            "email": "Alamat email",
            "nomor_whatsapp": "Nomor WhatsApp",
            "alamat": "Alamat",
        }

        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Masukkan nama depan",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Masukkan nama belakang",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "nama@email.com",
                }
            ),
            "nomor_whatsapp": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Contoh: 081234567890",
                }
            ),
            "alamat": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Masukkan alamat lengkap",
                }
            ),
        }


class ProfilDokterForm(forms.ModelForm):
    class Meta:
        model = ProfilDokter
        fields = (
            "spesialisasi",
            "biografi",
            "foto",
        )

        labels = {
            "spesialisasi": "Spesialisasi",
            "biografi": "Biografi singkat",
            "foto": "Foto profil",
        }

        widgets = {
            "spesialisasi": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Contoh: Dokter Gigi Umum",
                }
            ),
            "biografi": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 5,
                    "placeholder": "Tuliskan profil singkat dokter",
                }
            ),
            "foto": forms.ClearableFileInput(
                attrs={
                    "class": "form-control",
                    "accept": "image/*",
                }
            ),
        }

    def clean_foto(self):
        foto = self.cleaned_data.get("foto")

        if foto and hasattr(foto, "size"):
            maksimal_ukuran = 2 * 1024 * 1024

            if foto.size > maksimal_ukuran:
                raise forms.ValidationError(
                    "Ukuran foto maksimal 2 MB."
                )

        return foto