# Smile_Care_drg_Effrin
# Smile Care — Sistem Reservasi Klinik Gigi

Smile Care adalah aplikasi web berbasis Django untuk mengelola reservasi klinik gigi dari pendaftaran pasien, persetujuan administrator, pelayanan dokter, sampai rekam medis dan pemantauan status. Data awal menggunakan **drg. Effrin**, tetapi struktur aplikasi mendukung penambahan dokter mitra melalui CRUD dokter.

## Hak Akses

### Administrator

- Melihat dashboard rekapitulasi.
- Memverifikasi akun pasien.
- Mengelola dokter, layanan, jadwal, dan reservasi.
- Menerima, menolak, menjadwalkan ulang, atau membatalkan reservasi.
- Mengaktifkan atau menonaktifkan dokter tanpa menghilangkan riwayat pelayanan.

### Dokter

- Melihat dashboard dan jadwal praktik sendiri.
- Melihat pasien yang ditangani.
- Mencatat kehadiran pasien.
- Memulai pemeriksaan.
- Mengisi rekam medis dan menyelesaikan pelayanan.
- Memperbarui profil dokter.

### Pasien

- Registrasi akun dan menunggu verifikasi administrator.
- Melihat daftar serta profil dokter.
- Memilih tanggal praktik dan jam kunjungan yang tepat mulai pukul 12.00 WIB.
- Membuat dan memantau reservasi.
- Melihat alasan penolakan atau penjadwalan ulang.
- Melihat rekam medis yang telah selesai.
- Memperbarui profil.

Pasien tanpa akun juga dapat membuat reservasi dari halaman publik dan memeriksa keputusan klinik melalui kode reservasi serta nomor WhatsApp.

## Alur Utama

1. Pasien melakukan registrasi atau mengisi form reservasi publik, kemudian memilih tanggal dan jam kunjungan yang tepat.
2. Reservasi masuk ke menu **Data Reservasi** milik administrator dengan status `Menunggu Konfirmasi`.
3. Administrator memeriksa data kemudian menerima, menolak, menjadwalkan ulang, atau membatalkan reservasi.
4. Pasien melihat keputusan melalui dashboard pasien atau menu **Cek Status**.
5. Reservasi yang diterima masuk ke daftar pelayanan dokter terkait.
6. Dokter mencatat pasien hadir, memulai pemeriksaan, lalu mengisi rekam medis.
7. Setelah rekam medis disimpan, status reservasi menjadi `Selesai` dan hasil yang aman untuk pasien dapat dilihat pada portal pasien.

## Fitur

- Halaman depan profesional dan responsif.
- Registrasi pasien dengan validasi sandi langsung.
- Login berbasis role Administrator, Dokter, dan Pasien.
- CRUD dokter, layanan, jadwal, dan reservasi.
- Aktivasi/nonaktivasi dokter.
- Dashboard untuk setiap role.
- Validasi nomor WhatsApp, email, tanggal, jam praktik 12.00–21.00 WIB, interval 15 menit, benturan waktu, kuota, dan reservasi duplikat.
- Pasien memilih jam kunjungan pasti di dalam rentang praktik dokter.
- Nomor antrean otomatis setelah reservasi diterima.
- Riwayat perubahan status.
- Rekam medis dengan pemisahan catatan pasien dan catatan internal dokter.
- Cek status publik memakai kode seperti `SC-000001`.
- Data contoh yang logis untuk demonstrasi.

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

Buka:

```text
http://127.0.0.1:8000/
```

Project menggunakan SQLite untuk demonstrasi lokal sehingga tidak membutuhkan PostgreSQL, `dj-database-url`, atau WhiteNoise.

## Akun Pengujian

### Administrator

```text
Username: adminsmile
Password: AdminSmile123!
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
```

Perintah `python manage.py setup_smilecare` memastikan akun tersebut tersedia.

## URL Penting

```text
/                               Halaman depan
/registrasi/                    Registrasi pasien
/login/                         Login
/reservasi/                     Reservasi publik
/cek-status/                    Cek status publik
/administrator/                 Dashboard administrator
/administrator/dokter/          CRUD dokter
/administrator/reservasi/       Data reservasi
/dokter/portal/                 Dashboard dokter
/pasien/                        Dashboard pasien
```

## Struktur Utama

```text
administrator/   model utama, autentikasi, dashboard, dan CRUD admin
dokter/          portal dokter dan proses pemeriksaan
pasien/          portal pasien, reservasi, profil, dan rekam medis
website/         halaman publik Smile Care
templates/       template global dan halaman autentikasi
static/          CSS dan JavaScript
media/           gambar dokter
db.sqlite3       database demonstrasi
```

## Pembagian Tugas Kelompok

Lengkapi dengan nama dan NIM sebenarnya sebelum pengumpulan.

| Anggota | NIM | Tugas Utama |
|---|---|---|
| Anggota 1 | ... | Halaman depan dan desain publik |
| Anggota 2 | ... | Dashboard serta form pasien |
| Anggota 3 | ... | Administrator dan pengelolaan dokter |
| Anggota 4 | ... | Reservasi, pelayanan dokter, laporan, dan pengujian |

## Ketentuan GitHub UAS

- Repository harus Public.
- Seluruh anggota harus melakukan commit yang bermakna sesuai tugasnya.
- Jangan mengunggah `venv`, `__pycache__`, `.env`, atau file sementara.
- Source code di GitHub harus sama dengan aplikasi yang dipresentasikan.
- Cantumkan sumber template, pustaka, tutorial, atau referensi yang digunakan.

## Catatan Penggabungan

Perubahan dari ZIP anggota kelompok tidak disalin mentah. Fitur yang relevan digabungkan dan disesuaikan dengan hak akses final Smile Care. Rinciannya tersedia pada `CATATAN_MERGE_TEMAN.md`.
