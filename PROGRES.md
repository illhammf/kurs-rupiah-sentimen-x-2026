# PROGRES PROYEK

Diperbarui Claude Code di akhir setiap sesi. Aturannya ada di `CLAUDE.md` bagian 2.

## Status saat ini

- **Tahap aktif:** 0. Persiapan
- **Langkah berikutnya:** Ilham mengisi token di `.env` dan meninjau rencana Tahap 1 (`docs/superpowers/plans/2026-12-20-tahap-1-uji-coba-crawling.md`)
- **Hambatan:** `X_AUTH_TOKEN` di `.env` masih kosong
- **Tenggat UAS:** BELUM DIISI
- **Tanggal presentasi:** BELUM DIISI

## Checklist

⛔ = berhenti dan tunggu persetujuan Ilham.

### Tahap 0. Persiapan
- [x] Judul ditetapkan
- [x] Folder proyek dibuat
- [x] `.venv` dibuat dan library dasar terpasang
- [x] Node.js tersedia (v24.21.0)
- [x] Query diuji manual di X untuk 14 Januari, 4 Juni, dan 9 September: ada hasil
- [ ] Library tambahan terpasang (`scikit-learn`, `python-dotenv`), `requirements.txt` dibuat (library sudah terpasang, `requirements.txt` belum ada)
- [ ] `.env` berisi `X_AUTH_TOKEN`, dan `.env` sudah masuk `.gitignore` (`.gitignore` sudah benar, token masih kosong)
- [x] Notebook dosen dipindah ke `notebook/`

### Tahap 1. Uji coba crawling
- [ ] `src/01_crawling.py` dibuat
- [ ] Tweet Harvest 2.7.1 berjalan di Node v24 (jika gagal, coba Node v22 seperti notebook dosen)
- [ ] Uji coba untuk 14 Januari, 4 Juni, dan 9 September
- [ ] Dihitung: jumlah tweet, rentang jam, proporsi berita, dan tab yang dipakai
- [ ] ⛔ Query, limit, dan pembagian jam disetujui

### Tahap 2. Data kurs
- [ ] Data JISDOR diunduh ke `data/kurs/`, termasuk kurs terakhir sebelum 5 Januari
- [ ] Tanggal kosong dan hari libur diperiksa
- [ ] Perubahan kurs mingguan dihitung

### Tahap 3. Crawling penuh (250 tanggal)
- [ ] Batch 1 sampai 10, masing-masing 25 tanggal. Selesai: 0/10
- [ ] Tanggal gagal atau kosong diulang
- [ ] ⛔ Kelengkapan data diperiksa

### Tahap 4. Cleaning
- [ ] `src/02_cleaning.py` dibuat
- [ ] Daftar akun media dan bot ditinjau Ilham
- [ ] `hasil/tabel/alur_cleaning.csv` dibuat
- [ ] Jumlah tweet bersih per minggu dicek (minimal 60)
- [ ] ⛔ Data bersih disetujui

### Tahap 5. Sentimen
- [ ] Lembar label 400 tweet dibuat
- [ ] Ilham selesai melabeli 400 tweet
- [ ] Orang kedua melabeli 100 tweet, Cohen's kappa dihitung
- [ ] Tiga model dibandingkan pada data pengembangan
- [ ] Model terpilih diuji satu kali pada data uji
- [ ] ⛔ Model disetujui, lalu seluruh tweet diberi label

### Tahap 6. Data mingguan
- [ ] Persentase tiga sentimen dan skor sentimen dihitung
- [ ] Digabung dengan perubahan kurs menjadi `data/bersih/data_mingguan.csv`
- [ ] Minggu bermasalah diberi tanda

### Tahap 7. Analisis statistik
- [ ] Statistik deskriptif
- [ ] Uji normalitas dan pemeriksaan pencilan
- [ ] Korelasi utama
- [ ] Regresi linear dan pemeriksaan residual
- [ ] Korelasi pelengkap per sentimen
- [ ] Uji kepekaan
- [ ] ⛔ Interpretasi dibahas dan dipahami Ilham

### Tahap 8. Visualisasi
- [ ] Alur cleaning
- [ ] Tren kurs dan skor sentimen
- [ ] Komposisi tiga sentimen per minggu
- [ ] Scatter plot dengan garis regresi
- [ ] Confusion matrix
- [ ] Word cloud

### Tahap 9. Laporan
- [ ] Format dari dosen dikonfirmasi
- [ ] Alasan ketertarikan ditulis Ilham
- [ ] Draf laporan
- [ ] Semua angka dicocokkan dengan `HASIL.md`
- [ ] ⛔ Laporan disetujui

### Tahap 10. Presentasi
- [ ] PPT dibuat di `presentasi/`
- [ ] Catatan bicara dan latihan tanya jawab
- [ ] Semua angka dicocokkan dengan laporan

## Keputusan

Keputusan berstatus "Usulan" perlu dikonfirmasi Ilham sebelum tahap terkait dimulai.

