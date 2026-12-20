# Rencana sumber baru: komentar YouTube

Status: **Ditahan** Ilham pada 20 Desember 2026 karena aturan YouTube di bawah. Rencana dan skripnya disimpan sebagai dokumentasi, dan uji coba tidak dijalankan. YouTube Data API belum pernah dihubungi. Usulan berikutnya ada di `docs/rencana-gdelt.md`. Ketentuan dicek di halaman resmi pada 20 Desember 2026.

## Mengapa berpindah

Crawling X dihentikan permanen karena akun terkunci. API resmi X berbayar, dan Ilham memilih tidak memakainya serta tidak berganti akun. YouTube Data API v3 gratis, resmi, dan tidak memakai akun untuk mengambil komentar publik.

## ⚠ Ketentuan YouTube yang harus diselesaikan dulu

| Ketentuan | Dampak untuk proyek ini |
|---|---|
| Data API tidak boleh dipakai untuk "create new or derived data or metrics" | Skor sentimen mingguan kemungkinan besar termasuk metrik turunan |
| Data API tidak boleh diagregasi lintas channel | Persentase sentimen per minggu menggabungkan komentar dari banyak channel |
| Data hanya boleh disimpan 30 hari, lalu dihapus atau diperbarui | Data yang diambil 21 Desember harus dihapus atau diambil ulang paling lambat 20 Januari |

Jalan keluarnya adalah **YouTube Researcher Program** di research.youtube:
- Gratis, dan mahasiswa di perguruan tinggi terakreditasi termasuk yang boleh mendaftar.
- Aturannya mengizinkan metrik turunan, dengan contoh "assigning scores to a particular metric".
- Data tetap diperbarui setiap 30 hari, tetapi boleh dibekukan saat analisis akhir.
- Pendaftar harus punya pengalaman yang bisa ditunjukkan di bidangnya. Lama peninjauan tidak tertulis, jadi ada risiko melewati tenggat UAS.

Saran: tunjukkan bagian ini kepada dosen saat meminta izin, lalu daftar ke program itu sebelum pengambilan data penuh.

Sumber: [Developer Policies](https://developers.google.com/youtube/terms/developer-policies), [panduan kepatuhan](https://developers.google.com/youtube/terms/developer-policies-guide), [syarat Researcher Program](https://research.youtube/policies/terms/).

## Cara kerja `src/01_crawling_youtube.py`

Untuk setiap minggu (Senin 00.00 WIB sampai sebelum Senin berikutnya):

1. Cari maksimal 25 video dengan kata kunci "rupiah dolar". Video yang terbit 7 hari sebelumnya ikut dicari, karena masih dikomentari pada minggu itu.
2. Baca komentar utama tiap video dari yang terbaru. API tidak bisa menyaring tanggal komentar, jadi penyaringan dilakukan di Python.
3. Simpan hanya komentar yang **tanggal komentarnya** berada di minggu itu. Tanggal video tidak menentukan minggu.
4. Ambil acak (`random_state=42`) maksimal 30 komentar per video dan 100 per minggu. Jika yang diambil adalah yang terbaru, komentar akan menumpuk di akhir minggu.
5. Tulis `data/mentah/youtube_minggu_<Senin>.csv` dan satu baris di `log_crawling_youtube.csv`.

Pengaman:
- Key dibaca dari `YOUTUBE_API_KEY` di `.env`, dikirim lewat header (bukan URL), dan disensor di pesan galat.
- Nama penulis tidak disimpan. Gantinya kode samaran, supaya penulis yang sama tetap dikenali saat mencari spam.
- Video yang komentarnya ditutup dilewati. Kuota habis, key ditolak, atau internet putus mengakhiri batch tanpa percobaan ulang.
- File yang sudah ada tidak ditimpa, dan minggu yang belum selesai ditolak.

## Kuota

| | Pencarian video (jatah 100 per hari) | Unit lain (jatah 10.000 per hari) |
|---|---|---|
| Uji coba 3 minggu | 3 | maksimal 2.250 |
| 50 minggu | 50 | maksimal 37.500, dibagi 5 hari (10 minggu per hari) |

Angka maksimal terjadi jika setiap minggu memuat 25 video dan setiap video memerlukan 30 halaman komentar. Pemakaian sebenarnya diukur saat uji coba. Kuota kembali penuh pada tengah malam waktu Pasifik.

## Uji coba (jangan dijalankan sebelum Ilham mengizinkan)

Minggu: 12–18 Januari, 1–7 Juni, dan 7–13 September 2026.

```
.\.venv\Scripts\python.exe src\01_crawling_youtube.py --cek
.\.venv\Scripts\python.exe src\01_crawling_youtube.py --minggu 2026-01-12 2026-06-01 2026-09-07
.\.venv\Scripts\python.exe src\01_crawling_youtube.py --ringkas
```

Yang dinilai, dengan batas yang ditetapkan sebelum melihat data (Usulan):
- Komentar sesuai topik minimal 60 di setiap minggu, sama dengan batas di `CLAUDE.md` bagian 7.
- Komentar tersebar di semua hari, dan tidak ada `video_terpotong` yang membuat satu minggu hampir kosong.
- Pemakaian kuota per minggu.

## Yang disiapkan Ilham

1. Meminta izin dosen untuk mengganti sumber data, sekaligus menanyakan perubahan judul.
2. Membuat project di Google Cloud Console, mengaktifkan YouTube Data API v3, lalu membuat API key. Batasi key itu hanya untuk YouTube Data API v3.
3. Menambahkan baris `YOUTUBE_API_KEY=` beserta isinya di `.env`. Jangan mengirim key lewat chat.
4. Mendaftar ke YouTube Researcher Program.

## Yang berubah jika diizinkan

- Judul dan `CLAUDE.md` bagian 1, 3, 4, dan 5: "pengguna X" menjadi "pengguna YouTube", "tweet" menjadi "komentar".
- Saringan bahasa: YouTube tidak memberi kolom bahasa seperti `lang` di X, jadi perlu cara lain saat cleaning.
- Batas 100 per minggu dihitung **sebelum** cleaning, jadi data bersih akan kurang dari 100 per minggu.
- Notebook analisis masih memakai alur X.

## Keterbatasan

- Penulis komentar YouTube tidak mewakili seluruh masyarakat, dan komentar sering menanggapi isi video, bukan kurs pada hari itu.
- Pencarian memakai urutan "relevance" milik YouTube. Hasilnya bisa berbeda jika dijalankan di lain waktu.
- Komentar yang sudah dihapus tidak terambil. Komentar yang diedit berisi teks terbaru, bukan teks saat ditulis (terlihat dari kolom `updated_at`).
- Balasan komentar tidak diambil.
