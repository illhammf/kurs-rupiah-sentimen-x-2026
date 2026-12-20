# CLAUDE.md

Panduan kerja Claude Code untuk proyek UAS Statistika. Baca file ini, `PROGRES.md`, dan `HASIL.md` sebelum mengerjakan apa pun.

## 1. Identitas proyek

- **Judul:** Analisis Hubungan Perubahan Kurs Rupiah terhadap Dolar AS dengan Sentimen Pengguna X Sepanjang Tahun 2026
- **Penyusun:** Ilham Firmansyah, mahasiswa Teknik Informatika, semester 5
- **Mata kuliah:** Statistika (Proyek UAS)
- **Bidang profesi:** Data Analyst bidang ekonomi
- **Tujuan:** mengetahui apakah perubahan kurs mingguan berhubungan dengan sentimen pengguna X, seberapa kuat, dan ke arah mana.
- **Keluaran akhir:** kode, data bersih, tabel dan grafik, laporan, PPT presentasi.

### Ketentuan soal dan tempat pemenuhannya

| Ketentuan dosen | Dipenuhi di |
|---|---|
| Memilih masalah dan menetapkan tujuan | Bagian 1, laporan Bab 1 |
| Menetapkan bidang profesi dan alasan ketertarikan | Laporan Bab 1, ditulis Ilham sendiri |
| Menetapkan lingkup data | Bagian 3 |
| Menulis draf teknik pengolahan data | Bagian 4 sampai 7 |
| Menentukan kriteria data, web scraping dengan Python | Tahap 1 dan 3 |
| Data cleaning sesuai kriteria | Tahap 4 |
| Pengolahan data dan penarikan kesimpulan (uji hipotesis, regresi dan korelasi, atau algoritma klasifikasi) | Tahap 5 sampai 7 |

Pekerjaan yang tidak mendukung salah satu baris di atas berada di luar lingkup. Jangan dikerjakan tanpa persetujuan Ilham. Contoh di luar lingkup: dashboard web, prediksi kurs masa depan, analisis jaringan akun.

## 2. Cara kerja setiap sesi

**Saat mulai**
1. Baca `PROGRES.md` untuk mengetahui tahap aktif, lalu `HASIL.md`.
2. Sebutkan singkat: tahap aktif, yang akan dikerjakan, dan file yang akan diubah.
3. Kerjakan satu tahap saja.

**Saat selesai (wajib, sebelum menyatakan pekerjaan selesai)**
1. Perbarui checklist dan tambahkan satu entri Log Kerja di `PROGRES.md`.
2. Jika ada angka atau temuan baru, catat di `HASIL.md` beserta file sumbernya.
3. Jika rancangan berubah, catat alasannya di tabel Keputusan pada `PROGRES.md`.
4. Jelaskan ke Ilham dalam bahasa Indonesia: apa yang dikerjakan, artinya, dan langkah berikutnya.
5. Beri saran commit: daftar file yang perlu dimasukkan dan pesan commit berbahasa Indonesia. Jangan commit sendiri.

Centang tugas hanya jika keluarannya benar-benar ada dan sudah dicek. Jika gagal atau baru sebagian, tulis apa adanya.

**Tanda ⛔ di `PROGRES.md`** berarti berhenti dan tunggu persetujuan Ilham sebelum lanjut.

## 3. Lingkup data

| Komponen | Ketentuan |
|---|---|
| Periode | 5 Januari sampai 20 Desember 2026 |
| Unit analisis | Minggu (Senin sampai Minggu), n = 50. Minggu 1 = 5–11 Januari, minggu 50 = 14–20 Desember |
| Hari pengambilan tweet | Senin sampai Jumat, 250 hari |
| Target | 20 tweet bersih per hari, sekitar 100 per minggu, sekitar 5.000 total |
| Sumber tweet | Pencarian X melalui Tweet Harvest |
| Sumber kurs | Kurs referensi JISDOR, Bank Indonesia (bi.go.id), termasuk kurs terakhir sebelum 5 Januari sebagai pembanding minggu 1 |

**Kriteria tweet yang dipakai:** berbahasa Indonesia, membahas kurs rupiah terhadap dolar AS, ditulis pengguna (bukan akun media atau bot), bukan promosi, dan bukan duplikat.

## 4. Crawling

**Crawling X dihentikan permanen pada 20 Desember 2026.** Bagian ini, skrip, dan hasil X disimpan sebagai dokumentasi. Jangan menjalankannya lagi, jangan berganti akun, dan jangan memakai API berbayar. Jalur YouTube juga ditahan karena aturan YouTube, jadi jangan menjalankan `src/01_crawling_youtube.py`. GDELT dihentikan karena permintaannya ditolak. Usulan yang sedang diuji adalah judul berita CNBC Indonesia (lihat tabel Keputusan di `PROGRES.md`).

