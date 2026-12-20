# PROGRES PROYEK

Diperbarui Claude Code di akhir setiap sesi. Aturannya ada di `CLAUDE.md` bagian 2.

## Status saat ini

- **Tahap aktif:** 1. Uji coba crawling
- **Langkah berikutnya:** ⛔ Ilham memeriksa `data/bersih/uji_coba_tinjauan.csv`, lalu memutuskan cara menambah tweet pada hari sepi
- **Hambatan:** crawling sudah berjalan, tetapi pada hari sepi tweet pengguna yang sesuai topik hanya 3–4 per hari, jauh di bawah target 20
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
- [x] Library tambahan terpasang (`scikit-learn`, `python-dotenv`), `requirements.txt` dibuat
- [x] `.env` berisi `X_AUTH_TOKEN`, dan `.env` sudah masuk `.gitignore` (hanya dicek tidak kosong, keabsahan token belum terbukti)
- [x] Notebook dosen dipindah ke `notebook/`

### Tahap 1. Uji coba crawling
- [x] `src/01_crawling.py` dibuat, 26 tes tanpa internet lulus (`tests/test_crawling.py`)
- [x] Tweet Harvest 2.7.1 berjalan di Node v24 (jika gagal, coba Node v22 seperti notebook dosen). Berhasil di X untuk 3 tanggal, dengan dua file penyesuaian di `src/`
- [x] Uji coba untuk 14 Januari, 4 Juni, dan 9 September (ketiganya `berhasil` dengan query baru)
- [x] Dihitung: jumlah tweet, rentang jam, proporsi berita, dan tab yang dipakai (`hasil/tabel/uji_coba_crawling.csv` dan `uji_coba_tinjauan.csv`)
- [ ] Pilihan jam A, B, dan C dibandingkan (lihat bagian Keputusan)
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
| 2026-12-20 | Query tanpa `lang:id` dan `-filter:links` | Query lama menghasilkan nol, query sederhana berhasil | Diganti sebagian: `-filter:links` kini dipakai, `lang:id` tetap tidak |
| 2026-12-20 | Unit mingguan, 5 Januari–20 Desember, n = 50 | Persentase lebih stabil daripada harian | Usulan |
| 2026-12-20 | Skor sentimen = % positif − % negatif | Tiga persentase saling bergantung | Usulan |
| 2026-12-20 | 400 tweet dilabeli manual, 250 pengembangan dan 150 uji | Kinerja model perlu dibandingkan dengan penilaian manusia | Usulan |
| 2026-12-20 | Notebook analisis dibuat terpisah, notebook dosen tidak diubah | Notebook dosen tetap menjadi referensi sesuai `CLAUDE.md` bagian 8 | Usulan |
| 2026-12-20 | Uji statistik di notebook baru berjalan jika minimal 30 minggu lengkap | Mencegah kesimpulan dari data uji coba. Angka 30 adalah batas kerja | Usulan |
| 2026-12-20 | Kurs memakai JISDOR | Kurs referensi resmi Bank Indonesia | Usulan |
| 2026-12-20 | Akun media besar dikecualikan di query dengan `-from:`, daftarnya sama untuk semua tanggal | Pada 14 Januari sekitar 36 dari 40 tweet berasal dari media, jadi target 20 tweet pengguna per hari tidak tercapai. Kata kunci tidak berubah. Belum diuji di X | Ditolak, diganti `-filter:links` |
| 2026-12-20 | Tweet di luar tanggal pencarian dibuang berdasarkan `created_at` | 16 dari 40 tweet hasil pencarian 14 Januari ternyata bertanggal 15 Januari UTC | Disetujui |
| 2026-12-20 | Query menjadi `rupiah (dolar OR dollar) -filter:links since_time:<awal> until_time:<akhir>` | Ejaan "dollar" ikut terjaring. `-filter:links` mengurangi akun media: 14 Januari dari sekitar 36 dari 40 menjadi 9 dari 15. Risikonya, tweet pengguna yang bertautan ikut hilang | Disetujui |
| 2026-12-20 | Satu hari = 00.00 WIB sampai sebelum 00.00 WIB berikutnya, ditulis dalam detik Unix | `since:` dan `until:` meloloskan tweet hari lain. Dengan detik Unix, 0 dari 66 tweet berada di luar tanggal. Hari WIB juga cocok dengan tanggal kurs | Disetujui |

### Pilihan pembagian jam (Usulan, menunggu data uji coba)

