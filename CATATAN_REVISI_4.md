# Catatan Revisi 4 — Jam Reservasi

Perubahan ini memperjelas perbedaan antara **rentang praktik dokter** dan **jam kunjungan pasien**.

## Ketentuan waktu

- Jam praktik Smile Care: **12.00–21.00 WIB**.
- Administrator membuat rentang jadwal praktik dokter.
- Pasien memilih jam kunjungan yang tepat di dalam rentang tersebut.
- Pilihan waktu menggunakan interval 15 menit, misalnya 12.00, 12.15, dan 12.30.
- Durasi layanan diperhitungkan agar pemeriksaan tidak melewati jam selesai praktik.
- Sistem menolak reservasi yang waktunya bertabrakan dengan reservasi aktif lain.

## Perubahan teknis

- Menambahkan field `jam_kunjungan` pada model `Reservasi`.
- Portal pasien menampilkan pilihan jam setelah pasien memilih tanggal praktik.
- Form reservasi publik tetap menyediakan pemilihan jam yang tepat.
- Halaman pasien, administrator, dan dokter menampilkan jam kunjungan pasien, bukan hanya jam mulai rentang praktik.
- Data contoh dan perintah `setup_smilecare` menggunakan jadwal mulai pukul 12.00 WIB.
