# CLAUDE.md

Panduan kerja Claude Code untuk proyek UAS Statistika. Baca file ini, `PROGRES.md`, dan `HASIL.md` sebelum mengerjakan apa pun.

## 1. Identitas proyek

- **Judul (dikunci):** Analisis Hubungan Perubahan Kurs Rupiah terhadap Dolar AS dengan Sentimen Pemberitaan CNBC Indonesia Sepanjang Tahun 2026
- **Objek:** judul berita CNBC Indonesia. Dosen sudah menyetujui perubahan dari pengguna X. Jangan mengubah judul atau sumber lagi tanpa permintaan Ilham.
- **Penyusun (Kelompok 1):** Ilham Firmansyah, mahasiswa Teknik Informatika, semester 5, dan Rio Darmawanto, mahasiswa Sistem Informasi, semester 5 (pelabel kedua)
- **Mata kuliah:** Statistika (Proyek UAS)
- **Bidang profesi:** Data Analyst bidang ekonomi
- **Tujuan:** mengetahui apakah perubahan kurs mingguan berhubungan dengan sentimen pemberitaan CNBC Indonesia, seberapa kuat, dan ke arah mana.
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
| Sumber berita | Halaman tag rupiah CNBC Indonesia, https://www.cnbcindonesia.com/tag/rupiah |
| Data yang diambil | Judul, tanggal terbit, kategori, dan URL. Isi berita tidak diambil |
| Jumlah | Semua judul sesuai topik dipakai, tanpa pengambilan acak. Minimal 20 judul per minggu |
| Sumber kurs | Kurs referensi JISDOR, Bank Indonesia (bi.go.id), termasuk kurs terakhir sebelum 5 Januari sebagai pembanding minggu 1 |

**Kriteria judul yang dipakai:** membahas rupiah terhadap dolar AS atau kondisi rupiah secara umum, dan bukan duplikat. Yang dibuang: judul yang hanya tentang IHSG, dan judul yang hanya membahas rupiah terhadap mata uang lain seperti SGD, karena variabel X memakai kurs dolar AS.

**Aturan cadangan jika data berita tidak sampai Januari** (ditetapkan sebelum sentimen dihitung): jika terkumpul minimal 30 minggu lengkap, pakai periode itu dan sesuaikan judulnya. Periode analisisnya dimulai dari minggu lengkap paling awal sampai minggu 50. Jika kurang dari 30 minggu, analisis harian pada periode yang tersedia.

**Analisis mingguan adalah analisis utama.** Analisis harian HANYA dijalankan jika data mingguan kurang dari 30 minggu lengkap. Jika mingguan cukup, harian tidak dijalankan dan tidak dilaporkan. `05_harian.py` dan `06_statistik.py --harian` menolak berjalan jika `data_mingguan.csv` sudah mencapai 30 minggu lengkap.

## 4. Pengambilan data

- Skrip: `src/01_crawling_cnbc.py --penuh`, memakai `requests` dan BeautifulSoup. Dimulai dari halaman 1 sampai seluruh isi halaman terbit sebelum 5 Januari 2026.
- Jeda acak 60–90 detik antarhalaman, dan istirahat 15 menit setiap 25 halaman. Setiap 25 halaman, ringkasan (halaman terakhir dan tanggal terbit tertua) ditulis ke `log.csv`. Jumlah halaman per sesi dibatasi Ilham lewat `--sampai-halaman`. Setiap halaman disimpan ke `data/mentah/cnbc/halaman_NNN.csv`, jadi pengambilan bisa dilanjutkan jika terhenti.
- Tanggal terbit diambil dari URL (WIB), karena halaman hanya menampilkan "2 hari yang lalu".
- Jika muncul 403, 429, atau verifikasi: langsung berhenti dan laporkan. Jika koneksi ditutup: tunggu 10 menit, coba halaman itu satu kali lagi, lalu berhenti total jika gagal. Jika koneksi ditutup 2 kali dalam satu sesi (satu kali skrip dijalankan): berhenti, walaupun percobaan ulangnya berhasil. Setelah berhenti, jangan dijalankan lagi tanpa izin Ilham. Jangan menyamar sebagai browser, memakai proxy, mengganti alamat IP, mengubah identitas program, atau mengakali pembatasan.
- Di sesi terakhir, halaman terbaru diambil ulang ke file terpisah (`halaman_NNN_ulang.csv`) mulai dari halaman 1, maksimal 5 halaman, sampai bersambung dengan data yang sudah ada (ada URL yang sama). Dengan `--sampai-halaman`, langkah ini hanya dijalankan jika ditambah `--ambil-ulang`. URL ganda dan berita setelah 20 Desember dibuang saat cleaning.
- `robots.txt` situs itu mengizinkan semua halaman untuk program umum. Disclaimer-nya hanya mengizinkan pemakaian pribadi nonkomersial, jadi daftar judul tidak disebarkan dan sumbernya selalu disebut.
- Jangan mengambil data lagi tanpa izin Ilham pada sesi itu.