| Pilihan | Cara | Jumlah pencarian | Kelebihan | Kekurangan |
|---|---|---|---|---|
| A | 1 pencarian per hari, seperti rencana awal | 250 | Paling sederhana | Pada hari ramai, tweet menumpuk di malam hari WIB |
| B | 1 pencarian per hari, jendela jam bergilir menurut hari. Contoh: Senin pagi, Selasa siang, Rabu sore, Kamis malam, Jumat pagi. Polanya sama setiap minggu | 250 | Satu minggu mencakup beberapa waktu tanpa menambah pencarian | Pengaruh hari dan jam tercampur. Jika satu hari gagal, satu jendela hilang dari minggu itu |
| C | 2 jendela per hari | 500 | Setiap hari punya dua waktu berbeda | Pencarian dua kali lipat, risiko rate limit lebih besar |

- Yang dibandingkan: rentang jam, jumlah tweet bersih, dan durasi per pencarian (kolom `durasi_detik` di `log_crawling.csv`).
- Hasil uji coba A dengan query baru: 14 Januari 16,8 jam, 9 September 19,3 jam, dan 4 Juni 5,7 jam (18.06–23.48 WIB). Jadi penumpukan jam hanya terjadi pada hari ramai. Pada dua hari sepi, limit 40 tidak tercapai, sehingga membagi jam atau menaikkan limit tidak menambah tweet.
- Uji coba A (3 pencarian) belum cukup untuk menilai B dan C. Jika A terbukti menumpuk, diperlukan pencarian tambahan dengan `since_time:` dan `until_time:` pada tanggal yang sama. Skrip belum mendukungnya, dan pelaksanaannya menunggu izin Ilham.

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

### 2026-12-20, Tahap 1 (query baru, uji coba tiga tanggal berhasil)
- Dikerjakan: mengganti query dan batas hari ke WIB, menambah penyaring tanggal, lalu 3 pencarian di X (izin Ilham, limit 40, browser ditampilkan). Crawling penuh belum dimulai.
- File dibuat atau diubah: `src/01_crawling.py`, `src/sesuaikan_tweet_harvest.js`, tes dan server lokal, `notebook/analisis_kurs_sentimen_2026.ipynb` (query, hari WIB, hitungan tweet unik, keluaran lama dikosongkan), `CLAUDE.md` bagian 4, `PROGRES.md`. Baru: 3 file `tweet_*.csv` di `data/mentah/`, `uji_coba_tinjauan.csv` dan `uji_coba_akun.csv` di `data/bersih/`, `uji_coba_crawling.csv` dan `uji_coba_tinjauan.csv` di `hasil/tabel/`.
- Hasil cek: 27 tes dan 12 skenario server lokal lulus, Run All notebook tanpa error. Di X, ketiga pencarian memakai tab Latest, query diterima utuh, dan 0 tweet di luar tanggal. Token tidak ditemukan di file JSON yang tersimpan, dan tidak ada proses yang tertinggal.

| Tanggal | Tweet unik | Akun media | Perusahaan atau promosi | Di luar topik | Ragu | Pengguna sesuai topik | Rentang WIB | Limit 40 tercapai |
|---|---|---|---|---|---|---|---|---|
| 14 Januari | 15 | 9 | 1 | 1 | 0 | **4** | 00.10–17.00 | Tidak |
| 4 Juni | 40 | 2 | 2 | 2 | 7 | **27** | 18.06–23.48 | Ya |
| 9 September | 11 | 0 | 2 | 5 | 1 | **3** | 04.07–23.27 | Tidak |

- Pengelompokan dibuat Claude Code dengan membaca setiap tweet, dan belum dicek Ilham. Koreksi ditulis di kolom `koreksi_ilham`.
- Masalah utama: jika hari sepi menghasilkan 3–4 tweet, satu minggu (5 hari) hanya sekitar 15–20 tweet, di bawah batas 60 di `CLAUDE.md` bagian 7. Ini perkiraan dari dua hari saja.
- Catatan: pada hari sepi, X mengirim halaman yang sama berkali-kali. Kolom `jumlah_tweet` di `log_crawling.csv` menghitung baris (45, 40, 44), bukan tweet unik (15, 40, 11). Duplikatnya dibuang saat cleaning.
- Belum masuk `HASIL.md`, karena masih uji coba dan harus diulang jika query berubah lagi.
- Berikutnya: ⛔ menunggu keputusan Ilham.

