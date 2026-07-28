from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.db import transaction

from .models import (
    JadwalDokter,
    Layanan,
    ProfilDokter,
    User,
)


class RegistrasiPasienForm(UserCreationForm):
    """Pembuatan akun pasien yang dapat ditautkan ke data kunjungan publik.

    Apabila NIK sudah pernah dipakai untuk registrasi kunjungan tanpa akun,
    form memperbarui pengguna yang sama sehingga riwayat kunjungan tidak
    terpisah dan tidak membuat data pasien ganda.
    """

    error_messages = {
        **UserCreationForm.error_messages,
        "password_mismatch": (
            "Sandi dan konfirmasi sandi harus sama. Ketik ulang keduanya."
        ),
    }

    email = forms.EmailField(
        required=True,
        label="Alamat email",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "nama@email.com",
                "autocomplete": "email",
            }
        ),
    )

    alamat = forms.CharField(
        required=True,
        label="Alamat lengkap",
        widget=forms.Textarea(
            attrs={
                "rows": 3,
                "placeholder": "Masukkan alamat lengkap",
                "autocomplete": "street-address",
            }
        ),
    )

    tanggal_lahir = forms.DateField(
        required=True,
        label="Tanggal lahir",
        widget=forms.DateInput(attrs={"type": "date"}),
    )

    jenis_kelamin = forms.ChoiceField(
        required=True,
        label="Jenis kelamin",
        choices=[
            ("", "Pilih jenis kelamin"),
            ("LAKI_LAKI", "Laki-laki"),
            ("PEREMPUAN", "Perempuan"),
        ],
        widget=forms.Select(),
    )

    persetujuan = forms.BooleanField(
        required=True,
        label=(
            "Saya memastikan data yang diisi sudah benar dan bersedia "
            "dihubungi Smile Care terkait pendaftaran akun dan pelayanan."
        ),
        error_messages={
            "required": "Persetujuan wajib dicentang sebelum membuat akun."
        },
        widget=forms.CheckboxInput(),
    )

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "nik",
            "tanggal_lahir",
            "jenis_kelamin",
            "nomor_whatsapp",
            "alamat",
            "email",
            "username",
            "password1",
            "password2",
        )
        labels = {
            "first_name": "Nama depan",
            "last_name": "Nama belakang",
            "nik": "NIK",
            "nomor_whatsapp": "Nomor WhatsApp",
            "username": "Nama pengguna",
        }
        widgets = {
            "first_name": forms.TextInput(
                attrs={
                    "placeholder": "Contoh: Siti",
                    "autocomplete": "given-name",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "placeholder": "Contoh: Maisaro",
                    "autocomplete": "family-name",
                }
            ),
            "nik": forms.TextInput(
                attrs={
                    "placeholder": "16 digit NIK",
                    "autocomplete": "off",
                    "inputmode": "numeric",
                    "maxlength": "16",
                }
            ),
            "nomor_whatsapp": forms.TextInput(
                attrs={
                    "placeholder": "Contoh: 081234567890",
                    "autocomplete": "tel",
                    "inputmode": "numeric",
                }
            ),
            "username": forms.TextInput(
                attrs={
                    "placeholder": "Buat nama pengguna",
                    "autocomplete": "username",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._pasien_terhubung = None

        self.fields["first_name"].required = True
        self.fields["nik"].required = True
        self.fields["nomor_whatsapp"].required = True

        for nama, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                kelas = "form-select"
            elif isinstance(field.widget, forms.CheckboxInput):
                kelas = "form-check-input"
            else:
                kelas = "form-control"

            if nama in self.errors:
                kelas += " is-invalid"
            field.widget.attrs["class"] = kelas

        self.fields["password1"].label = "Sandi"
        self.fields["password2"].label = "Konfirmasi sandi"
        self.fields["password1"].help_text = ""
        self.fields["password2"].help_text = ""
        self.fields["password1"].widget.attrs.update(
            {
                "placeholder": "Minimal 8 karakter",
                "autocomplete": "new-password",
                "aria-describedby": "passwordMatchMessage",
            }
        )
        self.fields["password2"].widget.attrs.update(
            {
                "placeholder": "Ketik ulang sandi",
                "autocomplete": "new-password",
                "aria-describedby": "passwordMatchMessage",
            }
        )

    @staticmethod
    def _normalisasi_nomor(nomor):
        nomor = "".join(karakter for karakter in nomor if karakter.isdigit())
        if nomor.startswith("0"):
            nomor = "62" + nomor[1:]
        return nomor

    def _pasien_publik_dari_nik(self):
        nik = "".join(
            karakter for karakter in self.data.get("nik", "") if karakter.isdigit()
        )
        if len(nik) != 16:
            return None
        return User.objects.filter(role=User.Role.PASIEN, nik=nik).first()

    def clean_nik(self):
        nik = "".join(
            karakter for karakter in self.cleaned_data["nik"] if karakter.isdigit()
        )
        if len(nik) != 16:
            raise forms.ValidationError("NIK harus terdiri dari tepat 16 digit.")

        pengguna = User.objects.filter(nik=nik).first()
        if pengguna and pengguna.role != User.Role.PASIEN:
            raise forms.ValidationError("NIK sudah digunakan oleh pengguna lain.")

        if pengguna:
            if pengguna.has_usable_password():
                raise forms.ValidationError(
                    "NIK sudah memiliki akun. Silakan masuk menggunakan akun yang sudah ada."
                )
            # Tautkan pembuatan akun dengan data pasien dari registrasi kunjungan publik.
            self._pasien_terhubung = pengguna
            self.instance = pengguna

        return nik

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        pasien_publik = self._pasien_terhubung or self._pasien_publik_dari_nik()
        bentrok = User.objects.filter(email__iexact=email)
        if pasien_publik:
            bentrok = bentrok.exclude(pk=pasien_publik.pk)
        if bentrok.exists():
            raise forms.ValidationError(
                "Alamat email sudah digunakan. Silakan gunakan email lain."
            )
        return email

    def clean_nomor_whatsapp(self):
        nomor = self._normalisasi_nomor(self.cleaned_data["nomor_whatsapp"])
        if not nomor.startswith("62"):
            raise forms.ValidationError(
                "Nomor WhatsApp harus diawali 08 atau 62."
            )
        if len(nomor) < 10 or len(nomor) > 15:
            raise forms.ValidationError("Nomor WhatsApp tidak valid.")

        pasien_publik = self._pasien_terhubung or self._pasien_publik_dari_nik()
        bentrok = User.objects.filter(
            role=User.Role.PASIEN,
            nomor_whatsapp=nomor,
        )
        if pasien_publik:
            bentrok = bentrok.exclude(pk=pasien_publik.pk)
        if bentrok.exists():
            raise forms.ValidationError(
                "Nomor WhatsApp sudah digunakan oleh pasien lain."
            )
        return nomor

    def clean(self):
        data = super().clean()
        pasien = self._pasien_terhubung
        if pasien:
            nomor = data.get("nomor_whatsapp")
            tanggal_lahir = data.get("tanggal_lahir")

            if pasien.nomor_whatsapp and nomor and pasien.nomor_whatsapp != nomor:
                self.add_error(
                    "nomor_whatsapp",
                    "Nomor WhatsApp tidak cocok dengan data registrasi kunjungan sebelumnya.",
                )
            if pasien.tanggal_lahir and tanggal_lahir and pasien.tanggal_lahir != tanggal_lahir:
                self.add_error(
                    "tanggal_lahir",
                    "Tanggal lahir tidak cocok dengan data registrasi kunjungan sebelumnya.",
                )
        return data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.PASIEN
        user.is_active = False
        user.sudah_diverifikasi = False
        user.status_verifikasi = User.StatusVerifikasi.MENUNGGU
        user.alasan_verifikasi = ""
        user.verifikasi_oleh = None
        user.verifikasi_pada = None

        if commit:
            user.save()
        return user


class LoginSmileCareForm(AuthenticationForm):
    """Memberikan pesan jelas untuk akun pasien yang belum diverifikasi petugas."""

    def clean(self):
        username = self.data.get("username", "").strip()
        password = self.data.get("password", "")
        kandidat = User.objects.filter(username__iexact=username).first()

        if kandidat and password and kandidat.check_password(password) and not kandidat.is_active:
            if kandidat.status_verifikasi == User.StatusVerifikasi.DITOLAK:
                alasan = kandidat.alasan_verifikasi or "Data pendaftaran akun belum memenuhi ketentuan klinik."
                raise forms.ValidationError(
                    f"Pendaftaran akun ditolak oleh petugas. Catatan: {alasan}",
                    code="registrasi_ditolak",
                )
            raise forms.ValidationError(
                "Akun masih menunggu verifikasi petugas. Silakan coba kembali setelah disetujui.",
                code="menunggu_verifikasi",
            )
        return super().clean()


class PenggunaForm(forms.ModelForm):
    """Form admin untuk mengelola akun admin, petugas, dan pasien.

    Akun dokter dibuat melalui menu Data Dokter karena membutuhkan ProfilDokter.
    """

    password = forms.CharField(
        label="Sandi",
        required=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Isi untuk akun baru atau mengganti sandi",
                "autocomplete": "new-password",
            }
        ),
        help_text="Minimal 8 karakter. Saat edit, kosongkan jika tidak diubah.",
    )

    class Meta:
        model = User
        fields = (
            "role",
            "first_name",
            "last_name",
            "nik",
            "username",
            "email",
            "nomor_whatsapp",
            "alamat",
            "tanggal_lahir",
            "jenis_kelamin",
            "is_active",
        )
        labels = {
            "role": "Hak akses",
            "first_name": "Nama depan",
            "last_name": "Nama belakang",
            "nik": "NIK pasien",
            "username": "Nama pengguna",
            "email": "Alamat email",
            "nomor_whatsapp": "Nomor WhatsApp",
            "alamat": "Alamat",
            "tanggal_lahir": "Tanggal lahir",
            "jenis_kelamin": "Jenis kelamin",
            "is_active": "Akun aktif",
        }
        widgets = {
            "alamat": forms.Textarea(attrs={"rows": 3}),
            "tanggal_lahir": forms.DateInput(attrs={"type": "date"}),
            "nik": forms.TextInput(attrs={"maxlength": 16, "inputmode": "numeric"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["role"].choices = [
            (User.Role.ADMINISTRATOR, "Administrator"),
            (User.Role.PETUGAS, "Petugas"),
            (User.Role.PASIEN, "Pasien"),
        ]
        if not self.instance.pk:
            self.fields["password"].required = True
        for nama, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                kelas = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                kelas = "form-select"
            else:
                kelas = "form-control"
            if nama in self.errors:
                kelas += " is-invalid"
            field.widget.attrs["class"] = kelas

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        qs = User.objects.filter(username__iexact=username).exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("Nama pengguna sudah digunakan.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get("email", "").lower().strip()
        if email and User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Alamat email sudah digunakan.")
        return email

    def clean_nik(self):
        nik = "".join(c for c in (self.cleaned_data.get("nik") or "") if c.isdigit())
        role = self.cleaned_data.get("role")
        if role == User.Role.PASIEN and len(nik) != 16:
            raise forms.ValidationError("NIK pasien harus terdiri dari tepat 16 digit.")
        if nik and len(nik) != 16:
            raise forms.ValidationError("NIK harus terdiri dari tepat 16 digit.")
        if nik and User.objects.filter(nik=nik).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("NIK sudah digunakan oleh pengguna lain.")
        return nik or None

    def clean_password(self):
        password = self.cleaned_data.get("password", "")
        if not self.instance.pk and not password:
            raise forms.ValidationError("Sandi wajib diisi untuk akun baru.")
        if password and len(password) < 8:
            raise forms.ValidationError("Sandi minimal 8 karakter.")
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        role = self.cleaned_data["role"]
        user.role = role
        user.is_staff = role == User.Role.ADMINISTRATOR
        if role in {User.Role.ADMINISTRATOR, User.Role.PETUGAS}:
            user.sudah_diverifikasi = True
            user.status_verifikasi = User.StatusVerifikasi.DITERIMA
        elif role == User.Role.PASIEN and user.is_active:
            user.sudah_diverifikasi = True
            user.status_verifikasi = User.StatusVerifikasi.DITERIMA
        password = self.cleaned_data.get("password")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user


class DokterForm(forms.ModelForm):
    first_name = forms.CharField(
        label="Nama depan",
        max_length=150,
        widget=forms.TextInput(attrs={"placeholder": "Contoh: Effrin"}),
    )
    last_name = forms.CharField(
        label="Nama belakang",
        max_length=150,
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Opsional"}),
    )
    username = forms.CharField(
        label="Nama pengguna",
        max_length=150,
        widget=forms.TextInput(attrs={"placeholder": "Contoh: effrin"}),
    )
    email = forms.EmailField(
        label="Alamat email",
        widget=forms.EmailInput(attrs={"placeholder": "dokter@smilecare.id"}),
    )
    nomor_whatsapp = forms.CharField(
        label="Nomor WhatsApp",
        max_length=20,
        widget=forms.TextInput(attrs={"placeholder": "081234567890"}),
    )
    password = forms.CharField(
        label="Sandi akun",
        required=False,
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Isi untuk akun baru atau mengganti sandi",
                "autocomplete": "new-password",
            }
        ),
        help_text="Minimal 8 karakter. Saat edit, kosongkan jika sandi tidak diubah.",
    )

    class Meta:
        model = ProfilDokter
        fields = (
            "first_name",
            "last_name",
            "username",
            "email",
            "nomor_whatsapp",
            "password",
            "nomor_sip",
            "spesialisasi",
            "biografi",
            "foto",
            "aktif",
        )
        widgets = {
            "nomor_sip": forms.TextInput(
                attrs={"placeholder": "Contoh: SIP-002-SMILECARE"}
            ),
            "spesialisasi": forms.TextInput(
                attrs={"placeholder": "Contoh: Dokter Gigi Anak"}
            ),
            "biografi": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Tuliskan profil singkat dokter.",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            user = self.instance.user
            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name
            self.fields["username"].initial = user.username
            self.fields["email"].initial = user.email
            self.fields["nomor_whatsapp"].initial = user.nomor_whatsapp
        else:
            self.fields["password"].required = True

        for nama, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                kelas = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                kelas = "form-select"
            else:
                kelas = "form-control"

            if nama in self.errors:
                kelas += " is-invalid"
            field.widget.attrs["class"] = kelas

    @property
    def _user_lama(self):
        if self.instance and self.instance.pk:
            return self.instance.user
        return None

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        queryset = User.objects.filter(username__iexact=username)
        if self._user_lama:
            queryset = queryset.exclude(pk=self._user_lama.pk)
        if queryset.exists():
            raise forms.ValidationError("Nama pengguna sudah digunakan.")
        return username

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        queryset = User.objects.filter(email__iexact=email)
        if self._user_lama:
            queryset = queryset.exclude(pk=self._user_lama.pk)
        if queryset.exists():
            raise forms.ValidationError("Alamat email sudah digunakan.")
        return email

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

    def clean_password(self):
        password = self.cleaned_data.get("password", "")
        if not self._user_lama and not password:
            raise forms.ValidationError("Sandi wajib diisi untuk dokter baru.")
        if password and len(password) < 8:
            raise forms.ValidationError("Sandi minimal 8 karakter.")
        return password

    @transaction.atomic
    def save(self, commit=True):
        profil = super().save(commit=False)
        user = self._user_lama or User(role=User.Role.DOKTER)

        user.first_name = self.cleaned_data["first_name"].strip()
        user.last_name = self.cleaned_data["last_name"].strip()
        user.username = self.cleaned_data["username"].strip()
        user.email = self.cleaned_data["email"]
        user.nomor_whatsapp = self.cleaned_data["nomor_whatsapp"]
        user.role = User.Role.DOKTER
        user.sudah_diverifikasi = True
        user.status_verifikasi = User.StatusVerifikasi.DITERIMA
        user.is_active = self.cleaned_data["aktif"]

        password = self.cleaned_data.get("password")
        if password:
            user.set_password(password)

        if commit:
            user.save()
            profil.user = user
            profil.save()
            self.save_m2m()
        else:
            profil.user = user

        return profil


class LayananForm(forms.ModelForm):
    class Meta:
        model = Layanan
        fields = (
            "nama",
            "deskripsi",
            "estimasi_durasi",
            "harga",
            "aktif",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nama, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                kelas = "form-check-input"
            else:
                kelas = "form-control"
            if nama in self.errors:
                kelas += " is-invalid"
            field.widget.attrs["class"] = kelas


class JadwalForm(forms.ModelForm):
    class Meta:
        model = JadwalDokter
        fields = (
            "dokter",
            "tanggal",
            "jam_mulai",
            "jam_selesai",
            "kuota",
            "aktif",
        )
        widgets = {
            "tanggal": forms.DateInput(attrs={"type": "date"}),
            "jam_mulai": forms.TimeInput(attrs={"type": "time"}),
            "jam_selesai": forms.TimeInput(attrs={"type": "time"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["dokter"].queryset = ProfilDokter.objects.filter(
            aktif=True,
            user__is_active=True,
        ).select_related("user")

        for nama, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                kelas = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                kelas = "form-select"
            else:
                kelas = "form-control"
            if nama in self.errors:
                kelas += " is-invalid"
            field.widget.attrs["class"] = kelas
