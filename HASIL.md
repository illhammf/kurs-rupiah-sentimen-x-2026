# HASIL ANALISIS

**Judul:** Analisis Hubungan Perubahan Kurs Rupiah terhadap Dolar AS dengan Sentimen Pemberitaan CNBC Indonesia Sepanjang Tahun 2026

**Objek:** judul berita CNBC Indonesia di halaman tag rupiah, terbit 5 Januari sampai 20 Desember 2026.

Satu-satunya rujukan angka untuk laporan dan PPT.

**Aturan:** isi hanya dengan angka yang dihasilkan skrip, dan sebutkan file sumbernya. Yang belum dihitung tetap ditulis `BELUM ADA`. Jika angka berubah, perbarui di sini lebih dulu, lalu laporan dan PPT.

## Ringkasan

Perubahan kurs mingguan berhubungan dengan sentimen judul berita CNBC Indonesia sepanjang 2026 (Spearman ρ = −0,536; p < 0,001; 50 minggu). Pada minggu ketika rupiah lebih melemah, judul beritanya cenderung lebih bernada negatif. Kekuatan hubungannya sedang, dan garis regresi menjelaskan 31,8% keragaman skor sentimen. Kesimpulannya sama pada semua uji kepekaan. Hasil ini menunjukkan hubungan, bukan sebab-akibat, dan model sentimennya lebih lemah terhadap label manusia (macro-F1 0,565) daripada terhadap label AI (0,729).

## 1. Data dan cleaning

| Ukuran | Nilai | Sumber |
|---|---|---|
| Halaman berhasil diambil | 217, ditambah 1 halaman terbaru yang diambil ulang (20–21 Desember 2026) | `data/mentah/cnbc/log.csv` |
| Judul mentah | 2.180 | `hasil/tabel/alur_cleaning.csv` |
| Setelah buang URL ganda | 2.170 (10 dibuang) | `hasil/tabel/alur_cleaning.csv` |
| Setelah buang di luar periode | 2.152 (18 dibuang) | `hasil/tabel/alur_cleaning.csv` |
| Judul yang awalan "Video:"-nya dihapus | 742 | `hasil/tabel/alur_cleaning.csv` |
| Setelah buang judul ganda (teks sama persis dan terbit di hari yang sama) | 2.151 (1 dibuang) | `hasil/tabel/alur_cleaning.csv` |
| Setelah buang di luar topik (judul akhir) | 1.617 (534 dibuang; 5 judul dikembalikan saat peninjauan) | `hasil/tabel/alur_cleaning.csv` |
| Alasan judul di luar topik | Tidak menyebut rupiah atau dolar AS 290, hanya IHSG 171, dolar AS tanpa kaitan dengan rupiah 58, hanya rupiah terhadap mata uang lain 12, uang fisik 3 | `data/bersih/judul_dibuang.csv` |
| Kategori judul bersih | Market 1.102, Research 288, News 198, Opini 15, My Money 8, Tech 5, Sharia 1 | `data/bersih/judul_bersih.csv` |
| Judul per minggu: median (minimum–maksimum) | 30,5 (9–93) | `hasil/tabel/judul_per_minggu.csv` |
| Minggu dengan kurang dari 20 judul | 7: minggu 1, 7, 8, 11, 12, 33, 36 | `hasil/tabel/judul_per_minggu.csv` |
| Minggu yang dianalisis (dari 50) | 50 | `hasil/tabel/deskriptif.csv` |
| Judul yang diberi sentimen | 1.613, yaitu 1.617 dikurangi 4 judul berlabel "buang" | `data/bersih/judul_sentimen.csv` |
| Minggu bertanda saat dianalisis | 8: minggu 1, 6, 7, 8, 11, 12, 33, 36. Minggu 6 turun dari 20 menjadi 19 judul karena satu judulnya berlabel "buang" | `data/bersih/data_mingguan.csv` |
| Sampel label | 400 judul (8 per minggu), dilabeli Claude Code (AI) atas permintaan Ilham | `data/bersih/kunci_label.csv` |
| Judul yang dilabeli manusia | 100 judul (2 per minggu), dilabeli Rio Darmawanto. 45 termasuk 400 sampel. 55 lainnya di luar sampel, dan label AI-nya dibuat agen terpisah khusus untuk kappa | `data/bersih/label_pelabel2.xlsx`, `data/bersih/label_tambahan_ai.xlsx` |
| Label 400 judul | Netral 244, negatif 105, positif 47, buang 4. Ragu 36. Tidak netral 152 dari 396 (38,4%) tanpa yang dibuang | `hasil/tabel/label_manual.csv` |