### 2026-12-20, Tahap 1 (perbaikan cookie dan percobaan ketiga, tweet terbaca offline)
- Dikerjakan: memperbaiki cookie dan nama respons lewat preload, lalu 1 percobaan 14 Januari dengan browser ditampilkan (izin Ilham). Respons mentah disimpan, dan pembacanya diperbaiki dari file itu tanpa membuka X lagi.
- File dibuat atau diubah: `src/perbaiki_formulir.js` diganti nama menjadi `src/sesuaikan_tweet_harvest.js` dan ditambah isinya, `src/simpan_screenshot.js`, `src/01_crawling.py`, `tests/test_crawling.py`, `tests/uji_server_lokal.py`, `tests/server_lokal/server.js`, `data/mentah/log_crawling.csv`, `PROGRES.md`. Notebook tidak diubah karena `JALANKAN_CRAWLING = False` sudah ada di bagian 2C.
- Hasil cek: 26 tes dan 10 skenario server lokal lulus. Run All notebook selesai tanpa error dan tidak memanggil `npx`. Token tidak ditemukan di file JSON `tweets-data/`. Tidak ada proses yang tertinggal.
- Hasil di X: 401 hilang, tidak terlihat verifikasi atau pembatasan akun. Tab Latest, 21,4 detik, dua halaman respons. Log tetap `gagal` dengan 0 tweet, karena saat itu bentuk respons baru X belum dikenali. Setelah pembaca diperbaiki, 40 tweet terbaca offline dan semua ID-nya cocok dengan file mentah.
- Sumber angka di bawah: `tweets-data/Mentah-2026-01-14_20261220-160514_1.json` dan `_2.json`, dibaca ulang ke `tweets-data/Uji-tweet_2026-01-14_dibaca-ulang.csv`. Folder ini diabaikan git. Belum masuk `data/mentah/` dan `HASIL.md`, karena masih data uji coba.
- Temuan tanggal: waktu tweet 14-01 09.38 sampai 15-01 20.01 WIB, rentang 34,4 jam. Hanya 24 tweet bertanggal 14 Januari UTC, 16 lainnya 15 Januari UTC. Jadi `until` tidak memotong hasil di akhir hari UTC seperti tertulis di `CLAUDE.md` bagian 4. Penyebabnya belum diketahui.
- Temuan akun media: 31 dari 40 (77,5%) menurut pola username, sekitar 36 dari 40 (90%) setelah ditinjau satu per satu oleh Claude Code. Dari 24 tweet yang tanggalnya sesuai, hanya 2 yang bukan akun media.
- Temuan topik (tinjauan Claude Code, perlu dicek Ilham): 4 jelas di luar topik, 4 meragukan.
- Masalah: hari tanpa hasil bisa tercatat `gagal`, bukan `kosong`, karena Tweet Harvest mencari teks Inggris "No results for" sedangkan tampilan akun berbahasa Indonesia. Pembaca baru belum pernah diuji langsung di X.
- Berikutnya: ⛔ menunggu keputusan Ilham. Tidak ada percobaan ulang. Beralih ke API pihak ketiga belum diperlukan, karena 401 sudah teratasi.

### 2026-12-20, Tahap 1 (perbaikan formulir dan percobaan kedua, gagal)
- Dikerjakan: menyesuaikan formulir baru X lewat preload, membuat tiruan x.com, lalu 1 percobaan 14 Januari dengan browser ditampilkan (izin Ilham). Token diganti Ilham ke akun keduanya.
- File dibuat atau diubah: `src/perbaiki_formulir.js` (baru), `src/simpan_screenshot.js` (mencatat bentuk respons), `src/01_crawling.py`, `tests/test_crawling.py`, `tests/uji_server_lokal.py` dan `tests/server_lokal/` (baru), `data/mentah/log_crawling.csv`, `PROGRES.md`.
- Hasil cek lokal: 25 tes lulus. Tweet Harvest asli melawan tiruan x.com: tanpa perbaikan gagal dan tidak ada query terkirim, dengan perbaikan query utuh dan 40 tweet tiruan terbaca.
- Hasil di X: `gagal`, 0 tweet, 146,2 detik. Formulir terisi, query utuh, tab Latest. Halaman menampilkan akun login, jadi token diterima oleh `x.com`. Namun pencarian dijawab 401 "Could not authenticate you" (kode 32), begitu juga hampir semua permintaan lain ke `api.x.com`.
- Penyebab 1 (sangat mungkin): Tweet Harvest memasang cookie hanya untuk `x.com`, sedangkan X kini mengambil data dari `api.x.com`. Uji lokal membuktikan cookie seperti itu tidak terkirim ke `api.x.com`, dan terkirim jika domainnya `.x.com`.
- Penyebab 2 (pasti): nama respons pencarian berubah dari `SearchTimeline` menjadi `SearchByRawQuery`. Tweet Harvest hanya membaca `SearchTimeline`, jadi tweet tetap tidak terbaca walaupun penyebab 1 diperbaiki.
- Belum diketahui: bentuk respons pencarian yang berhasil, karena yang diterima baru respons error.
- Berikutnya: ⛔ menunggu keputusan Ilham. Tidak ada percobaan ulang.

