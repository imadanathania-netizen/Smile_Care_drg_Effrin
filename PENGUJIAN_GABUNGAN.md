# Hasil Pengujian Penggabungan

Pengujian dilakukan pada alur berikut:

1. Halaman publik, registrasi, login, dokter, layanan, jadwal, reservasi, dan cek status dapat dibuka.
2. Validasi sandi berbeda menampilkan pesan kesalahan.
3. Registrasi dengan sandi yang sama berhasil dan akun berstatus menunggu verifikasi.
4. Pasien login dapat memilih tanggal praktik dan jam kunjungan yang tepat, lalu membuat reservasi.
5. Nomor WhatsApp pasien otomatis masuk ke reservasi.
6. Reservasi muncul pada dashboard administrator.
7. Administrator menerima reservasi dan nomor antrean dibuat.
8. Dokter mencatat pasien hadir.
9. Dokter memulai pemeriksaan.
10. Dokter menyimpan rekam medis dan status berubah menjadi selesai.
11. Django system check tidak menemukan masalah.
12. Django static finder menemukan CSS utama, CSS registrasi, dan JavaScript registrasi.

13. Jam praktik dimulai pukul 12.00 WIB dan berakhir maksimal pukul 21.00 WIB.
14. Sistem menolak dua reservasi yang waktunya saling bertabrakan dan menerima slot berikutnya yang tidak bertabrakan.
15. Halaman admin, dokter, pasien, dan halaman publik menampilkan jam kunjungan pasien, bukan hanya rentang praktik dokter.