- Query dasar: `(rupiah OR kurs) (dolar OR dollar OR usd) -filter:links since_time:<awal> until_time:<akhir>`, dengan waktu dalam detik Unix.
- Skrip bisa mencari per minggu (`--minggu`, limit 100) atau per hari (`--tanggal`, limit 40). Pilihan untuk crawling penuh masih berstatus Usulan di `PROGRES.md`.
- **Jangan pakai `since:` dan `until:`.** Pada uji coba 14 Januari, 16 dari 40 tweet ternyata bertanggal hari berikutnya.
- **Jangan tambahkan `lang:id`.** Digabung dengan tanggal, hasilnya pernah kosong. Saring bahasa lewat kolom `lang` saat cleaning.
- **Pertahankan `-filter:links`.** Tujuannya mengurangi akun media, yang tweetnya sering bertautan. Tweet bergambar tetap muncul (32 dari 66 tweet uji coba), tetapi tweet pengguna yang bertautan ikut hilang. Jangan memakai daftar `-from:` di query.
- Kata kunci harus sama untuk semua tanggal. Jika diubah, ulangi semua tanggal. Hindari kata bermuatan seperti "anjlok".
- Skrip utama Python (`src/`), memanggil Tweet Harvest versi **2.7.1** lewat `subprocess`. Jangan pakai `@latest` agar hasil bisa diulang.

Contoh bentuk perintah:
```
npx -y tweet-harvest@2.7.1 -o "tweet_minggu_2026-01-12" -s "(rupiah OR kurs) (dolar OR dollar OR usd) -filter:links since_time:1768150800 until_time:1768755600" --tab LATEST -l 100 --token <dari .env>
```

**Perilaku Tweet Harvest yang harus ditangani**
- Hasil selalu ditulis ke `./tweets-data/`. Pindahkan ke `data/mentah/`.
- Jika tab LATEST kosong, alat ini bisa beralih ke tab TOP. Deteksi dari output dan catat, karena tweet populer tidak sebanding dengan tweet terbaru.
- Kesalahan tidak selalu menghasilkan exit code gagal. Periksa keberadaan file dan jumlah barisnya.
- Jumlah tweet bisa melebihi limit karena disimpan per halaman.
- Baca semua kolom ID sebagai teks, jangan sebagai angka.

**Zona waktu:** satu hari pencarian = 00.00 WIB sampai sebelum 00.00 WIB hari berikutnya. Contoh 14 Januari: `since_time:1768323600 until_time:1768410000`. Satu minggu pencarian = Senin 00.00 WIB sampai sebelum Senin berikutnya 00.00 WIB. Tetap periksa `created_at` dan buang tweet di luar rentang itu saat data dibaca, tanpa mengubah file di `data/mentah/`. Tentukan minggu berdasarkan tanggal pencarian, dan simpan juga `created_at` dalam WIB.

**Risiko bias jam:** tab LATEST mengambil tweet paling akhir. Pada hari ramai, 40 tweet bisa berasal dari satu atau dua jam saja. Pada uji coba, ukur rentang jamnya. Jika kurang dari 6 jam, usulkan pembagian jendela waktu dengan `since_time:` dan `until_time:`.

**Batas aman**
- Simpan satu file per hari, lewati tanggal yang sudah ada, dan catat status tiap tanggal di `data/mentah/log_crawling.csv`.
- Maksimal 25 tanggal per sesi dengan jeda acak 30–60 detik.
- Jika terkena rate limit, login gagal, atau muncul verifikasi: berhenti dan laporkan. Jangan mengakali dengan akun lain, proxy, atau rotasi token.
- Jangan menjalankan crawling tanpa izin Ilham pada sesi itu.

## 5. Cleaning

Urutan, dengan jumlah baris sebelum dan sesudah **setiap** langkah dicatat ke `hasil/tabel/alur_cleaning.csv`:
1. Hapus duplikat berdasarkan `id_str`.
2. Hapus teks yang sama persis setelah URL dan mention dibuang.
3. Pertahankan `lang` = `in` atau `id`. Cek manual contoh yang terbuang.
4. Buang akun media dan bot. Simpan daftar akun dan alasannya.
5. Buang promosi, jual beli valas, dan tweet di luar topik.
6. Buang tweet yang tersisa kurang dari 3 kata.
7. Ambil acak maksimal 20 tweet per hari dengan `random_state=42`.

