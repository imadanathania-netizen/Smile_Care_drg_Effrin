# Smile Care — Sistem Reservasi Klinik Gigi

Smile Care adalah aplikasi web berbasis Django untuk mengelola registrasi pasien, reservasi klinik gigi, jadwal dokter, pelayanan pasien, dan rekam medis. Dokter awal yang tersedia adalah **drg. Effrin**, tetapi administrator dapat menambah dokter lain melalui CRUD Data Dokter.

## Hak Akses

### Administrator

Administrator bekerja di belakang layar dan memiliki kendali atas seluruh role serta data master:

- Mengelola akun Administrator, Petugas, Dokter, dan Pasien.
- Menambah, mengedit, menonaktifkan, dan menghapus akun sesuai aturan relasi data.
- Mengelola profil dokter, layanan, jadwal praktik, dan data reservasi.
- Memantau registrasi dan reservasi yang belum diproses petugas.
- Melihat seluruh perkembangan reservasi tanpa melakukan persetujuan operasional.

### Petugas

- Memverifikasi registrasi pasien berdasarkan identitas dan NIK.
- Menerima, menolak, menjadwalkan ulang, atau membatalkan reservasi.
- Memberikan nomor antrean otomatis saat reservasi diterima.
- Mencatat kehadiran pasien dan dimulainya pemeriksaan.
- Menginput rekam medis berdasarkan hasil yang diberikan dokter.
- Menyelesaikan status pelayanan dan menampilkan hasil kepada pasien.

### Dokter

- Melihat daftar pasien yang dijadwalkan **hari ini**.
- Melihat identitas, NIK, layanan, keluhan, jadwal, dan status pasien.
- Melihat rekam medis yang sudah diinput petugas.
- Tidak memiliki akses untuk menerima reservasi, mengubah status, atau menginput rekam medis.

### Pasien

- Registrasi akun menggunakan identitas, **NIK 16 digit**, nomor WhatsApp, email, username, dan sandi.
- Menunggu verifikasi petugas sebelum akun dapat digunakan.
- Memilih dokter, jadwal, dan jam kunjungan yang tepat.
- Melihat pemberitahuan akun telah disetujui petugas pada dashboard.
- Melihat reservasi yang diterima atau ditolak, catatan petugas, jadwal berikutnya, dan nomor antrean.
- Melihat rekam medis yang telah selesai.

Pasien tanpa akun masih dapat membuat reservasi melalui halaman publik dan mengecek status menggunakan kode reservasi serta nomor WhatsApp.

## Alur Utama

1. Pasien melakukan registrasi akun dengan NIK 16 digit.
2. Petugas memeriksa registrasi dan memilih **Diterima** atau **Ditolak**.
3. Akun yang diterima dapat login dan dashboard pasien menampilkan pemberitahuan verifikasi.
4. Pasien membuat reservasi dengan memilih dokter, layanan, tanggal, dan jam kunjungan.
5. Petugas menerima, menolak, menjadwalkan ulang, atau membatalkan reservasi.
6. Jika diterima, pasien melihat jadwal kunjungan dan nomor antrean pada dashboard.
7. Dokter melihat pasien yang dijadwalkan pada hari tersebut tanpa melakukan input data.
8. Petugas mencatat kehadiran dan status pemeriksaan.
9. Dokter memberikan hasil pemeriksaan kepada petugas.
10. Petugas menginput diagnosis, tindakan, resep, dan catatan rekam medis.
11. Status reservasi menjadi `Selesai` dan pasien dapat melihat hasil yang diperbolehkan.

## Fitur

- Login dengan empat role: Administrator, Petugas, Dokter, dan Pasien.
- CRUD Data Pengguna oleh Administrator.
- CRUD dokter, layanan, jadwal, dan reservasi.
- Validasi NIK tepat 16 digit dan unik.
- Verifikasi registrasi pasien oleh Petugas.
- Persetujuan reservasi oleh Petugas.
- Dashboard pasien dengan pemberitahuan verifikasi dan keputusan reservasi.
- Dashboard dokter hanya-lihat untuk pasien hari ini.
- Input rekam medis oleh Petugas dengan dokter penanggung jawab tetap tercatat.
- Nomor antrean otomatis.
- Riwayat perubahan status.
- Validasi jadwal pukul 12.00–21.00 WIB, interval 15 menit, benturan waktu, dan kuota.
- Halaman publik, cek status, dan tampilan responsif.

## Teknologi

- Python
- Django 5.2+
- SQLite
- Bootstrap 5.3
- Bootstrap Icons
- HTML, CSS, dan JavaScript

## Instalasi Windows

```bash
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py setup_smilecare
python manage.py runserver
```

Buka `http://127.0.0.1:8000/`.

## Akun Pengujian

### Administrator

```text
Username: adminsmile
Password: AdminSmile123!
```

### Petugas

```text
Username: petugassmile
Password: PetugasSmile123!
```

### Dokter

```text
Username: effrin
Password: Effrin123!
```

### Pasien

```text
Username: sitirahma
Password: PasienSmile123!
NIK: 3513014401010001
```

## URL Penting

```text
/                               Halaman depan
/registrasi/                    Registrasi pasien
/login/                         Login
/reservasi/                     Reservasi publik
/cek-status/                    Cek status publik
/administrator/                 Dashboard administrator
/administrator/pengguna/        CRUD seluruh akun pengguna
/administrator/dokter/          CRUD profil dokter
/administrator/reservasi/       Pengawasan seluruh reservasi
/petugas/                       Dashboard petugas
/petugas/registrasi/            Verifikasi registrasi pasien
/petugas/reservasi/             Proses reservasi dan rekam medis
/dokter/portal/                 Pasien dokter hari ini (hanya lihat)
/pasien/                        Dashboard pasien
```

## Struktur Utama

```text
administrator/   model utama, autentikasi, data pengguna, dan data master
petugas/         verifikasi registrasi, reservasi, pelayanan, dan rekam medis
dokter/          tampilan hanya-lihat pasien hari ini
pasien/          dashboard, reservasi, profil, dan rekam medis pasien
website/         halaman publik Smile Care
templates/       template global dan autentikasi
static/          CSS dan JavaScript
media/           gambar dokter
```

## Ketentuan GitHub UAS

- Repository harus Public sampai penilaian selesai.
- Setiap anggota harus memiliki commit bermakna sesuai bagian pekerjaan.
- Jangan mengunggah `venv`, `__pycache__`, `.env`, atau file sementara.
- Jalankan `python manage.py makemigrations --check` dan `python manage.py check` sebelum commit.
- Source code di GitHub harus sama dengan aplikasi yang dipresentasikan.