### 2026-12-20, Tahap 1 (mencari screenshot kegagalan)
- Dikerjakan: mencari screenshot percobaan 14 Januari dan memperbaiki penyimpanannya. X tidak dibuka dan crawling tidak dijalankan.
- Temuan: screenshot tidak ada, jadi halaman yang muncul saat gagal **tidak diketahui**. Tweet Harvest 2.7.1 memanggil `inputKeywords()` tanpa `await` (baris 311 `dist/bin.js`), sehingga galatnya lolos dari blok `catch` yang menyimpan screenshot.
- Temuan dari browser Ilham: akun login, formulir pencarian lanjutan muncul, tidak ada popup atau verifikasi. Ini belum membuktikan token di `.env` benar, karena browser itu memakai sesi sendiri.
- File dibuat atau diubah: `src/simpan_screenshot.js` (baru), `src/01_crawling.py`, `tests/test_crawling.py`, `PROGRES.md`.
- Hasil cek: 24 tes lulus. Tweet Harvest asli dijalankan ke server lokal pengganti x.com dengan token palsu. Tanpa perbaikan: gagal dalam 71 detik tanpa screenshot, sama seperti 14 Januari. Dengan perbaikan: screenshot dan alamat halaman terakhir tersimpan.
- Masalah: saat rate limit, screenshot tidak diambil karena proses langsung dihentikan.
- Berikutnya: ⛔ menunggu pengecekan dan izin Ilham.

### 2026-12-20, Tahap 1 (uji coba crawling pertama, gagal)
- Dikerjakan: crawling 14 Januari 1 kali dengan izin Ilham. Hasilnya `gagal`, jadi 4 Juni dan 9 September tidak dijalankan dan tidak ada percobaan ulang.
- File dibuat atau diubah: `data/mentah/log_crawling.csv` (1 baris), `PROGRES.md`.
- Hasil cek: 0 tweet, durasi 71,8 detik. Query belum sempat dikirim karena kolom `allOfTheseWords` di halaman pencarian lanjutan X tidak muncul dalam 60 detik. Tidak ada proses Chromium yang tertinggal.
- Masalah: penyebab belum pasti. Error yang sama persis dilaporkan di issue #44 Tweet Harvest (20 April 2026, masih terbuka), dan issue #46 (20 November 2026) menyebut popup X. Namun notebook dosen berhasil memakai 2.7.1 pada 8 Desember 2026. Jadi kemungkinannya: token tidak diterima X, popup atau verifikasi pada akun, atau halaman X berubah setelah 8 Desember.
- Berikutnya: ⛔ Ilham mengecek halaman pencarian lanjutan X secara manual, lalu memutuskan percobaan berikutnya.

### 2026-12-20, Tahap 1 (Tugas 1 sampai 4 dari rencana)
- Dikerjakan: `requirements.txt`, skrip crawling dan tesnya, pemasangan Tweet Harvest 2.7.1 dan Chromium, notebook dibuat mengimpor skrip. X tidak dibuka.
- File dibuat atau diubah: `requirements.txt`, `src/01_crawling.py`, `tests/test_crawling.py`, `notebook/analisis_kurs_sentimen_2026.ipynb`, `.gitignore` (tambah `__pycache__/`), rencana Tahap 1, `PROGRES.md`.
- Hasil cek: 19 tes lulus, mencakup semua status dengan output tiruan. Chromium 121 asli berjalan di Node v24.21.0 dengan halaman lokal, dan seluruh prosesnya berhasil dihentikan skrip. Notebook: 17 sel kode tanpa error.
- Masalah: token masih kosong. Crawling nyata belum pernah dicoba, jadi pesan Tweet Harvest yang sebenarnya mungkin berbeda dari tiruan.
- Berikutnya: ⛔ Ilham mengisi token dan mengizinkan uji coba 14 Januari.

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
