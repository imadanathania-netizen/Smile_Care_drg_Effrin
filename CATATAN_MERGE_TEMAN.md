# Catatan Penggabungan ZIP Teman

## Hal yang ditemukan pada ZIP teman

1. CRUD dokter dikembangkan dengan foto, status aktif/nonaktif, akun login, dan profil dokter.
2. Portal pasien memiliki daftar dokter, detail jadwal, pembuatan reservasi, riwayat reservasi, rekam medis, dan edit profil.
3. Portal dokter memiliki daftar pasien, detail reservasi, penerimaan/penolakan, nomor antrean, dan pengisian rekam medis.
4. Beberapa template pasien dan dokter ditambahkan pada folder global.
5. Konfigurasi deployment PostgreSQL, `dj-database-url`, WhiteNoise, Gunicorn, dan dependency tambahan dimasukkan kembali.

## Fitur yang diterapkan

- Foto dokter pada tabel administrator dan kartu profil pasien.
- Tombol aktif/nonaktif dokter yang juga mengaktifkan/nonaktifkan akun login.
- Portal pasien yang lebih lengkap dan rapi.
- Filter reservasi pasien dan dokter.
- Informasi sisa kuota jadwal.
- Validasi reservasi akun pasien dan pengisian nomor WhatsApp otomatis.
- Tahapan pelayanan dokter: pasien hadir, mulai diperiksa, rekam medis, selesai.
- Riwayat status pada halaman pasien dan dokter.
- Rekam medis hanya tampil kepada pasien setelah pelayanan selesai.
- Navigasi sesuai role dan tampilan responsif yang konsisten.

## Hal yang tidak disalin mentah

- Dokter tidak diberi hak menerima atau menolak reservasi awal karena keputusan tersebut merupakan tanggung jawab administrator. Fitur teman disesuaikan menjadi pencatatan kehadiran dan proses pemeriksaan.
- `dj-database-url`, PostgreSQL, WhiteNoise, Gunicorn, dan virtual environment tidak dimasukkan karena demonstrasi UAS menggunakan SQLite lokal dan dependency tersebut sebelumnya menimbulkan error instalasi.
- Template duplikat tidak dipertahankan agar Django tidak memilih halaman lama secara tidak sengaja.
- Kode `print()` debugging dan form yang tidak sesuai field model rekam medis dibersihkan.
- Fitur Cek Status publik dari versi sebelumnya tetap dipertahankan.

## Perbaikan Tampilan

- Registrasi selalu mendapatkan style dari CSS utama dan CSS khusus sehingga tidak kembali tampil polos akibat cache.
- Dashboard pasien dan dokter menggunakan kartu statistik yang konsisten.
- Tabel, status, jadwal, profil dokter, dan form rekam medis menggunakan komponen visual yang seragam.
- Navbar menampilkan menu berbeda untuk administrator, dokter, pasien, dan pengunjung.