**Sumber lama (X, YouTube, GDELT) sudah dihentikan, dan filenya dihapus.** Alasannya ada di `docs/riwayat-sumber-data.md`. Jangan dihidupkan lagi, jangan memakai API berbayar, dan jangan berganti akun.

## 5. Cleaning

Skrip: `src/02_cleaning.py`. Jumlah baris sebelum dan sesudah **setiap** langkah dicatat ke `hasil/tabel/alur_cleaning.csv`:
1. Buang URL ganda. Berita bisa muncul di dua halaman jika ada berita baru saat pengambilan.
2. Buang berita di luar 5 Januari sampai 20 Desember 2026.
3. Hapus awalan "Video:".
4. Buang judul ganda, yaitu teks sama persis dan terbit di hari yang sama. Judul sama yang terbit di hari lain tetap dipakai.
5. Buang judul di luar topik. Judul yang dibuang disimpan beserta alasannya supaya bisa dicek.

Untuk word cloud saja, teks diubah ke huruf kecil, tanpa simbol dan stopword, lalu di-stemming dengan Sastrawi. Jangan memakai teks hasil stemming untuk model sentimen tanpa membandingkannya dulu.

## 6. Sentimen

| Label | Definisi |
|---|---|
| Positif | Memakai kata yang mengapresiasi rupiah, atau optimis |
| Netral | Informasi, pertanyaan, atau arah kurs dengan kata biasa |
| Negatif | Memakai kata keras atau dramatis tentang rupiah, khawatir, atau mengkritik |

Sarkasme dilabeli menurut maksudnya. Nilai nada judul terhadap **kondisi rupiah**, bukan dukungan terhadap tokoh atau partai.

**Acuan label:** `PANDUAN_LABEL.md`, dipakai Ilham dan pelabel kedua. Jika tafsirnya berbeda dengan bagian ini, panduan itu yang berlaku. Aturan terpentingnya untuk judul berita: arah kurs dengan kata biasa ("rupiah melemah") berlabel netral, kata keras atau dramatis ("rupiah ambruk") negatif, dan kata yang mengapresiasi ("rupiah perkasa") positif.

**Pelabelan manual:** 400 judul acak yang tersebar di semua minggu, di `data/bersih/label_ilham.xlsx`. Atas permintaan Ilham (29 Desember 2026), 400 judul ini dilabeli **Claude Code**, hanya dari nomor dan judul, dengan `PANDUAN_LABEL.md`. Laporan wajib menyebut bahwa label utama dibuat AI. **Lembar pelabel kedua tidak boleh diisi Claude Code**, supaya kappa mengukur kesepakatan AI dengan manusia. Lembar label tidak boleh menampilkan tanggal, kurs, atau prediksi model. 100 di antaranya dilabeli orang kedua di `label_pelabel2.xlsx` untuk menghitung Cohen's kappa. Judul yang maknanya sudah dibahas dengan Ilham tidak boleh masuk sampel. Nomor dipasangkan kembali lewat `kunci_label.csv`, yang tidak dibuka saat melabeli.

**Pemilihan model**
1. Keluarkan judul berlabel "buang" dan laporkan jumlahnya. Bagi sisanya menjadi 250 pengembangan dan 150 uji, dengan stratifikasi label.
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

Minggu tanpa data kurs (misalnya libur panjang) atau dengan kurang dari 20 judul sesuai topik diberi tanda. Jangan mengisi nilainya dengan perkiraan. Laporkan jumlah minggu yang benar-benar dianalisis.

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