| Tanggal | Keputusan | Alasan | Status |
|---|---|---|---|
| 2026-12-20 | Topik kurs rupiah dan sentimen pengguna X | Ramai dibahas, punya data angka, cocok untuk korelasi dan regresi | Disetujui |
| 2026-12-20 | Cakupan sepanjang 2026 | Permintaan Ilham, lebih lengkap dari Mei–Juni | Disetujui |
| 2026-12-20 | Tiga sentimen: positif, netral, negatif | Permintaan Ilham | Disetujui |
| 2026-12-20 | Query tanpa `lang:id` dan `-filter:links` | Query lama menghasilkan nol, query sederhana berhasil | Disetujui |
| 2026-12-20 | Unit mingguan, 5 Januari–20 Desember, n = 50 | Persentase lebih stabil daripada harian | Usulan |
| 2026-12-20 | Skor sentimen = % positif − % negatif | Tiga persentase saling bergantung | Usulan |
| 2026-12-20 | 400 tweet dilabeli manual, 250 pengembangan dan 150 uji | Kinerja model perlu dibandingkan dengan penilaian manusia | Usulan |
| 2026-12-20 | Notebook analisis dibuat terpisah, notebook dosen tidak diubah | Notebook dosen tetap menjadi referensi sesuai `CLAUDE.md` bagian 8 | Usulan |
| 2026-12-20 | Uji statistik di notebook baru berjalan jika minimal 30 minggu lengkap | Mencegah kesimpulan dari data uji coba. Angka 30 adalah batas kerja | Usulan |
| 2026-12-20 | Kurs memakai JISDOR | Kurs referensi resmi Bank Indonesia | Usulan |

## Log kerja

Entri terbaru di atas. Salin format ini:

```
### YYYY-MM-DD, Tahap X
- Dikerjakan:
- File dibuat atau diubah:
- Hasil cek:
- Masalah:
- Berikutnya:
```

### 2026-12-20, notebook analisis (permintaan Ilham)
- Dikerjakan: membuat notebook analisis sesuai judul, mengikuti alur notebook dosen, dengan tiga query uji coba dari Ilham. Crawling belum dijalankan.
- File dibuat atau diubah: `notebook/analisis_kurs_sentimen_2026.ipynb`, `PROGRES.md`, rencana Tahap 1.
- Hasil cek: 18 sel kode berjalan tanpa error di folder proyek. Delapan skenario notebook dengan data buatan dan uji fungsi crawling dengan Tweet Harvest tiruan lulus. Data buatan hanya ada di folder sementara, tidak masuk proyek.
- Masalah: Tweet Harvest asli belum dicoba. Semua bagian data masih `BELUM ADA`. Korelasi pelengkap dan uji kepekaan belum ada di notebook, dikerjakan di Tahap 7.
- Berikutnya: Ilham mengisi token dan menyetujui langkah 1 sampai 3 rencana Tahap 1.

### 2026-12-20, Tahap 0 (pengecekan) dan rencana Tahap 1
- Dikerjakan: pengecekan sisa Tahap 0, pembacaan kode sumber Tweet Harvest 2.7.1, penyusunan rencana Tahap 1. Crawling belum dijalankan.
- File dibuat atau diubah: `docs/superpowers/plans/2026-12-20-tahap-1-uji-coba-crawling.md`, `PROGRES.md`.
- Hasil cek: `scikit-learn` 1.10.0 dan `python-dotenv` 1.2.4 terpasang; notebook dosen sudah di `notebook/`; `.env` diabaikan git dan tidak pernah di-commit.
- Masalah: `X_AUTH_TOKEN` kosong, `requirements.txt` belum ada. Saat rate limit, Tweet Harvest terus mencoba lagi, jadi skrip harus menghentikannya.
- Berikutnya: Ilham mengisi token dan menyetujui rencana, lalu tutup Tahap 0 dan mulai Tahap 1.

### 2026-12-20, Tahap 0
- Dikerjakan: penetapan judul dan rancangan, pembuatan folder dan `.venv`, pemasangan library dasar, pemeriksaan notebook dosen.
- File dibuat atau diubah: `.gitignore`, `CLAUDE.md`, `PROGRES.md`, `HASIL.md`.
- Hasil cek: query sederhana menampilkan tweet pada tiga tanggal uji. Jumlahnya belum dihitung.
- Masalah: notebook dosen belum memuat analisis sentimen, jadi Tahap 5 dibuat sendiri.
- Berikutnya: selesaikan sisa Tahap 0, lalu Tahap 1.

## Pertanyaan terbuka

- [ ] Kapan tenggat UAS dan tanggal presentasinya?
- [ ] Adakah format laporan, batas halaman, atau durasi presentasi dari dosen?
- [ ] Apakah dosen punya kode analisis sentimen terpisah?
- [ ] Adakah aturan dosen tentang mencantumkan penggunaan AI?
- [ ] Siapa yang bisa menjadi pelabel kedua?
