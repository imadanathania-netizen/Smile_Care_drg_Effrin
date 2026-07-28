# Pengujian Final Smile Care

## Pemeriksaan Django

- `python manage.py check` → tidak ada masalah.
- `python manage.py makemigrations --check --dry-run` → tidak ada perubahan model yang belum dibuatkan migration.
- `python manage.py migrate --plan` → tidak ada migration tertunda pada database bawaan ZIP.
- Pengujian database kosong: migration 0001 sampai 0008 berhasil diterapkan dari awal.
- `python manage.py setup_smilecare` berhasil menyiapkan semua role.

## Pengujian halaman

Berhasil dibuka tanpa exception:

- Landing page
- Profil Dokter
- Layanan
- Jadwal Praktik
- Registrasi Kunjungan publik
- Cek Status
- Login
- Pendaftaran akun pasien
- Dashboard dan CRUD Administrator
- Dashboard, verifikasi akun, registrasi kunjungan, dan rekam medis Petugas
- Dashboard serta detail pasien Dokter
- Dashboard, dokter, registrasi kunjungan, profil, dan rekam medis Pasien

## Pengujian alur

- Login masing-masing role mengarah ke dashboard yang benar.
- Checkbox persetujuan wajib diperiksa oleh Django, bukan hanya browser.
- Registrasi publik tanpa persetujuan ditolak.
- Registrasi publik dengan persetujuan berhasil.
- Pendaftaran akun tanpa persetujuan ditolak.
- Pendaftaran akun dengan persetujuan masuk status menunggu Petugas.
- Petugas dapat menerima akun pasien.
- Pemeriksaan tidak dapat dimulai sebelum pasien ditandai hadir.
- Petugas dapat menandai hadir, memulai pemeriksaan, dan menginput rekam medis.
- Setelah rekam medis disimpan, status pelayanan menjadi selesai dan Petugas tercatat sebagai penginput.
- Seluruh pemanggilan `{% url %}` pada template mengarah ke URL name yang tersedia.
