# HASIL ANALISIS

**Judul:** Analisis Hubungan Perubahan Kurs Rupiah terhadap Dolar AS dengan Sentimen Pemberitaan CNBC Indonesia Sepanjang Tahun 2026

**Objek:** judul berita CNBC Indonesia di halaman tag rupiah, terbit 5 Januari sampai 20 Desember 2026.

Satu-satunya rujukan angka untuk laporan dan PPT.

**Aturan:** isi hanya dengan angka yang dihasilkan skrip, dan sebutkan file sumbernya. Yang belum dihitung tetap ditulis `BELUM ADA`. Jika angka berubah, perbarui di sini lebih dulu, lalu laporan dan PPT.

## Ringkasan

BELUM ADA. Diisi setelah Tahap 7, maksimal 5 kalimat dengan bahasa yang mudah dipahami.

## 1. Data dan cleaning

| Ukuran | Nilai | Sumber |
|---|---|---|
| Halaman berhasil diambil | BELUM ADA | |
| Judul mentah | BELUM ADA | |
| Setelah buang URL ganda | BELUM ADA | |
| Setelah buang di luar periode | BELUM ADA | |
| Judul yang awalan "Video:"-nya dihapus | BELUM ADA | |
| Setelah buang judul ganda | BELUM ADA | |
| Setelah buang di luar topik (judul akhir) | BELUM ADA | |
| Judul per minggu: median (minimum–maksimum) | BELUM ADA | |
| Minggu dengan kurang dari 20 judul | BELUM ADA | |
| Minggu yang dianalisis (dari 50) | BELUM ADA | |

| Data kurs JISDOR | Nilai | Sumber |
|---|---|---|
| Rentang tanggal | 29 Desember 2025 sampai 18 Desember 2026 | `data/kurs/Informasi Kurs Jisdor.xlsx` |
| Jumlah hari kurs | 236 | `data/kurs/jisdor.csv` |
| Hari kerja tanpa kurs | 19, semuanya libur nasional atau cuti bersama | Dicocokkan dengan [SKB 3 Menteri 2026](https://www.setneg.go.id/baca/index/inilah_skb_3_menteri_libur_nasional_dan_cuti_bersama_2026) |
| Pembanding minggu 1 | Rp16.725 (2 Januari 2026) | `hasil/tabel/kurs_mingguan.csv` |
| Minggu dengan perubahan kurs (dari 50) | 50, tidak ada yang kosong | `hasil/tabel/kurs_mingguan.csv` |

## 2. Model sentimen

| Model | Macro-F1 pengembangan | Sumber |
|---|---|---|
| Naive Bayes + TF-IDF | BELUM ADA | |
| SVM + TF-IDF | BELUM ADA | |
| Model siap pakai (nama: BELUM ADA) | BELUM ADA | |
| Kamus sentimen | BELUM ADA | |

| Model terpilih pada data uji | Nilai | Sumber |
|---|---|---|
| Akurasi | BELUM ADA | |
| Macro-F1 | BELUM ADA | |
| Cohen's kappa antarpelabel | BELUM ADA | |

## 3. Statistik deskriptif

| Variabel | Rata-rata | Median | Simpangan baku | Min | Maks |
|---|---|---|---|---|---|
| Perubahan kurs mingguan (%) | BELUM ADA | | | | |
| Skor sentimen | BELUM ADA | | | | |
| % positif | BELUM ADA | | | | |
| % netral | BELUM ADA | | | | |
| % negatif | BELUM ADA | | | | |

## 4. Uji asumsi

| Uji | Statistik | p-value | Arti |
|---|---|---|---|
| Shapiro-Wilk, perubahan kurs | BELUM ADA | | |
| Shapiro-Wilk, skor sentimen | BELUM ADA | | |
| Shapiro-Wilk, residual | BELUM ADA | | |
| Breusch-Pagan | BELUM ADA | | |
| Durbin-Watson | BELUM ADA | tidak ada | |

## 5. Korelasi utama

| Metode | Koefisien | p-value | n | Utama atau pembanding |
|---|---|---|---|---|
| Pearson | BELUM ADA | | | |
| Spearman | BELUM ADA | | | |

- **Alasan memilih metode utama:** BELUM ADA
- **Keputusan terhadap H₀ (α = 0,05):** BELUM ADA

## 6. Regresi linear

| Ukuran | Nilai |
|---|---|
| Persamaan | BELUM ADA |
| Koefisien perubahan kurs | BELUM ADA |
| Interval kepercayaan 95% | BELUM ADA |
| p-value koefisien | BELUM ADA |
| R² | BELUM ADA |
| Jenis galat baku (biasa atau HAC) | BELUM ADA |

- **Arti koefisien dalam kalimat biasa:** BELUM ADA

## 7. Korelasi pelengkap (α ≈ 0,017)

| Pasangan | Koefisien | p-value | Signifikan? |
|---|---|---|---|
| Perubahan kurs dan % positif | BELUM ADA | | |
| Perubahan kurs dan % netral | BELUM ADA | | |
| Perubahan kurs dan % negatif | BELUM ADA | | |

## 8. Uji kepekaan

BELUM ADA. Bandingkan hasil utama dengan hasil tanpa minggu bermasalah.

## 9. Daftar grafik

| Grafik | File | Pesan utama | Dipakai di slide |
|---|---|---|---|
| Alur cleaning | BELUM ADA | | 5 |
| Confusion matrix | BELUM ADA | | 6 |
| Tren kurs dan skor sentimen | BELUM ADA | | 7 |
| Komposisi tiga sentimen | BELUM ADA | | 7 |
| Scatter plot dan garis regresi | BELUM ADA | | 8 dan 9 |
| Word cloud | BELUM ADA | | Cadangan |

## 10. Kesimpulan dan keterbatasan

**Kesimpulan:** BELUM ADA.

**Keterbatasan yang sudah diketahui dari rancangan:**
- n = 50 minggu hanya cukup untuk mendeteksi hubungan sedang (|r| sekitar 0,4).
- Datanya hanya dari satu media, jadi tidak mewakili seluruh pemberitaan atau pendapat masyarakat.
- Yang dinilai hanya berita bertag rupiah, dan hanya judulnya, bukan isi beritanya.
- Kata keras seperti "ambruk" cenderung muncul saat kurs turun tajam. Jadi sebagian sentimen terkait langsung dengan perubahan kurs.
- Jumlah judul per minggu sedikit, jadi persentasenya mudah berubah.
- Model sentimen bisa salah membaca judul.
- Peristiwa ekonomi lain dapat memengaruhi keduanya.