**Keterbatasan yang wajib ditulis:** n = 50 hanya cukup untuk mendeteksi hubungan sedang (|r| sekitar 0,4); hanya satu media, jadi tidak mewakili seluruh pemberitaan atau pendapat masyarakat; hanya berita bertag rupiah, dan hanya judulnya; kata keras cenderung muncul saat kurs turun tajam, jadi sebagian sentimen terkait langsung dengan variabel X; jumlah judul per minggu sedikit, jadi persentasenya mudah berubah; model sentimen bisa salah; peristiwa ekonomi lain dapat memengaruhi keduanya; JISDOR dihitung dari transaksi 09.00–15.00 WIB dan terbit pukul 15.15 WIB (bi.go.id), sehingga berita pagi bisa membahas pergerakan hari sebelumnya.

## 8. Struktur folder

```
data/mentah/      hasil crawling asli, TIDAK PERNAH diubah
data/kurs/        data JISDOR. File Excel asli tidak pernah diubah
data/kamus/       kamus sentimen, satu-satunya isi data/ yang masuk git
data/bersih/      hasil cleaning, label, sentimen, data mingguan
notebook/         notebook dosen (referensi) dan notebook analisis
src/              01_crawling_cnbc.py, 02_kurs_mingguan.py, 02_cleaning.py, 03_lembar_label.py, 04_sentimen.py, 05_mingguan.py, 05_harian.py (cadangan), 06_statistik.py, 07_visualisasi.py
hasil/grafik/     PNG 300 dpi
hasil/tabel/      CSV
laporan/          laporan akhir
presentasi/       PPT dan catatan bicara
```

## 9. Lingkungan dan kode

- Windows, PowerShell, Python 3.12 di `.venv`. Jalankan Python dengan `.\.venv\Scripts\python.exe`.
- Notebook dosen dibuat untuk Google Colab. Jangan menjalankan `apt`, `sudo`, atau `n`, dan jangan memakai path `/content/`.
- Pakai `pathlib`, encoding `utf-8-sig` untuk CSV yang akan dibuka di Excel, dan `random_state=42`.
- Kode sederhana, dengan komentar bahasa Indonesia yang menjelaskan **alasan**. Ilham harus mampu menjelaskannya saat presentasi.
- Catat library baru di `requirements.txt`.

## 10. Larangan

- **Jangan mengarang** data, label, hasil uji, atau referensi. Tulis "BELUM ADA" jika datanya belum tersedia.
- Setiap angka di laporan dan PPT harus berasal dari file di `hasil/` yang dibuat oleh skrip.
- Label grafik harus berasal dari data, bukan diketik manual.
- Jangan menampilkan, mencetak, atau menulis isi `.env` ke log, kode, atau notebook. Isinya tidak dipakai lagi oleh proyek ini.
- Jangan menyebarkan daftar judul lengkap. Di laporan dan PPT cukup beberapa contoh, dengan sumber CNBC Indonesia.
- Jangan commit, push, atau menghapus data tanpa diminta.

## 11. Laporan dan PPT

Kerjakan setelah tahap statistik disetujui. Format laporan mengikuti ketentuan dosen. Jika belum ada, tanyakan.

**Kerangka laporan** (permintaan Ilham, 30 Desember 2026), ditulis di `laporan/laporan.md`: Bab 1 Pendahuluan, Bab 2 Dasar Teori dan Tinjauan Pustaka, Bab 3 Metodologi dan Perancangan, Bab 4 Hasil dan Pembahasan, Bab 5 Kesimpulan, Daftar Pustaka. Bab 2 menjelaskan semua algoritma yang disebut dosen (Naive Bayes, Random Forest, Logistic Regression, SVM, Decision Tree, XGBoost) dan menyebut mana yang dijalankan. Referensi harus nyata dan sudah dicek. Alasan ketertarikan pada bidang ditulis dari jawaban Ilham.

**Kerangka PPT (10–12 slide, satu pesan per slide):**
1. Judul
2. Masalah dan alasan memilih topik
3. Tujuan dan hipotesis
4. Data dan kriteria
5. Alur pengambilan data dan cleaning, dengan jumlah judul tiap langkah
6. Cara mengukur sentimen dan kinerja model
7. Tren kurs dan sentimen sepanjang 2026
8. Hasil korelasi
9. Hasil regresi
10. Kesimpulan terhadap hipotesis
11. Keterbatasan dan saran

Siapkan catatan bicara dan daftar pertanyaan yang mungkin diajukan dosen beserta jawabannya.
