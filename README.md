# Analisis Hubungan Perubahan Kurs Rupiah terhadap Dolar AS dengan Sentimen Pemberitaan CNBC Indonesia Sepanjang Tahun 2026

Proyek UAS mata kuliah Statistika
**Penyusun (Kelompok 1):** Ilham Firmansyah (Teknik Informatika semester 5) dan Rio Darmawanto (Sistem Informasi semester 5)
**Bidang profesi:** Data Analyst bidang ekonomi

> **Status per 30 Desember 2026:** analisis dan laporan selesai. PPT sudah dibuat dan sedang dicek. **Hasil utama: perubahan kurs mingguan berhubungan negatif dengan skor sentimen judul berita (Spearman ρ = −0,536; p < 0,001; n = 50).** Satu-satunya rujukan angka adalah [HASIL.md](HASIL.md).

---

## Daftar isi

1. [Ringkasan](#1-ringkasan)
2. [Status pengerjaan](#2-status-pengerjaan)
3. [Latar belakang, tujuan, dan hipotesis](#3-latar-belakang-tujuan-dan-hipotesis)
4. [Data yang dipakai](#4-data-yang-dipakai)
5. [Alur kerja dan skrip](#5-alur-kerja-dan-skrip)
6. [Metode secara rinci](#6-metode-secara-rinci)
7. [Hasil yang sudah didapat](#7-hasil-yang-sudah-didapat)
8. [Keputusan penting dan alasannya](#8-keputusan-penting-dan-alasannya)
9. [Keterbatasan](#9-keterbatasan)
10. [Struktur folder](#10-struktur-folder)
11. [Cara menjalankan](#11-cara-menjalankan)
12. [Integritas dan keterulangan](#12-integritas-dan-keterulangan)
13. [Istilah yang sering muncul](#13-istilah-yang-sering-muncul)
14. [Dokumen terkait](#14-dokumen-terkait)
15. [Sumber data dan atribusi](#15-sumber-data-dan-atribusi)

---

## 1. Ringkasan

Proyek ini menguji satu pertanyaan: **apakah besar perubahan kurs rupiah terhadap dolar AS dalam satu minggu berhubungan dengan nada judul berita CNBC Indonesia pada minggu yang sama?**

- **Kurs** diambil dari kurs referensi JISDOR Bank Indonesia.
- **Nada berita** diukur dari judul berita di halaman tag rupiah CNBC Indonesia. Setiap judul diberi label positif, netral, atau negatif, lalu dirangkum menjadi satu skor per minggu.
- **Unit analisis** adalah minggu (Senin sampai Minggu), dari 5 Januari sampai 20 Desember 2026, sehingga ada 50 minggu.
- **Uji utamanya** adalah korelasi (Pearson atau Spearman, dipilih dengan aturan tetap) dan regresi linear sederhana.

| Ringkasan dalam angka | Nilai | Sumber |
|---|---|---|
| Halaman berita yang diambil | 217, ditambah 1 halaman terbaru yang diambil ulang | `data/mentah/cnbc/log.csv` |
| Judul mentah | 2.180 | [alur_cleaning.csv](hasil/tabel/alur_cleaning.csv) |
| Judul bersih yang sesuai topik | 1.617 | [alur_cleaning.csv](hasil/tabel/alur_cleaning.csv) |
| Minggu yang dianalisis | 50, dan 8 di antaranya diberi tanda karena judulnya kurang dari 20 | [deskriptif.csv](hasil/tabel/deskriptif.csv), `data/bersih/data_mingguan.csv` |
| Hari kurs JISDOR | 236 hari (29 Desember 2025 sampai 18 Desember 2026) | `data/kurs/jisdor.csv` |
| Judul sampel yang sudah dilabeli | 400 | `data/bersih/label_ilham.xlsx` |
| Tes otomatis | 143 tes, semuanya lulus | folder [tests/](tests/) |
| Kesepakatan label AI dan manusia | Cohen's kappa 0,675 (kuat), 100 judul | [kappa.csv](hasil/tabel/kappa.csv) |
| Model terpilih | Kamus sentimen. Pada 148 judul uji: akurasi 0,784, macro-F1 0,729 | [model_uji.csv](hasil/tabel/model_uji.csv) |
| Model terpilih terhadap label manusia | Macro-F1 0,565 pada 72 judul | [model_vs_pelabel2.csv](hasil/tabel/model_vs_pelabel2.csv) |
| Korelasi kurs dan sentimen (Spearman) | −0,536, p = 0,00006. H₀ ditolak | [korelasi.csv](hasil/tabel/korelasi.csv) |
| Regresi | Y = −15,51 − 14,56X, R² = 0,318 | [regresi.csv](hasil/tabel/regresi.csv) |

Angka ditulis dengan format Indonesia: titik untuk ribuan (1.617) dan koma untuk desimal (38,4%).

---

## 2. Status pengerjaan

| Tahap | Isi | Status |
|---|---|---|
| 0 | Persiapan lingkungan Python dan folder | ✅ Selesai |
| 1 | Uji coba sumber data | ✅ Selesai. CNBC Indonesia dipakai, tiga sumber lama dihentikan |
| 2 | Data kurs JISDOR | ✅ Selesai. 50 minggu, tidak ada yang kosong |
| 3 | Pengambilan penuh berita CNBC Indonesia | ✅ Selesai. 217 halaman, tidak ada pengambilan data lagi |
| 4 | Cleaning | ✅ Selesai. Data bersih disetujui Ilham pada 29 Desember 2026 |
| 5 | Sentimen | ✅ Selesai. 1.613 judul diberi sentimen dengan model kamus |
| 6 | Data mingguan (X dan Y) | ✅ Selesai. 50 minggu, 8 diberi tanda |
| 7 | Analisis statistik | ✅ Selesai dihitung. Interpretasi dilatih bersama persiapan presentasi |
| 8 | Visualisasi | ✅ Selesai. 8 grafik dari data asli |
| 9 | Laporan | ✅ Selesai. Disetujui Ilham pada 30 Desember 2026 |
| 10 | Presentasi | ⏳ PPT 12 slide dan catatan bicara selesai. ⛔ Menunggu dicek dan dilatih |

### Langkah berikutnya

Tanda ⛔ berarti pekerjaan berhenti dan menunggu persetujuan Ilham.

1. ✅ Rio Darmawanto melabeli 100 judul tanpa melihat label AI.
2. ✅ `04_sentimen.py --kappa`: kappa 0,675.
3. ✅ `04_sentimen.py --bandingkan`: membandingkan empat model pada data pengembangan.
4. ✅ `04_sentimen.py --uji`: model terpilih diuji satu kali pada data uji. Macro-F1 0,729, di atas batas 0,60.
5. ✅ Model disetujui Ilham, lalu `04_sentimen.py --labeli` memberi sentimen pada 1.613 judul.
6. ✅ `05_mingguan.py`: menghitung skor sentimen per minggu dan menggabungkannya dengan perubahan kurs.
7. ✅ `06_statistik.py --periksa`, penilaian scatter plot oleh Ilham (pola kira-kira lurus, ada pencilan berpengaruh), lalu `06_statistik.py --uji`.
8. ✅ Grafik, `HASIL.md`, dan draf laporan.
9. ✅ Laporan disetujui Ilham.
10. ✅ PPT, catatan bicara, dan daftar latihan tanya jawab dibuat.
11. ⛔ Ilham dan Rio mengecek PPT dan berlatih. Presentasi tanggal 12 Januari 2027.

---

## 3. Latar belakang, tujuan, dan hipotesis

### Latar belakang

Kurs rupiah terhadap dolar AS diberitakan hampir setiap hari kerja. Sepanjang periode penelitian, kurs JISDOR naik dari Rp16.725 per dolar AS pada 2 Januari 2026 menjadi Rp18.423 pada 18 Desember 2026, artinya rupiah melemah ([kurs_mingguan.csv](hasil/tabel/kurs_mingguan.csv)).

Media keuangan bisa menulis kejadian yang sama dengan kata yang berbeda. Rupiah yang turun bisa ditulis "melemah" atau "ambruk", dan rupiah yang naik bisa ditulis "menguat" atau "perkasa". Pilihan kata redaksi inilah yang dianggap sebagai **nada atau sentimen pemberitaan**. Proyek ini menguji apakah nada itu bergerak bersama besar perubahan kurs.

Alasan pribadi Ilham memilih bidang Data Analyst ekonomi ditulis sendiri oleh Ilham di Bab 1 laporan.

### Tujuan

Mengetahui apakah perubahan kurs mingguan berhubungan dengan sentimen pemberitaan CNBC Indonesia, seberapa kuat hubungannya, dan ke arah mana.

### Pertanyaan penelitian

1. Apakah ada hubungan antara perubahan kurs rupiah mingguan dan skor sentimen judul berita CNBC Indonesia sepanjang 2026?
2. Jika ada, seberapa kuat dan ke arah mana hubungannya?
3. Di antara persentase judul positif, netral, dan negatif, mana yang berhubungan dengan perubahan kurs?

### Hipotesis

Uji dua arah dengan α = 0,05.

- **H₀:** tidak ada hubungan antara perubahan kurs mingguan dan skor sentimen.
- **H₁:** ada hubungan antara perubahan kurs mingguan dan skor sentimen.

### Cara membaca arah hubungan

Nilai X positif berarti **rupiah melemah**, dan skor Y yang lebih rendah berarti beritanya lebih negatif.

| Hasil | Artinya |
|---|---|
| Koefisien korelasi negatif dan p < 0,05 | Minggu saat rupiah lebih melemah cenderung punya judul berita yang lebih negatif |
| Koefisien korelasi positif dan p < 0,05 | Minggu saat rupiah lebih melemah cenderung punya judul berita yang lebih positif |
| p ≥ 0,05 | Belum cukup bukti adanya hubungan. Ini **bukan** bukti bahwa hubungannya tidak ada |

Penelitian ini hanya bisa menyimpulkan bahwa dua hal **berhubungan**, bukan bahwa yang satu **menyebabkan** yang lain.

---

## 4. Data yang dipakai

### 4.1 Judul berita CNBC Indonesia

| Komponen | Ketentuan |
|---|---|
| Sumber | Halaman tag rupiah, https://www.cnbcindonesia.com/tag/rupiah |
| Yang diambil | Judul, tanggal terbit, kategori, dan URL |
| Yang tidak diambil | Isi berita |
| Tanggal terbit | Dibaca dari URL (WIB), karena halaman hanya menampilkan "2 hari yang lalu" |
| Alat | Python, `requests`, dan BeautifulSoup |
| Jumlah | Semua judul yang sesuai topik dipakai, tanpa pengambilan acak |

**Mengapa judul, bukan isi berita?** Nada pemberitaan paling terlihat di judul, karena di situlah redaksi memilih "melemah" atau "ambruk". Sejak awal, pengambilan juga sengaja dibatasi pada judul, tanggal, kategori, dan URL sesuai keputusan Ilham.

Kategori 1.617 judul bersih (`data/bersih/judul_bersih.csv`):

| Kategori | Market | Research | News | Opini | My Money | Tech | Sharia |
|---|---|---|---|---|---|---|---|
| Judul | 1.102 | 288 | 198 | 15 | 8 | 5 | 1 |

### 4.2 Kurs JISDOR Bank Indonesia

| Komponen | Ketentuan |
|---|---|
| Sumber | Kurs referensi JISDOR, Bank Indonesia (bi.go.id). File Excel diunduh Ilham dan tidak pernah diubah |
| Rentang | 29 Desember 2025 sampai 18 Desember 2026, 236 hari kurs |
| Hari kerja tanpa kurs | 19 hari, semuanya libur nasional atau cuti bersama menurut SKB 3 Menteri 2026 |
| Pembanding minggu 1 | Rp16.725, kurs 2 Januari 2026 (kurs terakhir sebelum 5 Januari) |
| Jam JISDOR | Dihitung dari transaksi pukul 09.00–15.00 WIB dan terbit pukul 15.15 WIB |

### 4.3 Lingkup penelitian

| Komponen | Ketentuan |
|---|---|
| Periode | 5 Januari sampai 20 Desember 2026 |
| Unit analisis | Minggu, Senin sampai Minggu (WIB) |
| Minggu 1 | 5–11 Januari 2026 |
| Minggu 50 | 14–20 Desember 2026 |
| Jumlah minggu | n = 50 |
| Batas minimal | 20 judul sesuai topik per minggu. Minggu yang kurang diberi tanda, tidak dibuang dan tidak diisi perkiraan |

### 4.4 Kriteria judul

**Dipakai** jika membahas rupiah terhadap dolar AS atau kondisi rupiah secara umum, dan bukan duplikat. Harga dolar AS dalam rupiah (misalnya di money changer) juga dipakai.

**Dibuang** jika:

- tidak menyebut rupiah atau dolar AS;
- hanya tentang IHSG;
- membahas dolar AS tanpa kaitan dengan rupiah;
- hanya membahas rupiah terhadap mata uang lain, misalnya SGD, karena variabel X memakai kurs dolar AS;
- membahas uang fisik, bukan kurs.

### 4.5 Etika dan izin

- `robots.txt` CNBC Indonesia mengizinkan semua halaman untuk program umum.
- Disclaimer situs hanya mengizinkan pemakaian pribadi nonkomersial. Karena itu **daftar judul tidak disebarkan**. Folder `data/` tidak masuk git (kecuali kamus sentimen), dan laporan serta PPT hanya memuat beberapa contoh judul dengan sumber CNBC Indonesia.
- Crawler memakai identitas bawaan `requests`. Ia tidak menyamar sebagai browser, tidak memakai proxy, dan tidak mengganti alamat IP.
- Setiap halaman diberi jeda, dan pengambilan langsung berhenti jika muncul 403, 429, atau verifikasi. Rinciannya ada di bagian [6.1](#61-pengambilan-data-crawling).
- Dosen sudah menyetujui perubahan objek penelitian dari pengguna X menjadi pemberitaan CNBC Indonesia.

### 4.6 Riwayat sumber data

Sebelum memakai CNBC Indonesia, tiga sumber lain sudah dicoba atau direncanakan. Semuanya dihentikan pada 20 Desember 2026, **sebelum sentimen dan korelasi dihitung**, jadi pergantian sumber tidak dipengaruhi hasil penelitian. Data dari sumber lama tidak dipakai di analisis mana pun.

| Urutan | Sumber | Alasan berhenti |
|---|---|---|
| 1 | Tweet pengguna X, lewat Tweet Harvest | Akun terkunci |
| 2 | API resmi X | Berbayar |
| 3 | Komentar YouTube | Aturan YouTube melarang metrik turunan dan membatasi penyimpanan |
| 4 | GDELT | Permintaan ditolak karena batas permintaan |
| 5 | **Judul berita CNBC Indonesia** | **Dipakai** |

Ceritanya lengkap ada di [docs/riwayat-sumber-data.md](docs/riwayat-sumber-data.md).

---

## 5. Alur kerja dan skrip

```mermaid
flowchart TD
    A["Halaman tag rupiah<br/>CNBC Indonesia"] -->|01_crawling_cnbc.py| B["data/mentah/cnbc<br/>2.180 judul mentah"]
    B -->|02_cleaning.py| C["judul_bersih.csv<br/>1.617 judul"]
    C -->|03_lembar_label.py| D["400 judul sampel<br/>100 di antaranya untuk pelabel kedua"]
    D -->|04_sentimen.py: kappa, bandingkan, uji| E["Model sentimen terpilih"]
    C --> F
    E -->|04_sentimen.py: labeli| F["judul_sentimen.csv<br/>semua judul berlabel"]
    K["Kurs JISDOR<br/>Bank Indonesia"] -->|02_kurs_mingguan.py| L["kurs_mingguan.csv<br/>variabel X"]
    F -->|05_mingguan.py| G["data_mingguan.csv<br/>X dan Y, 50 minggu"]
    L --> G
    G -->|06_statistik.py: periksa, lalu uji| H["Deskriptif, korelasi,<br/>regresi, uji kepekaan"]
    H -->|07_visualisasi.py| I["Grafik, laporan, PPT"]
```

| No | Skrip | Masukan | Keluaran | Status |
|---|---|---|---|---|
| 1 | [01_crawling_cnbc.py](src/01_crawling_cnbc.py) | Halaman tag rupiah | `data/mentah/cnbc/halaman_NNN.csv`, `log.csv` | Selesai |
| 2 | [02_kurs_mingguan.py](src/02_kurs_mingguan.py) | `Informasi Kurs Jisdor.xlsx` | `data/kurs/jisdor.csv`, [kurs_mingguan.csv](hasil/tabel/kurs_mingguan.csv) | Selesai |
| 3 | [02_cleaning.py](src/02_cleaning.py) | `data/mentah/cnbc/` | `judul_bersih.csv`, `judul_dibuang.csv`, [alur_cleaning.csv](hasil/tabel/alur_cleaning.csv), [judul_per_minggu.csv](hasil/tabel/judul_per_minggu.csv) | Selesai |
| 4 | [03_lembar_label.py](src/03_lembar_label.py) | `judul_bersih.csv` | `label_ilham.xlsx`, `label_pelabel2.xlsx`, `kunci_label.csv` | Selesai |
| 5 | [04_sentimen.py](src/04_sentimen.py) | Lembar label, kamus, model siap pakai | `kappa.csv`, `label_manual.csv`, `pembagian_label.csv`, `model_pengembangan.csv`, `model_uji.csv`, `confusion_matrix.csv`, `model_vs_pelabel2.csv`, `judul_sentimen.csv` | Selesai |
| 6 | [05_mingguan.py](src/05_mingguan.py) | `judul_sentimen.csv`, `kurs_mingguan.csv` | `data/bersih/data_mingguan.csv` | Selesai |
| 7 | [06_statistik.py](src/06_statistik.py) | `data_mingguan.csv` | `deskriptif.csv`, `uji_normalitas.csv`, `minggu_berpengaruh.csv`, `keputusan_metode.csv`, `korelasi.csv`, `regresi.csv`, `korelasi_pelengkap.csv`, `uji_kepekaan.csv` | Selesai |
| 8 | [07_visualisasi.py](src/07_visualisasi.py) | Tabel di `hasil/tabel/`, `judul_bersih.csv`, `data_mingguan.csv` | 8 grafik PNG 300 dpi di [hasil/grafik/](hasil/grafik/) | Selesai |
| Cadangan | [05_harian.py](src/05_harian.py), `06_statistik.py --harian` | | | **Tidak dipakai**, lihat [6.8](#68-analisis-harian-cadangan-tidak-dipakai) |

Notebook [analisis_kurs_sentimen_2026.ipynb](notebook/analisis_kurs_sentimen_2026.ipynb) menampilkan alur yang sama secara berurutan: persiapan, pengambilan data, data mentah, cleaning, word cloud, kurs (X), sentimen (Y), uji statistik, lalu kesimpulan. Notebook dosen, `Crawling data dan Sentimen Analysis.ipynb`, disimpan sebagai referensi dan tidak diubah.

---

## 6. Metode secara rinci

### 6.1 Pengambilan data (crawling)

Perintahnya `src/01_crawling_cnbc.py --penuh`. Pengambilan dimulai dari halaman 1 (berita terbaru) dan berhenti sendiri setelah seluruh isi satu halaman terbit sebelum 5 Januari 2026.

**Aturan yang dipakai pada sesi terakhir:**

| Aturan | Nilai |
|---|---|
| Jeda antarhalaman | Acak 60–90 detik |
| Istirahat | 15 menit setiap 25 halaman, dan ringkasan ditulis ke `log.csv` |
| Batas per sesi | Ditentukan Ilham lewat `--sampai-halaman` |
| Penyimpanan | Satu file per halaman, jadi pengambilan bisa dilanjutkan jika terhenti |
| 403, 429, atau verifikasi | Langsung berhenti |
| Koneksi ditutup server | Tunggu 10 menit, coba satu kali lagi, lalu berhenti total jika gagal |
| Koneksi ditutup 2 kali dalam satu sesi | Berhenti, walaupun percobaan ulangnya berhasil |
| Halaman terbaru | Diambil ulang ke file terpisah (`halaman_NNN_ulang.csv`), maksimal 5 halaman, sampai bersambung dengan data lama |

**Riwayat sesi:**

| Waktu (WIB) | Halaman | Catatan |
|---|---|---|
| 20 Desember, 19.33 | 1, 175, 350 | Uji coba 3 halaman, 30 judul, semuanya terbaca |
| 20 Desember, malam | 1–72 | Dua kali jalan dengan jeda yang lebih pendek. Server menutup koneksi di halaman 24, 65, dan 73, jadi pengambilan dihentikan sesuai aturan saat itu. Tidak ada 403, 429, atau verifikasi |
| 21 Desember, 07.44–10.05 | 73–152 | Aturan baru yang lebih lambat. Koneksi tidak pernah ditutup |
| 21 Desember, 13.57–15.46 | 153–217, lalu halaman 1 ulang | Halaman 217 seluruhnya terbit 30 Desember 2025 sampai 3 Januari 2026, jadi skrip berhenti sendiri. Halaman ulang langsung bersambung. 7 berita barunya terbit 21 Desember, sehingga dibuang saat cleaning |

Urutan halaman tidak selalu sesuai tanggal. Berita baru paling jauh tertinggal sekitar 3 hari dari urutannya, jadi minggu 1 dianggap lengkap.

### 6.2 Kurs dan variabel X

Skripnya `src/02_kurs_mingguan.py`. Untuk setiap minggu dipakai **kurs terakhir yang tersedia dalam minggu itu**, biasanya hari Jumat.

$$X = \frac{\text{kurs akhir minggu ini} - \text{kurs akhir minggu lalu}}{\text{kurs akhir minggu lalu}} \times 100$$

- X positif berarti rupiah **melemah** dan X negatif berarti rupiah **menguat**.
- Minggu 1 dibandingkan dengan kurs 2 Januari 2026.
- Minggu tanpa kurs akan diberi tanda dan tidak diisi perkiraan. Pada data ini tidak ada minggu yang kosong.

### 6.3 Cleaning

Skripnya `src/02_cleaning.py`. Jumlah judul sebelum dan sesudah setiap langkah dicatat di [alur_cleaning.csv](hasil/tabel/alur_cleaning.csv).

| Langkah | Yang dikerjakan | Alasan |
|---|---|---|
| 1 | Buang URL ganda | Satu berita bisa muncul di dua halaman jika ada berita baru saat pengambilan |
| 2 | Buang berita di luar 5 Januari sampai 20 Desember 2026 | Di luar periode penelitian |
| 3 | Hapus awalan "Video:" | Awalan ini bukan bagian dari nada judul |
| 4 | Buang judul ganda: teks sama persis **dan** terbit di hari yang sama | Judul sama yang terbit di hari lain adalah berita lain dengan judul berulang |
| 5 | Buang judul di luar topik | Sesuai kriteria di [4.4](#44-kriteria-judul). Judul yang dibuang disimpan beserta alasannya |

Penyaring topik berjalan otomatis berdasarkan kata. Untuk kasus yang tidak bisa diputuskan dengan aturan kata, ada daftar keputusan manual (`KEPUTUSAN_MANUAL` di `02_cleaning.py`):

- 2 judul rupiah terhadap dolar Singapura dibuang.
- 5 judul dikembalikan setelah peninjauan pada 29 Desember 2026, karena tegas membahas nilai rupiah terhadap dolar AS: 3 judul harga dolar AS di money changer, 1 judul "dolar mahal" bagi warga RI, dan 1 judul arah rupiah dibanding won dan mata uang lain.

Saat peninjauan, seluruh 568 judul yang waktu itu dibuang dibaca satu per satu. Judul IHSG (171) dan uang fisik (3) semuanya memang tepat dibuang.

Khusus word cloud, teks diubah ke huruf kecil, simbol dan stopword dihapus, lalu kata di-stemming dengan Sastrawi. Teks hasil stemming **tidak** dipakai untuk model sentimen.

### 6.4 Pelabelan sentimen

**Definisi label** (acuan lengkapnya [PANDUAN_LABEL.md](PANDUAN_LABEL.md)):

| Label | Definisi |
|---|---|
| Positif | Memakai kata yang mengapresiasi rupiah, atau bernada optimis |
| Netral | Informasi, pertanyaan, atau arah kurs dengan kata biasa |
| Negatif | Memakai kata keras atau dramatis tentang rupiah, bernada khawatir, atau mengkritik |
| Buang | Ternyata di luar topik. Dikeluarkan dan jumlahnya dilaporkan |

**Aturan terpenting: yang dinilai adalah pilihan kata, bukan arah kurs.** Contoh di bawah dibuat untuk panduan, bukan diambil dari data.

| Judul contoh | Label | Alasan |
|---|---|---|
| Rupiah melemah ke Rp16.880 per dolar AS | netral | Arah kurs dengan kata biasa |
| Rupiah ambruk | negatif | Kata dramatis |
| Rupiah makin perkasa di hadapan dolar AS | positif | Kata yang mengapresiasi |
| Rupiah melemah, pengusaha khawatir biaya impor naik | negatif | Ada kekhawatiran |

Alasannya: variabel X adalah perubahan kurs. Jika kata "melemah" otomatis dianggap negatif, skor sentimen hanya mengulang data kurs, dan korelasinya menjadi tinggi secara semu.

**Sampel yang dilabeli:**

- 400 judul dipilih acak dan merata, 8 judul per minggu, dengan `random_state=42`.
- Pelabel kedua, Rio Darmawanto, melabeli 100 judul (2 per minggu). Lembar yang ia terima tertimpa versi lama, jadi hanya 45 judulnya yang termasuk 400 sampel. 55 judul lainnya dilabeli agen AI terpisah yang tidak melihat label Rio, khusus untuk menghitung kappa.
- Lembar label hanya berisi nomor, judul, label, dan kolom "ragu". Tanggal, kurs, skor kamus, dan prediksi model tidak ditampilkan supaya tidak memengaruhi pelabel.
- Nomor dipasangkan kembali ke data lewat `kunci_label.csv`, yang tidak dibuka saat melabeli.
- Dua judul yang maknanya sudah dibahas sebelumnya tidak boleh masuk sampel.

> **Pengungkapan penggunaan AI.** Atas permintaan Ilham (29 Desember 2026), **400 label utama dibuat oleh Claude Code (AI)**, bukan oleh Ilham. Claude hanya membaca nomor dan judul, dan memakai `PANDUAN_LABEL.md`. **Lembar pelabel kedua wajib diisi manusia**, sehingga Cohen's kappa mengukur kesepakatan antara label AI dan label manusia. Hal ini ditulis apa adanya di bagian Metode laporan.

Cohen's kappa dihitung dua kali: dengan keempat label, dan tanpa judul berlabel "buang". Kappa dibaca menurut Landis dan Koch (1977): di atas 0,80 hampir sempurna, di atas 0,60 kuat, di atas 0,40 sedang, di atas 0,20 cukup, di atas 0 lemah, dan 0 atau kurang berarti tidak lebih baik dari kebetulan.

### 6.5 Pemilihan model sentimen

Label sampel hanya ada untuk 400 judul. Untuk melabeli seluruh 1.617 judul dibutuhkan model, dan model itu dipilih dengan cara yang adil:

1. **Judul berlabel "buang" dikeluarkan** dan jumlahnya dilaporkan.
2. **Sisanya dibagi** menjadi data pengembangan dan data uji dengan perbandingan 250 : 150, dengan stratifikasi label, sehingga komposisi label di kedua bagian sama.
3. **Empat model dibandingkan**, ditambah satu patokan:

| Model | Cara kerja |
|---|---|
| Naive Bayes + TF-IDF | Belajar dari data pengembangan. Angka kurs di judul disamarkan supaya model menilai kata, bukan menebak waktu dari level kurs |
| SVM + TF-IDF | Sama dengan Naive Bayes, tetapi dengan pengklasifikasi SVM |
| IndoRoBERTa siap pakai | `w11wo/indonesian-roberta-base-sentiment-classifier`, lisensi MIT, labelnya positif, netral, dan negatif. Dipatok pada revisi `ac452dc` dan dijalankan dari komputer sendiri. Model ini tidak belajar dari data proyek |
| Kamus sentimen | `data/kamus/kamus_sentimen.csv`, 582 istilah. Judul dinilai dari jumlah bobot istilah yang ditemukan. Ini model yang terpilih |
| Patokan: selalu kelas terbanyak | Model yang berguna harus lebih baik daripada ini |

4. **Model dipilih berdasarkan macro-F1 tertinggi** pada data pengembangan. Untuk Naive Bayes dan SVM dipakai 5-fold stratified cross-validation, jadi setiap judul ditebak oleh model yang belum pernah melihatnya.
5. **Data uji dipakai satu kali saja** untuk melaporkan akurasi, macro-F1, dan confusion matrix model terpilih. Skrip menolak menjalankan `--uji` untuk kedua kalinya.
6. **Jika macro-F1 uji di bawah 0,60, pekerjaan berhenti untuk didiskusikan.** Angka 0,60 adalah batas kerja proyek ini, bukan standar baku.
7. Setelah disetujui, model terpilih memberi label pada semua judul, termasuk 400 judul sampel, supaya semua judul diukur dengan cara yang sama.

Setelah diuji, model terpilih juga dicocokkan dengan label Rio (`--cek-pelabel2`), pada judul yang tidak termasuk data pengembangan. Hasilnya hanya dilaporkan, tidak dipakai untuk memilih atau mengubah model.

**Cara kerja kamus:**

- Istilah terpanjang dicocokkan lebih dulu.
- Kata negasi (14 istilah) membalik bobot jika muncul paling jauh 2 kata sebelum istilah.
- Kata keras tentang jatuhnya rupiah ("anjlok", "ambruk") berbobot −2. Jika yang jatuh adalah dolar, bobotnya 0.
- Kata penguat ("banget", "makin") tidak mengubah skor.
- Istilah ambigu tidak diberi bobot.
- Jumlah bobot di atas 0 berarti positif, di bawah 0 negatif, dan 0 netral.

Komposisi kamus:

| Kelas | negatif | netral | positif | ambigu | penguat | negasi |
|---|---|---|---|---|---|---|
| Istilah | 250 | 130 | 129 | 44 | 15 | 14 |

Istilah kamus hanya boleh ditambah dari data pengembangan, tidak dari data uji. Pada perbandingan pertama kamus belum ditambah (541 istilah) dan sudah terpilih dengan macro-F1 0,627. Setelah itu 41 istilah dari judul pengembangan ditambahkan, lalu model diuji. Sejak data uji dipakai, kamus tidak boleh diubah lagi.

### 6.6 Variabel Y dan data mingguan

Skripnya `src/05_mingguan.py`.

$$Y = \%\text{positif} - \%\text{negatif}$$

- Rentang Y adalah −100 (semua judul negatif) sampai 100 (semua judul positif).
- Dipakai satu skor karena ketiga persentase saling bergantung dan jumlahnya selalu 100%.
- Minggu dengan kurang dari 20 judul atau tanpa kurs diberi tanda. Nilainya tidak diisi perkiraan.

### 6.7 Analisis statistik

Skripnya `src/06_statistik.py`, dan dijalankan dalam **dua langkah** supaya metode dipilih sebelum nilai p hubungan terlihat.

**Langkah 1, `--periksa`:**

1. Statistik deskriptif: rata-rata, median, simpangan baku, minimum, dan maksimum X dan Y, serta tren tiga sentimen.
2. Uji normalitas Shapiro-Wilk untuk X dan Y.
3. Pemeriksaan pencilan dengan Cook's distance. Minggu dengan nilai di atas 4/n perlu diperiksa.

**Keputusan Ilham** berdasarkan scatter plot di notebook bagian 8A: apakah polanya linear, dan apakah ada pencilan berpengaruh. Keputusan ini dicatat di `keputusan_metode.csv` dan tidak bisa diganti.

**Langkah 2, `--uji --linear ya/tidak --pencilan ya/tidak`:**

4. **Korelasi utama:**

| Syarat | Metode utama |
|---|---|
| X dan Y mendekati normal (Shapiro-Wilk p ≥ 0,05), polanya linear, dan tidak ada pencilan berpengaruh | Pearson |
| Salah satu syarat tidak terpenuhi | Spearman |

Keduanya dilaporkan, tetapi metode utamanya ditentukan oleh aturan ini, **bukan oleh nilai p terkecil**.

5. **Regresi linear sederhana** Y terhadap X: persamaan, koefisien, interval kepercayaan 95%, R², dan nilai p.
6. **Pemeriksaan residual:** normalitas, Breusch-Pagan (heteroskedastisitas), dan Durbin-Watson (autokorelasi). Jika Breusch-Pagan p < 0,05 atau Durbin-Watson di luar 1,5–2,5, galat baku dihitung ulang dengan HAC (Newey-West), dengan lag ⌊4(n/100)^(2/9)⌋.
7. **Korelasi pelengkap:** X dengan % positif, % netral, dan % negatif masing-masing, dengan α = 0,05 ÷ 3 ≈ 0,017 karena ada tiga uji sekaligus. Ketiganya tidak dimasukkan bersama ke satu regresi, karena jumlahnya selalu 100%.
8. **Uji kepekaan:** analisis utama diulang dalam empat skenario: semua minggu, tanpa minggu bertanda, tanpa minggu dengan pencilan berpengaruh, dan tanpa keduanya. Skrip mencatat apakah kesimpulannya tetap sama.

**Aturan menulis kesimpulan:**

- Tulis "berhubungan", bukan "menyebabkan" atau "berpengaruh".
- Jika p ≥ 0,05, tulis "belum cukup bukti adanya hubungan".
- Hasil yang tidak signifikan adalah hasil yang sah. Periode, kata kunci, dan metode **tidak boleh diubah** demi hasil yang signifikan.

### 6.8 Analisis harian (cadangan, tidak dipakai)

Sebelum data lengkap terkumpul, sudah ditetapkan aturan cadangan: jika data mingguan kurang dari 30 minggu lengkap, analisis dilakukan per hari. Karena data mencakup 50 minggu lengkap, **analisis harian tidak dijalankan dan tidak dilaporkan**. Skrip `05_harian.py` dan `06_statistik.py --harian` menolak berjalan jika `data_mingguan.csv` sudah mencapai 30 minggu lengkap.

---

## 7. Hasil yang sudah didapat

Bagian 7.1 sampai 7.6 memuat hasil persiapan data, model sentimen, dan grafik. Hasil sentimen dan uji statistik ada di bagian 7.7.

### 7.1 Pengambilan data

- 217 halaman berhasil diambil, ditambah 1 halaman terbaru yang diambil ulang. Setiap halaman berisi 10 judul.
- 2.180 judul mentah, terbit 30 Desember 2025 sampai 21 Desember 2026.
- Di seluruh sesi tidak ada 403, 429, atau halaman verifikasi.

### 7.2 Alur cleaning

| Langkah | Sisa judul | Dibuang atau diubah |
|---|---|---|
| Judul mentah | 2.180 | |
| 1. Buang URL ganda | 2.170 | 10 dibuang |
| 2. Buang di luar 5 Januari sampai 20 Desember 2026 | 2.152 | 18 dibuang |
| 3. Hapus awalan "Video:" | 2.152 | 742 judul diubah |
| 4. Buang judul ganda (teks sama persis dan terbit di hari yang sama) | 2.151 | 1 dibuang |
| 5. Buang judul di luar topik | **1.617** | 534 dibuang |

Sumber: [hasil/tabel/alur_cleaning.csv](hasil/tabel/alur_cleaning.csv).

Alasan 534 judul di luar topik (`data/bersih/judul_dibuang.csv`):

| Alasan | Judul |
|---|---|
| Tidak menyebut rupiah atau dolar AS | 290 |
| Hanya tentang IHSG | 171 |
| Dolar AS tanpa kaitan dengan rupiah | 58 |
| Hanya rupiah terhadap mata uang lain | 12 |
| Tentang uang fisik, bukan kurs | 3 |

Judul bersih terbit 5 Januari 2026 pukul 08.20 sampai 19 Desember 2026 pukul 08.15 WIB.

### 7.3 Jumlah judul per minggu

Angka **tebal** berarti kurang dari 20 judul, sehingga minggu itu diberi tanda.

| Minggu | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | **19** | 29 | 52 | 34 | 21 | 20 | **12** | **17** | 30 | 25 | **17** | **9** | 37 | 41 | 44 | 40 | 23 |

| Minggu | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | 51 | 48 | 93 | 36 | 66 | 65 | 29 | 32 | 27 | 35 | 22 | 21 | 28 | 25 | 29 | **15** | 31 |

| Minggu | 35 | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 | 49 | 50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | 26 | **16** | 20 | 39 | 46 | 26 | 31 | 22 | 32 | 32 | 36 | 35 | 34 | 35 | 29 | 35 |

- Median 30,5 judul per minggu, dengan rentang 9 (minggu 12) sampai 93 (minggu 20, 18–24 Mei).
- Setelah cleaning, 43 minggu punya minimal 20 judul. 7 minggu kurang: minggu 1, 7, 8, 11, 12, 33, dan 36.
- Saat dianalisis, minggu bertanda menjadi 8. Minggu 6 turun dari 20 menjadi 19 judul karena satu judulnya berlabel "buang".
- Minggu 7, 11, dan 12 memang punya hari bursa lebih sedikit (3, 2, dan 3 hari kurs) karena libur nasional dan cuti bersama.

Sumber: [hasil/tabel/judul_per_minggu.csv](hasil/tabel/judul_per_minggu.csv).

### 7.4 Kurs mingguan

- Semua 50 minggu punya perubahan kurs, dan tidak ada yang diberi tanda.
- Hari kurs per minggu berkisar 2 sampai 5. 12 minggu punya kurang dari 5 hari kurs karena libur.
- Kurs pembanding minggu 1: Rp16.725 (2 Januari 2026). Kurs akhir minggu 50: Rp18.423 (18 Desember 2026).
- Perubahan minggu 50 tepat 0%, karena kurs 11 dan 18 Desember sama-sama Rp18.423. Hal ini sudah dicocokkan dengan data harian.

Sumber: [hasil/tabel/kurs_mingguan.csv](hasil/tabel/kurs_mingguan.csv). Statistik deskriptif X dihitung di Tahap 7.

### 7.5 Label sampel dan kinerja model

Dilabeli Claude Code atas permintaan Ilham, lihat [6.4](#64-pelabelan-sentimen).

| Label | Netral | Negatif | Positif | Buang | Total |
|---|---|---|---|---|---|
| Judul | 244 | 105 | 47 | 4 | 400 |

- 36 judul ditandai ragu.
- Judul yang tidak netral: 152 dari 396 (38,4%), tanpa menghitung judul yang dibuang.
- Kelas positif paling sedikit, jadi F1 kelas positif paling mudah berubah.

**Kesepakatan label AI dan manusia:** Cohen's kappa 0,675 (kuat), 80 dari 100 judul sama ([kappa.csv](hasil/tabel/kappa.csv)).

**Kinerja model terpilih (kamus sentimen):**

| Dinilai terhadap | Judul | Akurasi | Macro-F1 | F1 positif | F1 netral | F1 negatif |
|---|---|---|---|---|---|---|
| Label AI, data pengembangan (terlalu optimistis) | 248 | 0,887 | 0,848 | 0,778 | 0,928 | 0,838 |
| **Label AI, data uji** | 148 | 0,784 | **0,729** | 0,645 | 0,843 | 0,700 |
| Label manusia (Rio), di luar data pengembangan | 72 | 0,639 | 0,565 | 0,320 | 0,729 | 0,647 |

Nilai pada data pengembangan terlalu optimistis karena 41 istilah kamus berasal dari judul yang sama. Terhadap label manusia, model lebih lemah, terutama untuk judul positif. Perbandingan dengan tiga model lain ada di [HASIL.md](HASIL.md) bagian 2.

### 7.6 Grafik yang sudah dibuat

`07_visualisasi.py` membaca file hasil skrip lain, lalu membuat grafik PNG 300 dpi di [hasil/grafik/](hasil/grafik/). Semua angka dan label di grafik diambil dari file, tidak diketik manual. Grafik yang datanya belum ada dilewati dengan pesan, jadi skrip ini aman dijalankan kapan saja.

| Grafik | Isi | Sumber data | Status |
|---|---|---|---|
| [alur_cleaning.png](hasil/grafik/alur_cleaning.png) | Jumlah judul setelah setiap langkah cleaning | `alur_cleaning.csv` | ✅ Dari data asli |
| [judul_per_minggu.png](hasil/grafik/judul_per_minggu.png) | Judul per minggu. Minggu di bawah 20 judul berwarna oranye | `judul_per_minggu.csv` | ✅ Dari data asli |
| [kurs_mingguan.png](hasil/grafik/kurs_mingguan.png) | Kurs JISDOR akhir minggu, Rp16.834 (minggu 1) sampai Rp18.423 (minggu 50) | `kurs_mingguan.csv` | ✅ Dari data asli |
| [word_cloud.png](hasil/grafik/word_cloud.png) | Kata yang sering muncul di 1.617 judul | `judul_bersih.csv` | ✅ Dari data asli |
| [tren_kurs_sentimen.png](hasil/grafik/tren_kurs_sentimen.png) | Perubahan kurs (panel atas) dan skor sentimen (panel bawah) per minggu | `data_mingguan.csv` | ✅ Dari data asli |
| [komposisi_sentimen.png](hasil/grafik/komposisi_sentimen.png) | Persentase positif, netral, dan negatif per minggu | `data_mingguan.csv` | ✅ Dari data asli |
| [scatter_kurs_sentimen.png](hasil/grafik/scatter_kurs_sentimen.png) | X terhadap Y dan garis regresi, minggu bertanda digambar segitiga | `data_mingguan.csv`, `regresi.csv`, `korelasi.csv`, `minggu_berpengaruh.csv` | ✅ Dari data asli |
| [confusion_matrix.png](hasil/grafik/confusion_matrix.png) | Tebakan model terpilih dibanding label AI pada 148 judul uji | `confusion_matrix.csv`, `model_uji.csv` | ✅ Dari data asli |

Aturan yang dipakai di semua grafik:

- **Tidak ada grafik dengan dua sumbu y.** Perubahan kurs (%) dan skor sentimen (−100 sampai 100) skalanya berbeda, jadi keduanya digambar di dua panel bertumpuk dengan sumbu minggu yang sama.
- **Warna punya arti tetap.** Positif biru, netral abu-abu, negatif merah. Minggu yang diberi tanda berwarna oranye dan berbentuk segitiga, jadi tetap terbaca tanpa melihat warna. Pasangan warnanya sudah dicek aman untuk pembaca buta warna.
- **Scatter sebelum uji tidak menampilkan garis regresi dan nilai korelasi.** Ilham menilai linearitas dan pencilan dari titik-titiknya saja, sebelum melihat hasil uji. Garis dan nilainya baru muncul setelah `06_statistik.py --uji`.
- **Word cloud hanya untuk gambaran.** Teksnya diubah ke huruf kecil, tanpa simbol, angka, dan kata umum, lalu diubah ke kata dasar dengan Sastrawi. Kata "rupiah", "dolar", dan "dollar" tidak ditampilkan karena muncul di hampir semua judul. Teks ini **tidak** dipakai untuk model sentimen. Kata besar "ihsg" berasal dari judul yang membahas rupiah dan IHSG sekaligus. Judul yang hanya tentang IHSG sudah dibuang saat cleaning.

### 7.7 Hasil sentimen dan uji statistik

**Sentimen 1.613 judul:** 122 positif (7,6%), 1.059 netral (65,7%), dan 432 negatif (26,8%). Skor sentimen mingguan rata-rata −18,35.

| Uji | Hasil | Sumber |
|---|---|---|
| Korelasi utama (Spearman) | ρ = −0,536; p = 0,00006; n = 50. **H₀ ditolak** | [korelasi.csv](hasil/tabel/korelasi.csv) |
| Korelasi pembanding (Pearson) | r = −0,564; p = 0,00002 | [korelasi.csv](hasil/tabel/korelasi.csv) |
| Regresi linear | Y = −15,51 − 14,56X; interval kepercayaan 95% −20,76 sampai −8,37; R² = 0,318 | [regresi.csv](hasil/tabel/regresi.csv) |
| Perubahan kurs dan % positif | −0,424; p = 0,002. H₀ ditolak | [korelasi_pelengkap.csv](hasil/tabel/korelasi_pelengkap.csv) |
| Perubahan kurs dan % netral | −0,160; p = 0,267. Belum cukup bukti | [korelasi_pelengkap.csv](hasil/tabel/korelasi_pelengkap.csv) |
| Perubahan kurs dan % negatif | 0,523; p = 0,0001. H₀ ditolak | [korelasi_pelengkap.csv](hasil/tabel/korelasi_pelengkap.csv) |
| Uji kepekaan (tiga keadaan) | −0,498 sampai −0,579, kesimpulannya sama | [uji_kepekaan.csv](hasil/tabel/uji_kepekaan.csv) |

**Artinya:** pada minggu ketika rupiah lebih melemah, judul berita CNBC Indonesia cenderung lebih bernada negatif. Kekuatan hubungannya sedang. Hasil ini menunjukkan hubungan, bukan sebab-akibat. Pembahasan lengkapnya ada di laporan, Bab 4.

---

## 8. Keputusan penting dan alasannya

Semua keputusan dicatat beserta waktunya di tabel Keputusan [PROGRES.md](PROGRES.md). Aturan yang bisa memengaruhi hasil ditetapkan **sebelum** sentimen dan korelasi dihitung.

| Keputusan | Alasan |
|---|---|
| Objek diganti dari tweet pengguna X menjadi judul berita CNBC Indonesia | Akun X terkunci, API X berbayar, aturan YouTube tidak cocok, dan GDELT menolak permintaan. Dosen menyetujui perubahan ini |
| Unit analisis mingguan, n = 50 | Persentase sentimen per minggu lebih stabil daripada per hari |
| Arah kurs dengan kata biasa berlabel netral | Supaya Y tidak sekadar mengulang X |
| Minimal 20 judul per minggu. Minggu yang kurang diberi tanda, tidak dibuang | Ditetapkan sebelum data penuh diambil. Minggu bertanda dikeluarkan di uji kepekaan |
| Judul ganda = teks sama persis dan terbit di hari yang sama | Judul yang terbit berbulan-bulan kemudian adalah berita lain |
| Aturan cadangan: minimal 30 minggu lengkap, jika kurang pakai analisis harian | Ditetapkan sebelum pengambilan selesai, supaya periode tidak dipilih berdasarkan hasil. Tidak terpakai karena data mencakup 50 minggu |
| Pearson atau Spearman ditentukan aturan, dan keputusan pola dan pencilan dikunci sebelum nilai p terlihat | Mencegah memilih metode yang hasilnya paling bagus |
| Data uji hanya dipakai satu kali | Kinerja yang dilaporkan harus jujur, bukan hasil mencoba berulang kali |
| Angka kurs di judul disamarkan untuk Naive Bayes dan SVM | Level kurs menunjukkan waktu dan terkait dengan X |
| Model siap pakai dipatok pada satu revisi | Hasilnya tidak berubah walaupun pembuatnya memperbarui model |
| Syarat "30% judul tidak netral" bukan syarat berhenti | Sumber sudah dikunci dan disetujui dosen. Proporsinya dilaporkan sebagai hasil dan dibahas di keterbatasan |
| 5 judul dikembalikan setelah semua judul yang dibuang ditinjau | Kelimanya tegas membahas nilai rupiah terhadap dolar AS |
| 400 label utama dibuat AI, lembar pelabel kedua tetap diisi manusia | Permintaan Ilham. Jika AI juga mengisi lembar kedua, kappa hanya membandingkan AI dengan dirinya sendiri |

---

## 9. Keterbatasan

1. **Ukuran sampel.** n = 50 minggu hanya cukup untuk mendeteksi hubungan sedang (|r| sekitar 0,4). Hubungan yang lemah bisa tidak terdeteksi.
2. **Satu media.** Hasilnya tidak mewakili seluruh pemberitaan atau pendapat masyarakat.
3. **Hanya berita bertag rupiah, dan hanya judulnya.** Isi berita tidak dinilai.
4. **Kata keras terkait langsung dengan X.** Kata seperti "anjlok" cenderung muncul saat kurs turun tajam, jadi sebagian sentimen bisa terkait langsung dengan variabel X.
5. **Judul per minggu sedikit.** Median 30,5 judul, dan 8 minggu kurang dari 20 judul saat dianalisis, sehingga persentasenya mudah berubah.
6. **Model sentimen bisa salah.** Pada data uji, 32 dari 148 judul salah terbaca. Judul positif paling sering terlewat, jadi skor sentimen bisa lebih rendah daripada penilaian manusia.
7. **Faktor lain.** Peristiwa ekonomi lain dapat memengaruhi kurs dan nada berita sekaligus.
8. **Waktu JISDOR.** JISDOR dihitung dari transaksi 09.00–15.00 WIB dan terbit 15.15 WIB, sehingga berita pagi bisa membahas pergerakan hari sebelumnya.
9. **Label utama dibuat AI.** Claude Code juga menyusun kamus sentimen, jadi model kamus lebih cocok dengan label ini (macro-F1 0,729) daripada dengan label manusia (0,565). Label AI sendiri cukup dekat dengan label manusia, dengan Cohen's kappa 0,675.
10. **Judul cenderung netral.** 61,6% judul sampel berlabel netral (244 dari 396, tanpa judul yang dibuang), sehingga variasi skor sentimen antarminggu bisa kecil.

---

## 10. Struktur folder

```
kurs-rupiah-sentimen-x-2026/
├── README.md                 ringkasan proyek (file ini)
├── CLAUDE.md                 aturan kerja proyek
├── PROGRES.md                checklist, tabel keputusan, dan log kerja
├── HASIL.md                  satu-satunya rujukan angka untuk laporan dan PPT
├── PANDUAN_LABEL.md          aturan pelabelan sentimen
├── requirements.txt          versi library yang dipakai
├── data/                     tidak masuk git, kecuali data/kamus/
│   ├── mentah/cnbc/          halaman_001.csv sampai halaman_217.csv, halaman_001_ulang.csv, log.csv (tidak pernah diubah)
│   ├── kurs/                 Informasi Kurs Jisdor.xlsx (asli, tidak pernah diubah) dan jisdor.csv
│   ├── bersih/               judul_bersih.csv, judul_dibuang.csv, lembar label, kunci_label.csv, judul_sentimen.csv, data_mingguan.csv
│   ├── kamus/                kamus_sentimen.csv (masuk git)
│   └── uji_coba_cnbc/        hasil uji coba 3 halaman di Tahap 1
├── docs/
│   └── riwayat-sumber-data.md
├── src/                      skrip berurutan 01 sampai 07
├── tests/                    143 tes otomatis
├── notebook/
│   ├── analisis_kurs_sentimen_2026.ipynb
│   └── Crawling data dan Sentimen Analysis.ipynb   (notebook dosen, referensi)
├── hasil/
│   ├── tabel/                CSV hasil skrip
│   └── grafik/               PNG 300 dpi (8 grafik)
├── laporan/                  laporan.md
└── presentasi/               presentasi_uas_statistika.pptx dan catatan_bicara.md
```

---

## 11. Cara menjalankan

### Persiapan

Lingkungan yang dipakai: Windows, PowerShell, dan Python 3.12.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` memuat `torch` versi CPU dari indeks PyTorch untuk model siap pakai. Model itu sekitar 500 MB dan diunduh satu kali.

Folder `data/` tidak disertakan di repo karena izin pemakaian data CNBC Indonesia, jadi skrip Tahap 4 ke atas membutuhkan data hasil crawling di komputer sendiri.

### Urutan perintah

```powershell
# Tahap 3. Crawling. SUDAH SELESAI, jangan dijalankan lagi tanpa izin Ilham
.\.venv\Scripts\python.exe src\01_crawling_cnbc.py --penuh --sampai-halaman <nomor>

# Tahap 2. Kurs mingguan
.\.venv\Scripts\python.exe src\02_kurs_mingguan.py

# Tahap 4. Cleaning dan lembar label
.\.venv\Scripts\python.exe src\02_cleaning.py
.\.venv\Scripts\python.exe src\03_lembar_label.py

# Tahap 5. Sentimen, berurutan
.\.venv\Scripts\python.exe src\04_sentimen.py --unduh-model   # satu kali saja
.\.venv\Scripts\python.exe src\04_sentimen.py --kappa
.\.venv\Scripts\python.exe src\04_sentimen.py --bandingkan
.\.venv\Scripts\python.exe src\04_sentimen.py --uji           # hanya boleh sekali
.\.venv\Scripts\python.exe src\04_sentimen.py --cek-pelabel2  # mencocokkan model dengan label manusia
.\.venv\Scripts\python.exe src\04_sentimen.py --labeli

# Tahap 6. Data mingguan
.\.venv\Scripts\python.exe src\05_mingguan.py

# Tahap 7. Statistik, dua langkah
.\.venv\Scripts\python.exe src\06_statistik.py --periksa
.\.venv\Scripts\python.exe src\06_statistik.py --uji --linear <ya|tidak> --pencilan <ya|tidak>

# Tahap 8. Grafik. Boleh dijalankan kapan saja, grafik yang datanya belum ada dilewati
.\.venv\Scripts\python.exe src\07_visualisasi.py
```

Nilai `--linear` dan `--pencilan` diputuskan Ilham setelah melihat scatter plot dan hasil `--periksa`. Setelah dicatat, keputusan itu tidak bisa diganti.

`03_lembar_label.py` menolak menimpa lembar label yang sudah ada, supaya label yang sudah diisi tidak hilang.

### Menjalankan tes

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

Semua tes memakai data buatan dan tidak membuka internet.

---

## 12. Integritas dan keterulangan

- **Data mentah tidak pernah diubah.** File di `data/mentah/` dan file Excel JISDOR hanya dibaca. Sidik jari SHA-256 file Excel sudah dicek tetap sama.
- **Hasil bisa diulang.** Semua pengacakan memakai `random_state=42`, dan model siap pakai dipatok pada satu revisi.
- **Aturan ditetapkan sebelum hasil terlihat.** Batas 20 judul, aturan judul ganda, aturan cadangan, dan aturan pemilihan metode dicatat beserta jamnya di `PROGRES.md` sebelum sentimen dihitung.
- **Skrip menegakkan aturan sendiri.** `--uji` menolak berjalan dua kali, keputusan metode statistik dikunci di file, dan analisis harian menolak berjalan jika data mingguan sudah cukup.
- **Tes otomatis.** Ada 143 tes di 9 file. Untuk bagian yang penting, skrip sengaja dirusak dengan beberapa cara di salinan terpisah, dan tes dicek bisa menangkap semua kerusakan itu. Contohnya, skrip crawling dirusak 10 cara dan semuanya tertangkap.
- **Tidak ada angka karangan.** Angka yang belum dihitung ditulis `BELUM ADA`. Angka di laporan dan PPT harus berasal dari file di `hasil/` yang dibuat skrip, dan dicatat lebih dulu di `HASIL.md`.

---

## 13. Istilah yang sering muncul

| Istilah | Arti singkat |
|---|---|
| JISDOR | Jakarta Interbank Spot Dollar Rate, kurs referensi rupiah terhadap dolar AS dari Bank Indonesia |
| Crawling atau scraping | Mengambil data dari halaman web secara otomatis dengan program |
| Stratifikasi | Membagi data sambil menjaga komposisi label tetap sama di setiap bagian |
| Cross-validation | Data pengembangan dibagi beberapa bagian, dan setiap bagian ditebak oleh model yang dilatih tanpa bagian itu |
| Macro-F1 | Rata-rata F1 ketiga label dengan bobot sama, sehingga label yang sedikit (positif) tetap dihitung setara |
| Confusion matrix | Tabel yang membandingkan label acuan dengan tebakan model |
| Cohen's kappa | Tingkat kesepakatan dua pelabel setelah dikurangi kesepakatan yang terjadi karena kebetulan |
| Shapiro-Wilk | Uji apakah data mendekati distribusi normal |
| Pearson dan Spearman | Korelasi Pearson mengukur hubungan garis lurus. Spearman memakai peringkat, sehingga lebih tahan terhadap data tidak normal dan pencilan |
| Cook's distance | Ukuran seberapa jauh garis regresi bergeser jika satu minggu dihapus |
| Breusch-Pagan | Uji apakah sebaran residual berubah-ubah (heteroskedastisitas) |
| Durbin-Watson | Uji apakah residual minggu yang berurutan saling berkaitan (autokorelasi). Nilai sekitar 2 berarti tidak ada |
| HAC (Newey-West) | Cara menghitung galat baku yang tetap sah walaupun ada heteroskedastisitas atau autokorelasi |
| Uji kepekaan | Mengulang analisis tanpa data yang meragukan untuk melihat apakah kesimpulannya bertahan |

---

## 14. Dokumen terkait

| Dokumen | Isi |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Aturan kerja lengkap: lingkup data, cleaning, sentimen, statistik, dan larangan |
| [PROGRES.md](PROGRES.md) | Tahap aktif, checklist, tabel keputusan beserta waktunya, dan log kerja setiap sesi |
| [HASIL.md](HASIL.md) | Satu-satunya rujukan angka untuk laporan dan PPT |
| [PANDUAN_LABEL.md](PANDUAN_LABEL.md) | Aturan pelabelan dan cara menghitung skor kamus |
| [docs/riwayat-sumber-data.md](docs/riwayat-sumber-data.md) | Riwayat pergantian sumber data dan alasannya |

---

## 15. Sumber data dan atribusi

- **Data berita:** CNBC Indonesia, https://www.cnbcindonesia.com/tag/rupiah. Dipakai untuk keperluan akademik nonkomersial. Daftar judul lengkap tidak disebarkan.
- **Data kurs:** JISDOR, Bank Indonesia, https://www.bi.go.id.
- **Model sentimen siap pakai:** `w11wo/indonesian-roberta-base-sentiment-classifier` (Hugging Face, lisensi MIT).
- **Stemming untuk word cloud:** Sastrawi.
- **Bantuan AI:** proyek ini dikerjakan dengan bantuan Claude Code (Anthropic) untuk menulis kode, tes, dan dokumentasi, meninjau judul yang dibuang, melabeli judul sampel, dan melengkapi kamus sentimen atas permintaan penyusun. Keputusan penelitian dan persetujuan setiap tahap ada di tangan Ilham, dan penggunaan AI ini diungkapkan di laporan.