Simpan dua versi teks:
- `teks_model`: pembersihan ringan. Pertahankan kata negasi ("tidak", "nggak"), emoji, dan tanda baca.
- `teks_wordcloud`: huruf kecil, tanpa simbol, stopword dihapus, stemming Sastrawi.

Jangan memakai teks hasil stemming untuk model sentimen tanpa membandingkannya dulu. Notebook dosen menggabungkan semua tweet menjadi satu teks; itu hanya cocok untuk word cloud.

## 6. Sentimen

| Label | Definisi |
|---|---|
| Positif | Optimis, mendukung, atau mengapresiasi kondisi rupiah |
| Netral | Informasi, pertanyaan, atau arah kurs tanpa penilaian |
| Negatif | Khawatir, mengeluh, marah, atau mengkritik kondisi rupiah |

Sarkasme dilabeli menurut maksudnya. "Mantap, dolar naik lagi" = negatif. Nilai sikap terhadap **kondisi rupiah**, bukan dukungan terhadap tokoh atau partai.

**Acuan label:** `PANDUAN_LABEL.md`, dipakai Ilham dan pelabel kedua. Jika tafsirnya berbeda dengan bagian ini, panduan itu yang berlaku. Aturan terpentingnya untuk judul berita: arah kurs dengan kata biasa ("rupiah melemah") berlabel netral, kata keras atau dramatis ("rupiah ambruk") negatif, dan kata yang mengapresiasi ("rupiah perkasa") positif.

**Pelabelan manual:** 400 tweet acak yang tersebar di semua minggu. Dilakukan Ilham, **bukan Claude Code**. Lembar label tidak boleh menampilkan tanggal, kurs, atau prediksi model. Sebisa mungkin 100 di antaranya dilabeli orang kedua untuk menghitung Cohen's kappa. Dua contoh di `PANDUAN_LABEL.md` yang berasal dari data uji coba ("19 juta lapangan kerja" dan "mendekati 17 ribu rupiah") tidak boleh masuk sampel.

**Pemilihan model**
1. Bagi data berlabel menjadi 250 pengembangan dan 150 uji, dengan stratifikasi label.
2. Bandingkan empat model: Naive Bayes + TF-IDF, SVM + TF-IDF, satu model sentimen bahasa Indonesia siap pakai, dan model kamus. Verifikasi nama, label, dan lisensi model siap pakai di halaman resminya.
   - Model kamus memakai `data/kamus/kamus_sentimen.csv`, dengan cara hitung di `PANDUAN_LABEL.md`. Perannya pembanding dan alat penjelasan, bukan pengganti label manusia.
   - Istilah kamus hanya boleh ditambah dari 250 data pengembangan, tidak dari 150 data uji. Catat setiap perubahan di `PROGRES.md`.
3. Pilih berdasarkan macro-F1 pada data pengembangan (cross-validation untuk NB dan SVM).
4. Pakai data uji **satu kali** untuk melaporkan akurasi, macro-F1, dan confusion matrix model terpilih.
5. Jika macro-F1 uji di bawah 0,60, berhenti dan diskusikan. Angka 0,60 adalah batas kerja proyek ini, bukan standar baku.

## 7. Analisis statistik

**Variabel mingguan**
- **X, perubahan kurs (%)** = (kurs akhir minggu ini − kurs akhir minggu lalu) ÷ kurs akhir minggu lalu × 100. Nilai positif berarti **rupiah melemah**. Pakai kurs terakhir yang tersedia dalam minggu itu.
- **Y, skor sentimen** = % positif − % negatif, rentang −100 sampai 100.

Minggu tanpa data kurs (misalnya libur panjang) atau dengan kurang dari 60 tweet bersih diberi tanda. Jangan mengisi nilainya dengan perkiraan. Laporkan jumlah minggu yang benar-benar dianalisis.

**Hipotesis (dua arah, α = 0,05)**
- H₀: tidak ada hubungan antara perubahan kurs mingguan dan skor sentimen.
- H₁: ada hubungan antara perubahan kurs mingguan dan skor sentimen.