| Data kurs JISDOR | Nilai | Sumber |
|---|---|---|
| Rentang tanggal | 29 Desember 2025 sampai 18 Desember 2026 | `data/kurs/Informasi Kurs Jisdor.xlsx` |
| Jumlah hari kurs | 236 | `data/kurs/jisdor.csv` |
| Hari kerja tanpa kurs | 19, semuanya libur nasional atau cuti bersama | Dicocokkan dengan [SKB 3 Menteri 2026](https://www.setneg.go.id/baca/index/inilah_skb_3_menteri_libur_nasional_dan_cuti_bersama_2026) |
| Pembanding minggu 1 | Rp16.725 (2 Januari 2026) | `hasil/tabel/kurs_mingguan.csv` |
| Minggu dengan perubahan kurs (dari 50) | 50, tidak ada yang kosong | `hasil/tabel/kurs_mingguan.csv` |
| Hari kurs per minggu | 2 sampai 5. 12 minggu punya kurang dari 5 hari kurs karena libur | `hasil/tabel/kurs_mingguan.csv` |
| Kurs akhir minggu 1 | Rp16.834 (9 Januari 2026) | `hasil/tabel/kurs_mingguan.csv` |
| Kurs akhir minggu 50 | Rp18.423 (18 Desember 2026), sama dengan akhir minggu 49 (11 Desember), jadi perubahan minggu 50 tepat 0% | `hasil/tabel/kurs_mingguan.csv`, dicek ke `data/kurs/jisdor.csv` |

## 2. Model sentimen

**Pembagian data** (`hasil/tabel/label_manual.csv`). 4 dari 400 judul berlabel "buang" dikeluarkan.

| Bagian | Positif | Netral | Negatif | Jumlah |
|---|---|---|---|---|
| Pengembangan | 29 | 153 | 66 | 248 |
| Uji | 18 | 91 | 39 | 148 |

**Perbandingan model pada 248 judul pengembangan** (`hasil/tabel/model_pengembangan.csv`). Model dipilih dari macro-F1 tertinggi.

| Model | Akurasi | Macro-F1 | F1 positif | F1 netral | F1 negatif |
|---|---|---|---|---|---|
| Naive Bayes + TF-IDF | 0,645 | 0,322 | 0,000 | 0,783 | 0,184 |
| SVM + TF-IDF | 0,730 | 0,504 | 0,056 | 0,841 | 0,617 |
| Model siap pakai (w11wo/indonesian-roberta-base-sentiment-classifier) | 0,653 | 0,442 | 0,270 | 0,782 | 0,273 |
| **Kamus sentimen (terpilih)** | **0,887** | **0,848** | 0,778 | 0,928 | 0,838 |
| Patokan: selalu kelas terbanyak | 0,617 | 0,254 | 0,000 | 0,763 | 0,000 |

- Kamus berisi 582 istilah (`data/kamus/kamus_sentimen.csv`). 41 di antaranya ditambahkan pada 30 Desember dari 248 judul pengembangan ini.
- **Angka 0,848 terlalu optimistis**, karena istilah tambahannya berasal dari judul yang sama. Kinerja yang dilaporkan sebagai kinerja model adalah hasil data uji di bawah.
- Sebelum dilengkapi, macro-F1 kamus 0,627 dan akurasinya 0,726. Nilai itu sudah tertinggi di antara empat model, jadi pilihan modelnya tidak bergantung pada istilah tambahan (`model_pengembangan.csv` versi commit `ff74db2`).

**Kinerja model terpilih pada 148 judul uji** (`hasil/tabel/model_uji.csv`). Data uji dipakai satu kali, 30 Desember 2026. Label acuannya buatan AI.

| Ukuran | Nilai |
|---|---|
| Akurasi | 0,784 |
| **Macro-F1** | **0,729**, memenuhi batas kerja 0,60 |
| F1 positif | 0,645 |
| F1 netral | 0,843 |
| F1 negatif | 0,700 |

Confusion matrix (`hasil/tabel/confusion_matrix.csv`). Baris adalah label acuan, kolom adalah tebakan model.

| | Positif | Netral | Negatif | Terbaca benar |
|---|---|---|---|---|
| **Positif** | 10 | 5 | 3 | 10 dari 18 (55,6%) |
| **Netral** | 3 | 78 | 10 | 78 dari 91 (85,7%) |
| **Negatif** | 0 | 11 | 28 | 28 dari 39 (71,8%) |

Kesalahan paling banyak terjadi antara netral dan negatif (21 dari 32 kesalahan). Tidak ada judul negatif yang terbaca positif.

**Pemeriksaan model dengan label manusia** (`hasil/tabel/model_vs_pelabel2.csv`). Dihitung dari 72 judul Rio yang tidak termasuk data pengembangan. Hasil ini hanya dilaporkan, tidak dipakai untuk memilih atau mengubah model.

| Ukuran | Nilai |
|---|---|
| Judul yang sama | 46 dari 72 (akurasi 0,639) |
| Macro-F1 | 0,565 |
| F1 positif / netral / negatif | 0,320 / 0,729 / 0,647 |
| Cohen's kappa | 0,372, cukup |

Artinya, kinerja 0,729 berlaku terhadap label buatan AI. Terhadap penilaian manusia, model lebih lemah dan berada di bawah 0,60, terutama untuk judul positif. Laporan perlu menampilkan kedua angka ini.

**Kesepakatan label AI dan label manusia**

| Kesepakatan label AI dan Rio (manusia) | Judul | Sama | Cohen's kappa | Sumber |
|---|---|---|---|---|
| Semua judul, 4 label (utama) | 100 | 80 (80,0%) | 0,675, kuat | `hasil/tabel/kappa.csv` |
| Tanpa judul "buang", 3 label | 97 | 80 (82,5%) | 0,711, kuat | `hasil/tabel/kappa.csv` |
| Hanya judul dari sampel 400 | 45 | 37 (82,2%) | 0,704, kuat | `hasil/tabel/kappa.csv` |

**Sentimen semua judul** (`data/bersih/judul_sentimen.csv`, 1.613 judul)

| Sentimen | Judul | Persentase |
|---|---|---|
| Positif | 122 | 7,6% |
| Netral | 1.059 | 65,7% |
| Negatif | 432 | 26,8% |

## 3. Statistik deskriptif

Sumber: `hasil/tabel/deskriptif.csv`, n = 50 minggu.

| Variabel | Rata-rata | Median | Simpangan baku | Min | Maks |
|---|---|---|---|---|---|
| Perubahan kurs mingguan (%) | 0,195 | 0,236 | 0,505 | −0,803 | 1,263 |
| Skor sentimen | −18,35 | −18,91 | 13,05 | −39,13 | 20,00 |
| % positif | 8,03 | 7,69 | 6,55 | 0,00 | 33,33 |
| % netral | 65,59 | 65,63 | 8,01 | 44,44 | 80,00 |
| % negatif | 26,38 | 26,90 | 8,62 | 10,53 | 44,44 |

- Rupiah melemah pada 30 minggu, menguat pada 19 minggu, dan tidak berubah pada 1 minggu (`hasil/tabel/kurs_mingguan.csv`).
- Skor sentimen negatif pada 44 minggu, nol pada 3 minggu, dan positif pada 3 minggu, yaitu minggu 31 sampai 33 (`data/bersih/data_mingguan.csv`).

## 4. Uji asumsi

Sumber: `hasil/tabel/uji_normalitas.csv`, `regresi.csv`, dan `minggu_berpengaruh.csv`.

| Uji | Statistik | p-value | Arti |
|---|---|---|---|
| Shapiro-Wilk, perubahan kurs | 0,981 | 0,576 | Mendekati normal |
| Shapiro-Wilk, skor sentimen | 0,963 | 0,119 | Mendekati normal |
| Shapiro-Wilk, residual | tidak dicatat | 0,695 | Mendekati normal |
| Breusch-Pagan | tidak dicatat | 0,072 | Belum cukup bukti heteroskedastisitas |
| Durbin-Watson | 1,542 | tidak ada | Dalam rentang 1,5–2,5, tetapi dekat batas bawah |

| Minggu dengan Cook's distance di atas 0,08 | Perubahan kurs (%) | Skor sentimen | Judul | Cook's distance |
|---|---|---|---|---|
| 33 | −0,73 | 20,00 | 15 | 0,279 |
| 20 | 1,26 | −19,35 | 93 | 0,126 |
| 32 | −0,43 | 10,34 | 29 | 0,092 |

## 5. Korelasi utama

Sumber: `hasil/tabel/korelasi.csv` dan `keputusan_metode.csv`.

| Metode | Koefisien | p-value | n | Utama atau pembanding |
|---|---|---|---|---|
| Pearson | −0,564 | 0,00002 | 50 | Pembanding |
| **Spearman** | **−0,536** | **0,00006** | 50 | **Utama** |

- **Alasan memilih metode utama:** kedua variabel mendekati normal dan polanya kira-kira lurus, tetapi ada pencilan berpengaruh. Jadi syarat Pearson tidak terpenuhi semuanya. Dinilai Ilham sebelum nilai korelasi dihitung.
- **Keputusan terhadap H₀ (α = 0,05):** H₀ ditolak. Ada hubungan antara perubahan kurs mingguan dan skor sentimen.

## 6. Regresi linear

| Ukuran | Nilai |
|---|---|
| Persamaan | Y = −15,51 − 14,56X |
| Koefisien perubahan kurs | −14,56 |
| Interval kepercayaan 95% | −20,76 sampai −8,37 |
| p-value koefisien | 0,00002 |
| R² | 0,318 |
| Jenis galat baku (biasa atau HAC) | Biasa |

Sumber: `hasil/tabel/regresi.csv`.

- **Arti koefisien dalam kalimat biasa:** jika pelemahan rupiah dalam seminggu lebih besar 1 poin persentase, skor sentimen rata-rata lebih rendah 14,56 poin.

## 7. Korelasi pelengkap (α ≈ 0,017)

| Pasangan | Koefisien | p-value | Signifikan? |
|---|---|---|---|
| Perubahan kurs dan % positif | −0,424 | 0,002 | Ya |
| Perubahan kurs dan % netral | −0,160 | 0,267 | Tidak, belum cukup bukti |
| Perubahan kurs dan % negatif | 0,523 | 0,0001 | Ya |

Sumber: `hasil/tabel/korelasi_pelengkap.csv`. Ketiganya memakai Spearman.

## 8. Uji kepekaan

Sumber: `hasil/tabel/uji_kepekaan.csv`. Semuanya memakai Spearman.

| Keadaan | n | Koefisien | p-value | Kesimpulan |
|---|---|---|---|---|
| Semua minggu (analisis utama) | 50 | −0,536 | 0,00006 | H₀ ditolak |
| Tanpa 8 minggu bertanda | 42 | −0,579 | 0,00006 | Sama |
| Tanpa minggu 20, 32, dan 33 | 47 | −0,498 | 0,0004 | Sama |
| Tanpa keduanya | 40 | −0,579 | 0,00009 | Sama |

## 9. Daftar grafik

| Grafik | File | Pesan utama | Dipakai di slide |
|---|---|---|---|
| Alur cleaning | `hasil/grafik/alur_cleaning.png` | Dari 2.180 judul mentah tersisa 1.617 judul bersih. Pengurangan terbesar karena di luar topik (534) | 5 |
| Judul per minggu | `hasil/grafik/judul_per_minggu.png` | 43 dari 50 minggu punya minimal 20 judul | 4 atau 5 |
| Kurs mingguan | `hasil/grafik/kurs_mingguan.png` | Kurs akhir minggu naik dari Rp16.834 (minggu 1) menjadi Rp18.423 (minggu 50), artinya rupiah melemah | 4 |
| Confusion matrix | `hasil/grafik/confusion_matrix.png` | Model membaca judul netral paling baik dan judul positif paling lemah | 6 |
| Tren kurs dan skor sentimen | `hasil/grafik/tren_kurs_sentimen.png` | Skor sentimen hanya positif pada minggu 31–33, saat rupiah menguat tiga minggu berturut-turut | 7 |
| Komposisi tiga sentimen | `hasil/grafik/komposisi_sentimen.png` | Judul netral mendominasi, dan judul negatif lebih banyak daripada judul positif | 7 |
| Scatter plot dan garis regresi | `hasil/grafik/scatter_kurs_sentimen.png` | Makin melemah rupiah, makin rendah skor sentimen | 8 dan 9 |
| Word cloud | `hasil/grafik/word_cloud.png` | Kata yang sering muncul di 1.617 judul bersih, hanya untuk gambaran | Cadangan |

## 10. Kesimpulan dan keterbatasan

**Kesimpulan:** H₀ ditolak. Perubahan kurs mingguan berhubungan negatif dengan skor sentimen judul berita CNBC Indonesia, dengan kekuatan sedang. Pada minggu ketika rupiah lebih melemah, persentase judul negatif cenderung lebih tinggi dan persentase judul positif cenderung lebih rendah. Untuk judul netral, belum cukup bukti adanya hubungan.

**Keterbatasan yang sudah diketahui:**
- n = 50 minggu hanya cukup untuk mendeteksi hubungan sedang (|r| sekitar 0,4).
- Datanya hanya dari satu media, jadi tidak mewakili seluruh pemberitaan atau pendapat masyarakat.
- Yang dinilai hanya berita bertag rupiah, dan hanya judulnya, bukan isi beritanya.
- Kata keras seperti "ambruk" cenderung muncul saat kurs turun tajam. Jadi sebagian sentimen terkait langsung dengan perubahan kurs.
- Jumlah judul per minggu sedikit (median 30,5, dan 8 minggu di bawah 20 saat dianalisis), jadi persentasenya mudah berubah.
- Model sentimen bisa salah membaca judul. Pada data uji, 32 dari 148 judul salah terbaca.
- Label utama dan kamus sama-sama disusun AI (Claude), jadi kecocokan keduanya bisa lebih tinggi daripada kecocokan dengan manusia. Terhadap label manusia, macro-F1 model 0,565, bukan 0,729.
- Judul positif paling sering terlewat. Akibatnya, skor sentimen bisa lebih rendah daripada penilaian manusia.
- Lebih dari separuh judul sampel netral (244 dari 396), jadi perbedaan skor sentimen antarminggu bisa kecil.
- Peristiwa ekonomi lain dapat memengaruhi keduanya.
- JISDOR dihitung dari transaksi 09.00–15.00 WIB dan terbit pukul 15.15 WIB, jadi berita pagi bisa membahas pergerakan hari sebelumnya.