**Urutan analisis**
1. Deskriptif: rata-rata, median, simpangan baku, minimum, maksimum, tren tiga sentimen.
2. Scatter plot dan pemeriksaan pencilan.
3. Uji normalitas Shapiro-Wilk untuk X dan Y.
4. Korelasi utama: **Pearson** jika keduanya mendekati normal, hubungan tampak linear, dan tidak ada pencilan berpengaruh. Selain itu **Spearman**. Laporkan keduanya, tetapi tentukan yang utama dari aturan ini, bukan dari p-value terkecil.
5. Regresi linear sederhana Y terhadap X: persamaan, koefisien, interval kepercayaan 95%, R², p-value.
6. Pemeriksaan residual: normalitas, Breusch-Pagan, Durbin-Watson, Cook's distance. Jika ada autokorelasi atau heteroskedastisitas, pakai galat baku HAC (Newey-West).
7. Pelengkap: korelasi X dengan % positif, % netral, dan % negatif, dengan α = 0,05 ÷ 3 ≈ 0,017. Ketiganya berjumlah 100%, jadi jangan dimasukkan bersama ke satu regresi.
8. Uji kepekaan: ulangi analisis utama tanpa minggu yang diberi tanda atau pencilan berpengaruh.

**Aturan interpretasi**
- Tulis "berhubungan", bukan "menyebabkan" atau "berpengaruh".
- Jika p ≥ 0,05, tulis "belum cukup bukti adanya hubungan", bukan "terbukti tidak ada hubungan".
- Hasil tidak signifikan adalah hasil yang sah. **Jangan mengubah periode, kata kunci, atau metode demi mendapat hasil signifikan.**

**Keterbatasan yang wajib ditulis:** n = 50 hanya cukup untuk mendeteksi hubungan sedang (|r| sekitar 0,4); pengguna X tidak mewakili seluruh masyarakat; hasil pencarian X tidak lengkap; model sentimen bisa salah, terutama pada sarkasme; peristiwa ekonomi lain dapat memengaruhi keduanya.

## 8. Struktur folder

```
data/mentah/      hasil crawling asli, TIDAK PERNAH diubah
data/kurs/        data JISDOR
data/kamus/       kamus sentimen, satu-satunya isi data/ yang masuk git
data/bersih/      hasil cleaning, label, sentimen, data mingguan
notebook/         notebook dosen (referensi) dan notebook analisis
src/              01_crawling.py, 02_cleaning.py, 03_sentimen.py, 04_mingguan.py, 05_statistik.py, 06_visualisasi.py
hasil/grafik/     PNG 300 dpi
hasil/tabel/      CSV
laporan/          laporan akhir
presentasi/       PPT dan catatan bicara
```

## 9. Lingkungan dan kode

- Windows, PowerShell, Python 3.12 di `.venv`, Node.js v24. Jalankan Python dengan `.\.venv\Scripts\python.exe`.
- Notebook dosen dibuat untuk Google Colab. Jangan menjalankan `apt`, `sudo`, atau `n`, dan jangan memakai path `/content/`.
- Pakai `pathlib`, encoding `utf-8-sig` untuk CSV yang akan dibuka di Excel, dan `random_state=42`.
- Kode sederhana, dengan komentar bahasa Indonesia yang menjelaskan **alasan**. Ilham harus mampu menjelaskannya saat presentasi.
- Catat library baru di `requirements.txt`.

## 10. Larangan

- **Jangan mengarang** data, label, hasil uji, atau referensi. Tulis "BELUM ADA" jika datanya belum tersedia.
- Setiap angka di laporan dan PPT harus berasal dari file di `hasil/` yang dibuat oleh skrip.
- Label grafik harus berasal dari data, bukan diketik manual.
- Jangan menampilkan, mencetak, atau menulis `X_AUTH_TOKEN` ke log, kode, atau notebook. Token hanya ada di `.env`.
- Samarkan username di laporan, grafik, dan PPT.
- Jangan commit, push, atau menghapus data tanpa diminta.

## 11. Laporan dan PPT

Kerjakan setelah tahap statistik disetujui. Format laporan mengikuti ketentuan dosen. Jika belum ada, tanyakan.

**Kerangka laporan:** Pendahuluan, Landasan Teori, Metode, Hasil dan Pembahasan, Kesimpulan dan Keterbatasan, Daftar Pustaka. Referensi harus nyata dan sudah dicek. Alasan ketertarikan pada bidang ditulis dari jawaban Ilham.

**Kerangka PPT (10–12 slide, satu pesan per slide):**
1. Judul
2. Masalah dan alasan memilih topik
3. Tujuan dan hipotesis
4. Data dan kriteria
5. Alur crawling dan cleaning, dengan jumlah tweet tiap langkah
6. Cara mengukur sentimen dan kinerja model
7. Tren kurs dan sentimen sepanjang 2026
8. Hasil korelasi
9. Hasil regresi
10. Kesimpulan terhadap hipotesis
11. Keterbatasan dan saran

Siapkan catatan bicara dan daftar pertanyaan yang mungkin diajukan dosen beserta jawabannya.
