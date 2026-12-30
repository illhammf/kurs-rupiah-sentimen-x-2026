# PROGRES PROYEK

**Judul (dikunci):** Analisis Hubungan Perubahan Kurs Rupiah terhadap Dolar AS dengan Sentimen Pemberitaan CNBC Indonesia Sepanjang Tahun 2026

**Objek:** judul berita CNBC Indonesia.

Diperbarui Claude Code di akhir setiap sesi. Aturannya ada di `CLAUDE.md` bagian 2.

## Status saat ini

- **Tahap aktif:** 10. Laporan disetujui Ilham. PPT 12 slide dan catatan bicara selesai di `presentasi/`, menunggu dicek Ilham dan Rio. Hasil utama: Spearman −0,536, p < 0,001, H₀ ditolak
- **Langkah berikutnya:** ⛔ Ilham dan Rio mengecek PPT, lalu berlatih dengan `presentasi/catatan_bicara.md` sampai paham interpretasinya. Kamus, label, model, dan metode korelasi tidak boleh diubah lagi
- **Data sekarang:** 5 Januari sampai 20 Desember 2026, judul tetap. 1.617 judul bersih, 50 minggu lengkap. 43 minggu punya minimal 20 judul. 7 minggu kurang (1, 7, 8, 11, 12, 33, 36). Saat dianalisis menjadi 8 minggu bertanda, karena satu judul minggu 6 berlabel "buang". Aturan judul ganda diperbarui 21 Desember pukul 16.40. Aturan cadangan tidak dipakai
- **Hambatan:** tidak ada. Lembar label sudah dipulihkan 29 Desember pukul 22.41. File xlsx tidak lagi dibuka di VS Code
- **Tenggat UAS:** sekitar 3 Januari 2027
- **Tanggal presentasi:** 12 Januari 2027

### Jadwal menuju tenggat

| Pekerjaan | Waktu | Tahap |
|---|---|---|
| Crawling selesai | Paling lambat 22 Desember 2026 | 3 |
| Cleaning | 23 Desember | 4 |
| Pelabelan | 24–26 Desember | 5 |
| Sentimen | 27–28 Desember | 5 dan 6 |
| Statistik | 29 Desember | 7 dan 8 |
| Laporan | 30–31 Desember | 9 |
| PPT | 1–2 Januari 2027 | 10 |
| **Tenggat UAS** | **Sekitar 3 Januari 2027** | |

## Checklist

⛔ = berhenti dan tunggu persetujuan Ilham.

### Tahap 0. Persiapan
- [x] Judul ditetapkan
- [x] Folder proyek dibuat
- [x] `.venv` dibuat dan library dasar terpasang
- [x] Node.js tersedia (v24.21.0)
- [x] Query diuji manual di X untuk 14 Januari, 4 Juni, dan 9 September: ada hasil
- [x] Library tambahan terpasang (`scikit-learn`), `requirements.txt` dibuat
- [x] `.env` sudah masuk `.gitignore`. Isinya tidak dipakai lagi sejak jalur X dan YouTube dihapus
- [x] Notebook dosen dipindah ke `notebook/`

### Tahap 1. Uji coba crawling
Sumber lama (dihentikan, filenya dihapus, alasannya di `docs/riwayat-sumber-data.md`):
- [x] X diuji lewat Tweet Harvest untuk tiga tanggal dan dua minggu. Dihentikan karena akun dikunci
- [x] Komentar YouTube direncanakan. Ditahan karena aturan YouTube, uji coba tidak pernah dijalankan
- [x] GDELT dicoba. Ditolak dua kali, 0 data

Judul berita CNBC Indonesia (**dipakai**):
- [x] `robots.txt` dan disclaimer dibaca: tidak ada larangan scraping, hanya larangan pemakaian ulang secara komersial
- [x] Definisi label untuk berita dan kamus diperbarui sebelum data diambil
- [x] `src/01_crawling_cnbc.py`, 6 tes tanpa internet, dan uji 3 halaman (30 judul, `hasil/tabel/uji_coba_cnbc.csv`)
- [x] Dosen mengizinkan objeknya diganti menjadi pemberitaan CNBC Indonesia (disampaikan Ilham)
- [x] Pengambilan penuh dan batas minimal 20 judul per minggu disetujui Ilham

### Tahap 2. Data kurs
- [x] Data JISDOR diunduh Ilham ke `data/kurs/Informasi Kurs Jisdor.xlsx`, termasuk kurs terakhir sebelum 5 Januari (2 Januari 2026)
- [x] Tanggal kosong dan hari libur diperiksa: 19 hari kerja tanpa kurs, semuanya libur nasional atau cuti bersama
- [x] Perubahan kurs mingguan dihitung (`src/02_kurs_mingguan.py`, `hasil/tabel/kurs_mingguan.csv`). Tidak ada minggu tanpa data

### Tahap 3. Pengambilan penuh CNBC Indonesia
- [x] Mode `--penuh` dibuat: satu file per halaman, bisa dilanjutkan, batas halaman per sesi, ringkasan log setiap 25 halaman, ambil ulang halaman terbaru sampai bersambung, 17 tes tanpa internet
- [x] Semua halaman sampai sebelum 5 Januari 2026 diambil: 217 halaman. Halaman 217 seluruhnya terbit 30 Desember 2025 sampai 3 Januari 2026
- [x] Halaman terbaru diambil ulang: 1 halaman, langsung bersambung. 7 berita barunya terbit 21 Desember, jadi dibuang saat cleaning
- [ ] ⛔ Kelengkapan data diperiksa. Diperiksa 21 Desember: 50 minggu lengkap, 42 dengan minimal 20 judul. Menunggu persetujuan Ilham

### Tahap 4. Cleaning
- [x] `src/02_cleaning.py` dibuat, dites, dan dijalankan pada data lengkap (21 Desember)
- [x] Judul yang dibuang ditinjau (`data/bersih/judul_dibuang.csv`): dibaca Claude atas permintaan Ilham, 5 judul dikembalikan
- [x] `hasil/tabel/alur_cleaning.csv` dibuat
- [x] Jumlah judul bersih per minggu dicek (minimal 20): 43 dari 50 minggu cukup (`hasil/tabel/judul_per_minggu.csv`)
- [x] ⛔ Data bersih disetujui Ilham (29 Desember, "tinjau judul_dibuang, setujui")

### Tahap 5. Sentimen
- [x] `src/04_sentimen.py` dibuat dan diuji dengan data buatan
- [x] Model siap pakai w11wo terpasang sebagai pembanding keempat, dicoba pada 10 judul buatan
- [x] Lembar label dibuat: `label_ilham.xlsx` (400 judul, 8 per minggu) dan `label_pelabel2.xlsx` (100 dari 400 itu, 2 per minggu), tanpa tanggal, kurs, atau skor kamus. Dibuat ulang 29 Desember setelah peninjauan
- [x] 400 judul dilabeli, oleh Claude atas permintaan Ilham (bukan Ilham)
- [x] Manusia (Rio Darmawanto) melabeli 100 judul, Cohen's kappa dihitung: 0,675 (`hasil/tabel/kappa.csv`)
- [x] Empat model (termasuk kamus) dibandingkan pada data pengembangan. Terpilih: Kamus, macro-F1 0,627, lalu 0,848 setelah dilengkapi 41 istilah (`hasil/tabel/model_pengembangan.csv`)
- [x] Model terpilih diuji satu kali pada data uji: akurasi 0,784, macro-F1 0,729 (`hasil/tabel/model_uji.csv`)
- [x] Model diperiksa dengan label manusia: macro-F1 0,565, kappa 0,372, 72 judul (`hasil/tabel/model_vs_pelabel2.csv`)
- [x] ⛔ Model disetujui Ilham (30 Desember), lalu 1.613 judul diberi label (`data/bersih/judul_sentimen.csv`)

### Tahap 6. Data mingguan
- [x] `src/05_mingguan.py` dibuat dan diuji dengan data buatan, lalu dijalankan pada data asli
- [x] Persentase tiga sentimen dan skor sentimen dihitung
- [x] Digabung dengan perubahan kurs menjadi `data/bersih/data_mingguan.csv`
- [x] Minggu bermasalah diberi tanda: 8 minggu (1, 6, 7, 8, 11, 12, 33, 36)

### Tahap 7. Analisis statistik
- [x] `src/06_statistik.py` dibuat dan diuji dengan data buatan, lalu dijalankan pada data asli
- [x] Cadangan analisis harian (`src/05_harian.py` dan `06_statistik.py --harian`) dibuat dan diuji dengan data buatan
- [x] Statistik deskriptif (`deskriptif.csv`)
- [x] Uji normalitas dan pemeriksaan pencilan (`uji_normalitas.csv`, `minggu_berpengaruh.csv`)
- [x] Korelasi utama: Spearman −0,536 (`korelasi.csv`)
- [x] Regresi linear dan pemeriksaan residual (`regresi.csv`)
- [x] Korelasi pelengkap per sentimen (`korelasi_pelengkap.csv`)
- [x] Uji kepekaan (`uji_kepekaan.csv`)
- [ ] ⛔ Interpretasi dibahas dan dipahami Ilham

### Tahap 8. Visualisasi
- [x] Alur cleaning (`hasil/grafik/alur_cleaning.png`, data asli)
- [x] Tren kurs dan skor sentimen (`hasil/grafik/tren_kurs_sentimen.png`, data asli)
- [x] Komposisi tiga sentimen per minggu (`hasil/grafik/komposisi_sentimen.png`, data asli)
- [x] Scatter plot dengan garis regresi (`hasil/grafik/scatter_kurs_sentimen.png`, data asli)
- [x] Confusion matrix (`hasil/grafik/confusion_matrix.png`, data asli)
- [x] Word cloud (`hasil/grafik/word_cloud.png`, data asli)
- [x] Tambahan untuk slide data: judul per minggu dan kurs mingguan (`judul_per_minggu.png`, `kurs_mingguan.png`, data asli)

### Tahap 9. Laporan
- [x] Format ditentukan Ilham: Bab 1 sampai Bab 5 dan daftar pustaka. Batas halaman dari dosen belum diketahui
- [x] Alasan ketertarikan ditulis dari jawaban Ilham (subbab 1.4)
- [x] Draf laporan (`laporan/laporan.md`)
- [x] Semua angka dicocokkan dengan `HASIL.md` dan file di `hasil/tabel/`
- [x] Nama universitas dan dosen pengampu diisi
- [x] ⛔ Laporan disetujui Ilham (30 Desember 2026)

### Tahap 10. Presentasi
- [x] PPT dibuat di `presentasi/presentasi_uas_statistika.pptx` (12 slide)
- [x] Catatan bicara dan 19 latihan tanya jawab ditulis (`presentasi/catatan_bicara.md`, juga di Notes setiap slide)
- [x] Semua angka dicocokkan dengan laporan
- [ ] ⛔ PPT dicek, dan Ilham serta Rio sudah berlatih

## Keputusan

Keputusan berstatus "Usulan" perlu dikonfirmasi Ilham sebelum tahap terkait dimulai.

| Tanggal | Keputusan | Alasan | Status |
|---|---|---|---|
| 2026-12-20 | Topik kurs rupiah dan sentimen pengguna X | Ramai dibahas, punya data angka, cocok untuk korelasi dan regresi | Objeknya diganti pemberitaan CNBC Indonesia (lihat bawah) |
| 2026-12-20 | Cakupan sepanjang 2026 | Permintaan Ilham, lebih lengkap dari Mei–Juni | Disetujui |
| 2026-12-20 | Tiga sentimen: positif, netral, negatif | Permintaan Ilham | Disetujui |
| 2026-12-20 | Query tanpa `lang:id` dan `-filter:links` | Query lama menghasilkan nol, query sederhana berhasil | Diganti sebagian: `-filter:links` kini dipakai, `lang:id` tetap tidak |
| 2026-12-20 | Unit mingguan, 5 Januari–20 Desember, n = 50 | Persentase lebih stabil daripada harian | Usulan |
| 2026-12-20 | Skor sentimen = % positif − % negatif | Tiga persentase saling bergantung | Usulan |
| 2026-12-20 | 400 tweet dilabeli manual, 250 pengembangan dan 150 uji | Kinerja model perlu dibandingkan dengan penilaian manusia | 400 judul berita dan pembagian 250/150 disetujui |
| 2026-12-20 | Notebook analisis dibuat terpisah, notebook dosen tidak diubah | Notebook dosen tetap menjadi referensi sesuai `CLAUDE.md` bagian 8 | Usulan |
| 2026-12-20 | Uji statistik di notebook baru berjalan jika minimal 30 minggu lengkap | Mencegah kesimpulan dari data uji coba. Angka 30 adalah batas kerja | Usulan |
| 2026-12-20 | Kurs memakai JISDOR | Kurs referensi resmi Bank Indonesia | Disetujui, datanya diunduh Ilham |
| 2026-12-20 | Akun media besar dikecualikan di query dengan `-from:`, daftarnya sama untuk semua tanggal | Pada 14 Januari sekitar 36 dari 40 tweet berasal dari media, jadi target 20 tweet pengguna per hari tidak tercapai. Kata kunci tidak berubah. Belum diuji di X | Ditolak, diganti `-filter:links` |
| 2026-12-20 | Tweet di luar tanggal pencarian dibuang berdasarkan `created_at` | 16 dari 40 tweet hasil pencarian 14 Januari ternyata bertanggal 15 Januari UTC | Disetujui |
| 2026-12-20 | Query menjadi `rupiah (dolar OR dollar) -filter:links since_time:<awal> until_time:<akhir>` | Ejaan "dollar" ikut terjaring. `-filter:links` mengurangi akun media: 14 Januari dari sekitar 36 dari 40 menjadi 9 dari 15. Risikonya, tweet pengguna yang bertautan ikut hilang | Diganti, lihat baris berikutnya |
| 2026-12-20 | Satu hari = 00.00 WIB sampai sebelum 00.00 WIB berikutnya, ditulis dalam detik Unix | `since:` dan `until:` meloloskan tweet hari lain. Dengan detik Unix, 0 dari 66 tweet berada di luar tanggal. Hari WIB juga cocok dengan tanggal kurs | Disetujui |
| 2026-12-20 | Kata kunci diperluas menjadi `(rupiah OR kurs) (dolar OR dollar OR usd) -filter:links` | Hari sepi hanya menghasilkan 3–4 tweet pengguna sesuai topik | Disetujui dan sudah diuji |
| 2026-12-20 | Kata "kurs" dibuang lagi, "usd" dipertahankan | "Kurs" juga dipakai dalam bahasa Polandia, Jerman, dan Turki: 29 dari 100 tweet minggu Januari berbahasa asing. Tanpa "kurs", 35 dari 100 tweet tersaring dan hanya 2 dari 27 tweet pengguna sesuai topik yang hilang. Sebaliknya, 11 dari 27 hanya terjaring lewat "usd" | Tidak berlaku lagi, crawling X dihentikan |
| 2026-12-20 | Crawling bertahap: 1 pencarian per minggu. Jika limit tercapai, minggu itu dipecah per hari | Menghemat jumlah pencarian. Jika disetujui, Sabtu dan Minggu ikut terambil, jadi `CLAUDE.md` bagian 3 perlu diubah | Tidak berlaku lagi, crawling X dihentikan |
| 2026-12-20 | Batas minimal tweet per minggu ditetapkan setelah uji per minggu, sebelum sentimen dihitung | Supaya batasnya tidak dipilih berdasarkan hasil. Belum bisa ditetapkan, karena minggu September tidak lengkap | Usulan, berlaku juga untuk sumber pengganti |
| 2026-12-20 | `PANDUAN_LABEL.md` menjadi acuan label, dan kamus sentimen menjadi model pembanding keempat | Permintaan Ilham. Arah kurs berlabel netral supaya sentimen tidak mengulang variabel X | Disetujui |
| 2026-12-20 | Jalur Tweet Harvest dihentikan | Akun dikunci. Sesuai instruksi Ilham: jika akun dibatasi, berhenti dan siapkan rencana API | Disetujui |
| 2026-12-20 | Tweet diambil lewat API resmi X | Lihat `docs/riwayat-sumber-data.md`. Perkiraan maksimal $35 untuk 7.000 tweet | Ditolak, berbayar |
| 2026-12-20 | Crawling X dihentikan permanen, tanpa API berbayar dan tanpa berganti akun. Skrip dan hasilnya disimpan sebagai dokumentasi | Keputusan Ilham setelah akun dikunci | Disetujui. Skrip dan hasilnya kemudian dihapus (lihat bawah) |
| 2026-12-20 | Sumber data diganti komentar YouTube lewat YouTube Data API v3 | Gratis, resmi, dan bisa mengambil komentar sejak Januari. Judul dan `CLAUDE.md` ikut berubah jika diizinkan | Ditahan karena aturan YouTube, lihat baris di bawah |
| 2026-12-20 | Minggu ditentukan dari tanggal komentar (WIB), maksimal 30 komentar per video dan 100 per minggu, kata kunci "rupiah dolar" | Komentar bisa ditulis lama setelah video terbit. Batas per video mencegah satu video menguasai satu minggu | Ditahan bersama jalur YouTube |
| 2026-12-20 | Video yang terbit 7 hari sebelumnya ikut dicari, maksimal 25 video per minggu, dan komentar diambil acak (`random_state=42`) | Supaya hari Senin tidak hanya berisi komentar video baru, dan komentar tidak menumpuk di akhir minggu | Ditahan bersama jalur YouTube |
| 2026-12-20 | Mendaftar ke YouTube Researcher Program sebelum pengambilan data penuh | Aturan biasa melarang metrik turunan dan membatasi penyimpanan 30 hari. Program itu mengizinkan metrik turunan dan menerima mahasiswa | Ditahan bersama jalur YouTube |
| 2026-12-20 | Kamus: 14 varian "dolar as" dan "dollar as" ditambah, 26 istilah "kejatuhan kurs bernada keras" berbobot 0, dan `penguat` tidak mengubah skor | Arah kurs tidak boleh terhitung sebagai sentimen. Perubahan dibuat sebelum ada data berlabel | Disetujui, bobot 0 diganti (lihat bawah) |
| 2026-12-20 | Dua contoh panduan yang berasal dari data uji coba dikeluarkan dari 400 sampel | Jawabannya sudah tertulis di panduan | Disetujui |
| 2026-12-20 | Jalur YouTube ditahan, skripnya menjadi dokumentasi | Aturan YouTube melarang metrik turunan dan agregasi lintas channel, serta membatasi penyimpanan 30 hari | Disetujui. Skripnya kemudian dihapus (lihat bawah) |
| 2026-12-20 | "Rupiah ambruk" tanpa penilaian lain berlabel netral, dan "ambruk" dihapus dari contoh istilah negatif | Sesuai kamus: kata itu hanya menyatakan arah kurs | Diganti untuk judul berita (lihat bawah) |
| 2026-12-20 | Sumber data diganti judul berita berbahasa Indonesia dari GDELT DOC 2.0 API. Judul penelitian belum diubah | Gratis, boleh untuk akademik, cukup dengan sitasi. Objeknya berubah menjadi nada pemberitaan media | Usulan |
| 2026-12-20 | GDELT diteruskan hanya jika minimal 30% dari 100 judul acak yang dilabeli Ilham tidak netral | Judul berita cenderung hanya menyebut arah kurs. Dicatat pukul 19.21 WIB, sebelum ada data GDELT yang diambil | GDELT dihentikan, jadi tidak terpakai |
| 2026-12-20 | GDELT dihentikan dan tidak diulang | Permintaan pertama ditolak dua kali karena batas permintaan | Disetujui |
| 2026-12-20 | Sumber baru diuji: judul berita CNBC Indonesia dari `/tag/rupiah`, dengan `requests` dan BeautifulSoup. Hanya judul, tanggal, kategori, dan URL. Judul penelitian belum diubah | `robots.txt` mengizinkan semua halaman untuk program umum, dan disclaimer tidak melarang scraping. Disclaimer hanya mengizinkan pemakaian pribadi nonkomersial, jadi datanya tidak disebarkan | Disetujui, lalu dipakai sebagai sumber utama |
| 2026-12-20 | Definisi label untuk berita: arah kurs dengan kata biasa = netral, kata keras atau dramatis = negatif, kata yang mengapresiasi = positif. "Rupiah ambruk" = negatif | Judul berita hampir tidak memuat keluhan pribadi, jadi nadanya terlihat dari pilihan kata redaksi. Dicatat pukul 19.32 WIB, sebelum halaman berita dibuka | Disetujui |
| 2026-12-20 | Bobot 26 istilah "kejatuhan kurs bernada keras" dikembalikan ke -2. "Dolar anjlok" dan sejenisnya tetap 0 | Mengikuti definisi label untuk berita. Risikonya, kata keras lebih sering muncul saat kurs turun tajam, jadi sebagian sentimen tetap terkait langsung dengan variabel X. Ini wajib ditulis di keterbatasan | Disetujui |
| 2026-12-20 | GDELT diteruskan hanya jika tiap minggu uji punya minimal 60 judul unik sesuai topik | Sama dengan batas di `CLAUDE.md` bagian 7 | GDELT dihentikan, jadi tidak terpakai |
| 2026-12-20 | Batas minimal judul CNBC per minggu ditetapkan setelah pengambilan penuh, sebelum sentimen dihitung. Syarat 30% tidak netral juga dipakai | Perkiraan 34–37 judul per minggu tidak mencapai 60. Batasnya tidak boleh dipilih setelah melihat sentimen | Batasnya diganti baris berikut. Syarat 30% masih Usulan |
| 2026-12-20 | Sumber dan judul **dikunci**: "Analisis Hubungan Perubahan Kurs Rupiah terhadap Dolar AS dengan Sentimen Pemberitaan CNBC Indonesia Sepanjang Tahun 2026" | Dosen menyetujui perubahan objek (disampaikan Ilham) | Disetujui, dikunci |
| 2026-12-20 | Batas minimal 20 judul sesuai topik per minggu, dan semua judul sesuai topik dipakai | Uji coba memperkirakan 34–37 judul per minggu, jadi batas 60 untuk tweet tidak cocok. Dicatat pukul 19.42 WIB, sebelum data penuh diambil dan sebelum sentimen dihitung | Disetujui |
| 2026-12-20 | Sesuai topik = membahas rupiah, atau dolar AS terhadap rupiah. Judul yang hanya tentang IHSG dibuang | Permintaan Ilham | Disetujui |
| 2026-12-20 | Koneksi yang ditutup server diperlakukan sebagai kemungkinan penolakan: skrip berhenti dan tidak mengulang otomatis | Ilham meminta berhenti jika ditolak, dan pemutusan dari server bisa berarti pembatasan | Mengikuti aturan Ilham |
| 2026-12-20 | Dua judul halaman uji yang maknanya sudah dibahas tidak boleh masuk 400 sampel label | Jawabannya sudah tertulis di catatan proyek | Usulan |
| 2026-12-20 | **Aturan cadangan jika data berita tidak sampai Januari:** (a) jika terkumpul minimal 30 minggu lengkap, pakai periode itu dan sesuaikan judulnya. (b) Jika kurang dari 30 minggu, analisis harian pada periode yang tersedia | Permintaan Ilham. Dicatat pukul 20.04 WIB, sebelum pengambilan dilanjutkan dan sebelum sentimen dihitung, supaya periodenya tidak dipilih berdasarkan hasil | Disetujui |
| 2026-12-20 | Aturan topik diperjelas: yang dipakai adalah rupiah terhadap dolar AS, atau kondisi rupiah secara umum. Judul yang hanya membahas rupiah terhadap mata uang lain, misalnya SGD, dibuang | Variabel X memakai kurs dolar AS. Dicatat pukul 20.04 WIB | Disetujui |
| 2026-12-20 | Pengambilan dilanjutkan dari halaman 24: jeda acak 30–45 detik, istirahat 10 menit setiap 50 halaman. Koneksi ditutup: tunggu 5 menit, coba sekali lagi, berhenti jika gagal. Ditutup 3 kali dalam satu malam: berhenti walaupun percobaan ulangnya berhasil. 403, 429, atau verifikasi: langsung berhenti | Syarat dari Ilham, supaya lebih ringan bagi situs | Disetujui |
| 2026-12-20 | Aturan topik dilengkapi setelah membaca judul yang sudah terkumpul: (1) dolar AS dengan angka Rp berapa pun tetap dipakai, misalnya "Dolar Bisa Tembus Rp21.000". (2) Judul tentang uang fisik dibuang. (3) Dua judul rupiah-dolar Singapura dibuang lewat daftar manual di `src/02_cleaning.py` | Menerapkan aturan topik Ilham. Dibuat dari isi topiknya saja, sebelum sentimen dihitung | Disetujui |
| 2026-12-20 | Crawling paling lambat selesai 22 Desember 2026. Setelah itu dipakai data yang ada, sesuai aturan cadangan | Tenggat UAS sekitar 3 Januari 2027 | Disetujui |
| 2026-12-20 | 70 file sisa jalur X, YouTube, dan GDELT dihapus, 48 di antaranya permanen karena hanya ada di laptop | Tidak dipakai lagi, dan sebagian memuat tweet serta username. Skrip dan rencananya masih ada di git, commit `7746286` | Disetujui, sudah dikerjakan |
| 2026-12-20 | Judul berlabel "buang" dikeluarkan dan jumlahnya dilaporkan. Data uji hanya dipakai sekali, untuk model terpilih | Permintaan Ilham. Skrip menolak `--uji` kedua dan pemilihan model ulang setelah data uji dipakai | Disetujui |
| 2026-12-20 | Jika ada judul "buang", sisanya dibagi dengan perbandingan 250 : 150. Contoh: 360 judul menjadi 225 dan 135 | Perbandingan tetap sama tanpa melabeli judul tambahan | Disetujui |
| 2026-12-20 | Semua judul diberi sentimen oleh model terpilih, termasuk yang sudah dilabeli manual. Model dilatih hanya dengan data pengembangan, sama seperti saat diuji | Semua judul diukur dengan cara yang sama, dan kinerja yang dilaporkan memang milik model itu | Disetujui |
| 2026-12-20 | Angka kurs di judul disamarkan sebelum dipelajari Naive Bayes dan SVM | Level kurs menunjukkan waktu dan terkait dengan X. Model harus menilai kata, bukan menebak dari angkanya | Disetujui |
| 2026-12-20 | Uji statistik dua langkah: `--periksa`, lalu `--uji` dengan keputusan pola linear dan pencilan. Keputusannya dicatat dan tidak bisa diganti | Metode dipilih sebelum nilai p hubungannya terlihat | Disetujui |
| 2026-12-20 | Korelasi pelengkap memakai Pearson hanya jika metode utamanya Pearson dan persentase itu juga mendekati normal. Selain itu Spearman | Aturan yang sama dengan analisis utama | Disetujui |
| 2026-12-20 | Kamus tidak ditambah istilah lagi sebelum model dibandingkan | Jika istilahnya ditambah dari 250 data pengembangan, nilai kamus pada data yang sama menjadi terlalu tinggi | Disetujui |
| 2026-12-20 | Model siap pakai: `w11wo/indonesian-roberta-base-sentiment-classifier`, cadangan `taufiqdp/indonesian-sentiment`. Keduanya berlisensi MIT dengan label positif, netral, dan negatif | Nama, label, dan lisensi dicek di Hugging Face. Pembuat model pertama melaporkan macro-F1, ukuran yang sama dengan proyek ini | Disetujui, terpasang pada revisi `ac452dc` |
| 2026-12-21 | Model siap pakai membaca judul apa adanya, tanpa angka disamarkan. Dimuat dari komputer ini saja, pada revisi yang dipatok | Model ini tidak belajar dari data kita, jadi angka kurs tidak bisa bocor. Revisi dipatok supaya hasilnya tidak berubah jika pembuatnya memperbarui model | Disetujui |
| 2026-12-21 | Analisis harian cadangan: satu baris = satu hari kerja. X = perubahan JISDOR dari hari kerja sebelumnya, dikosongkan dan diberi tanda jika salah satunya tanpa kurs. Judul Sabtu dan Minggu tidak dipakai, jumlahnya dilaporkan | Sama dengan aturan mingguan: kurs tidak diisi perkiraan. Dicatat sebelum sentimen dihitung | Disetujui |
| 2026-12-21 | Analisis harian: hari dengan kurang dari 4 judul diberi tanda (20 judul ÷ 5 hari kerja). Tanggal pertama data tidak dipakai secara bawaan, karena halaman terakhir yang diambil biasanya hanya memuat sebagian hari itu. Minimal 30 hari lengkap | Turunan dari aturan mingguan. Dicatat sebelum sentimen dihitung | Disetujui |
| 2026-12-21 | Analisis harian memakai kode uji statistik yang sama (`06_statistik.py --harian`). Hasilnya di `hasil/tabel/harian/`, dengan keputusan metode yang dikunci terpisah | Aturan pemilihan metode, HAC, dan uji kepekaan dijamin sama. Hasil mingguan tidak tertimpa | Disetujui |
| 2026-12-21 | **Analisis mingguan adalah analisis utama.** Analisis harian HANYA dijalankan jika data mingguan kurang dari 30 minggu lengkap. Jika mingguan cukup, harian tidak dijalankan dan tidak dilaporkan | Permintaan Ilham, dicatat sebelum ada data yang dianalisis. Ditegakkan oleh skrip: `05_harian.py` dan `06_statistik.py --harian` menolak berjalan jika `data_mingguan.csv` sudah mencapai 30 minggu lengkap | Disetujui |
| 2026-12-21 | Keterbatasan ditambah: JISDOR dihitung dari transaksi 09.00–15.00 WIB dan terbit pukul 15.15 WIB, sehingga berita pagi bisa membahas pergerakan hari sebelumnya | Permintaan Ilham. Jamnya dicek di halaman informasi kurs bi.go.id | Disetujui |
| 2026-12-21 | Crawling dilanjutkan dari halaman 73, maksimal 80 halaman (sampai 152). Jeda acak 60–90 detik, istirahat 15 menit setiap 25 halaman, ringkasan ke log setiap 25 halaman. Koneksi ditutup: tunggu 10 menit, coba sekali lagi, berhenti total jika gagal. Ditutup 2 kali dalam sesi: berhenti walaupun percobaan ulangnya berhasil. 403, 429, atau verifikasi: langsung berhenti. Halaman terbaru baru diambil ulang di sesi terakhir | Syarat dari Ilham, lebih ringan bagi situs daripada aturan 20 Desember. Sesi = satu kali skrip dijalankan, jadi kejadian semalam tidak ikut dihitung | Disetujui |
| 2026-12-21 | **Aturan jika crawling berhenti di tengah:** periode analisis dimulai dari minggu lengkap paling awal sampai minggu 50, dan judul disesuaikan dengan periodenya | Permintaan Ilham. Dicatat pukul 13.56 WIB, sebelum crawling dari halaman 153 dimulai dan sebelum sentimen dihitung, supaya periodenya tidak dipilih berdasarkan hasil. Memperjelas aturan cadangan (a) | Disetujui |
| 2026-12-21 | Sesi crawling terakhir: dari halaman 153, maksimal 90 halaman (sampai 242), syarat sama dengan sesi pagi. Berhenti lebih awal jika seluruh isi satu halaman lebih lama dari 5 Januari 2026. Setelah itu halaman terbaru diambil ulang mulai halaman 1, maksimal 5 halaman, sampai bersambung dengan data yang sudah ada (ada URL yang sama). URL ganda dan berita setelah 20 Desember dibuang saat cleaning | Permintaan Ilham. Batas 22 Desember untuk crawling, jadi pengambilan ulang dikerjakan di sesi ini walaupun memakai batas halaman | Disetujui |
| 2026-12-21 | **Aturan judul ganda diubah:** judul dianggap ganda hanya jika teksnya sama persis (setelah awalan "Video:" dihapus, huruf besar-kecil dibedakan) DAN terbit di hari yang sama. Yang terbit lebih dulu dipertahankan | Permintaan Ilham. Judul yang sama tetapi terbit berbulan-bulan kemudian adalah berita lain dengan judul berulang. Dicatat pukul 16.40 WIB, sebelum sentimen dihitung dan sebelum cleaning dijalankan ulang. Pada data asli, membedakan huruf besar-kecil tidak mengubah hasil (1 judul ganda pada kedua cara) | Disetujui |
| 2026-12-29 | Syarat 30% judul tidak netral bukan syarat berhenti. Proporsi judul tidak netral dilaporkan sebagai hasil dan dibahas di keterbatasan | Sumber sudah dikunci dan disetujui dosen, dan tenggat tinggal beberapa hari. Saran Claude, dijawab Ilham "gasss kamu kerjakan". Dicatat pukul 12.34 WIB, sebelum ada label yang dibuat | Disetujui |
| 2026-12-29 | Peninjauan `judul_dibuang.csv` dikerjakan Claude atas permintaan Ilham, dan data bersih disetujui Ilham ("tinjau judul_dibuang, setujui"). Patokan: judul tetap dipakai hanya jika tegas membahas nilai rupiah terhadap dolar AS, termasuk harga dolar AS di money changer dan "dolar mahal" bagi warga RI. 5 judul dikembalikan lewat `KEPUTUSAN_MANUAL`: 728770, 732803, 738935, 739785, 749158. Judul "dolar ngamuk" tanpa kaitan tegas dengan rupiah tetap dibuang | Semua 568 judul yang dibuang dibaca. IHSG (171) dan uang fisik (3) semuanya benar dibuang | Disetujui |
| 2026-12-29 | **Pelabelan 400 judul dikerjakan Claude Code, bukan Ilham**, atas permintaan Ilham ("tolong kamu labeli semuanyaa"). Ini mengganti aturan `CLAUDE.md` bagian 6. Claude hanya membaca nomor dan judul di lembar label, memakai `PANDUAN_LABEL.md`, tanpa membuka `kunci_label.csv`. **Lembar pelabel kedua (100 judul) tetap diisi manusia**, sebaiknya Ilham sendiri, jadi Cohen's kappa mengukur kesepakatan Claude dengan manusia. Wajib ditulis apa adanya di laporan bagian Metode | Jika Claude juga mengisi lembar kedua, kappa hanya membandingkan Claude dengan dirinya sendiri dan menjadi data yang dikarang. Dicatat pukul 12.34 WIB, sebelum pelabelan | Disetujui |
| 2026-12-29 | **Kappa dihitung dari 100 judul yang dilabeli Rio Darmawanto** (sampel acak 21 Desember, 2 judul per minggu). 45 judul memakai label Claude yang sudah ada di 400 sampel. 55 judul lain dilabeli agen Claude baru yang hanya menerima nomor, judul, dan `PANDUAN_LABEL.md`, tanpa label Rio. Kappa utama memakai 100 judul, kappa 45 judul dilaporkan sebagai pembanding. 55 label tambahan tidak dipakai untuk memilih atau menguji model | Rio mengerjakan lembar yang tertimpa versi lama. Ilham memilih cara ini (pilihan A) dan mengonfirmasi bahwa nomor Rio adalah urutan baris `label_pelabel2.xlsx`. Dicatat pukul 22.41, sebelum kappa dihitung | Disetujui |
| 2026-12-30 | **Kamus dilengkapi 41 istilah dari 248 judul pengembangan**, lalu model dibandingkan ulang dan diuji satu kali. Syarat istilah: muncul di judul pengembangan, sesuai `PANDUAN_LABEL.md`, dan minimal dua pertiga judul pengembangan yang memuatnya berlabel searah. Pengecualian: "dolar as loyo" dan "dolar as terpuruk" berbobot 0, mengikuti aturan panduan bahwa jatuhnya dolar tidak diberi bobot. Istilah lama dan bobotnya tidak diubah. Kamus sudah terpilih sebelum dilengkapi, jadi pilihan modelnya tidak bergantung pada tambahan ini | Ilham memilih pilihan A dan menyetujui pengujian langsung sesudahnya. Dicatat pukul 08.15, sebelum model dibandingkan ulang dan sebelum data uji dipakai | Disetujui |
| 2026-12-30 | Model yang sudah diuji dicocokkan juga dengan label Rio (`04_sentimen.py --cek-pelabel2`), pada judul di luar data pengembangan. Hasilnya dilaporkan di samping hasil uji, tidak dipakai untuk memilih atau mengubah model | Label acuan dan kamus sama-sama disusun Claude, jadi kinerja terhadap manusia perlu diketahui. Angkanya sudah sempat dihitung tanpa skrip sebelum keputusan ini dicatat, dan skrip dibuat supaya sumbernya ada di `hasil/` | Usulan |
| 2026-12-30 | **Model kamus disetujui untuk melabeli semua judul** (1.617, kecuali 4 berlabel "buang"), lalu data mingguan dan `06_statistik.py --periksa` dijalankan. Uji korelasi dan regresi tetap menunggu Ilham menilai scatter plot | Dijawab Ilham "Setuju, lanjutkan", setelah mengetahui macro-F1 0,729 pada data uji dan 0,565 terhadap label Rio. Dicatat pukul 09.21, sebelum semua judul dilabeli | Disetujui |
| 2026-12-30 | Laporan ditulis lebih dulu dalam Markdown (`laporan/laporan.md`), sebelum uji korelasi dan regresi. Susunannya: Bab 1 Pendahuluan, Bab 2 Dasar Teori/Tinjauan Pustaka, Bab 3 Metodologi/Perancangan, Bab 4 Hasil dan Pembahasan, Bab 5 Kesimpulan, Daftar Pustaka. Bab 2 menjelaskan semua model yang disebut dosen di soal: Naive Bayes, Random Forest, Logistic Regression, SVM, Decision Tree, dan XGBoost | Permintaan Ilham. Ini mengganti kerangka laporan di `CLAUDE.md` bagian 11. Hasil yang belum dihitung tetap ditulis BELUM ADA | Disetujui |
| 2026-12-30 | **Penilaian scatter plot oleh Ilham: pola kira-kira lurus (ya), ada pencilan berpengaruh (ya).** Jadi korelasi utamanya Spearman, dan Pearson menjadi pembanding | Tiga minggu melewati batas Cook's distance 4/n = 0,08: minggu 33 (0,279), 20 (0,126), dan 32 (0,092). Penilaian ini disarankan Claude dan dipilih Ilham. Dicatat pukul 09.40, sebelum nilai korelasi dan nilai p dihitung | Disetujui, dikunci |

### Pilihan pembagian jam (tidak berlaku lagi, crawling X dihentikan dan filenya dihapus)

| Pilihan | Cara | Jumlah pencarian | Kelebihan | Kekurangan |
|---|---|---|---|---|
| A | 1 pencarian per hari, seperti rencana awal | 250 | Paling sederhana | Pada hari ramai, tweet menumpuk di malam hari WIB |
| B | 1 pencarian per hari, jendela jam bergilir menurut hari. Contoh: Senin pagi, Selasa siang, Rabu sore, Kamis malam, Jumat pagi. Polanya sama setiap minggu | 250 | Satu minggu mencakup beberapa waktu tanpa menambah pencarian | Pengaruh hari dan jam tercampur. Jika satu hari gagal, satu jendela hilang dari minggu itu |
| C | 2 jendela per hari | 500 | Setiap hari punya dua waktu berbeda | Pencarian dua kali lipat, risiko rate limit lebih besar |

- Yang dibandingkan: rentang jam, jumlah tweet bersih, dan durasi per pencarian (kolom `durasi_detik` di `log_crawling.csv`).
- Hasil uji coba A dengan query baru: 14 Januari 16,8 jam, 9 September 19,3 jam, dan 4 Juni 5,7 jam (18.06–23.48 WIB). Jadi penumpukan jam hanya terjadi pada hari ramai. Pada dua hari sepi, limit 40 tidak tercapai, sehingga membagi jam atau menaikkan limit tidak menambah tweet.
- Uji coba A (3 pencarian) belum cukup untuk menilai B dan C. Jika A terbukti menumpuk, diperlukan pencarian tambahan dengan `since_time:` dan `until_time:` pada tanggal yang sama. Skrip belum mendukungnya, dan pelaksanaannya menunggu izin Ilham.

## Log kerja

Entri lama menyebut file jalur X, YouTube, dan GDELT yang sudah dihapus pada 20 Desember 2026. Skrip dan rencananya masih bisa dilihat di git, commit `7746286`.

Entri terbaru di atas. Salin format ini:

```
### YYYY-MM-DD, Tahap X
- Dikerjakan:
- File dibuat atau diubah:
- Hasil cek:
- Masalah:
- Berikutnya:
```

### 2026-12-30, Tahap 9 dan 10 (laporan disetujui, PPT, dan catatan bicara)
- Dikerjakan: sampul laporan dilengkapi (Universitas Esa Unggul, Ir. Nixon Erzed, M.T.), lalu PPT 12 slide dan catatan bicara dibuat setelah Ilham menyetujui laporan.
- File dibuat atau diubah: `presentasi/presentasi_uas_statistika.pptx`, `presentasi/catatan_bicara.md`, `laporan/laporan.md`, `README.md`, `PROGRES.md`.
- Isi PPT: kerangka 11 slide di `CLAUDE.md`, ditambah satu slide karena cara menilai sentimen dan perbandingan algoritma dipisah. Grafiknya grafik asli PowerPoint, jadi bisa diedit. Warna dan tampilannya berbeda dari grafik di laporan, tetapi datanya sama.
- Hasil cek: angka di slide dan catatan bicara dicocokkan dengan laporan dan `HASIL.md`. Data di 6 grafik sama dengan file hasil. Garis regresi dihitung PowerPoint dari 50 titik yang sama. Semua slide dilihat lewat PowerPoint.
- Masalah: PPT memuat NIM, sama seperti laporan, jadi jangan di-push ke repo publik. Pembuat PPT hanya ada di folder sementara, sehingga perubahan berikutnya dilakukan langsung di PowerPoint.
- Berikutnya: ⛔ Ilham dan Rio mengecek PPT dan berlatih.

### 2026-12-30, Tahap 5 sampai 9 (sentimen semua judul, uji statistik, grafik, dan draf laporan)
- Dikerjakan: `--labeli` setelah model disetujui Ilham, data mingguan, `06_statistik.py --periksa`, penilaian scatter plot oleh Ilham, `--uji`, 3 grafik terakhir, `HASIL.md`, dan draf laporan. Lebih dari satu tahap dikerjakan sekaligus karena Ilham meminta laporan yang lengkap.
- File dibuat atau diubah: `data/bersih/judul_sentimen.csv`, `data/bersih/data_mingguan.csv`, 8 file di `hasil/tabel/` (deskriptif, uji_normalitas, minggu_berpengaruh, keputusan_metode, korelasi, regresi, korelasi_pelengkap, uji_kepekaan), 3 grafik di `hasil/grafik/`, `laporan/laporan.md`, `HASIL.md`, `README.md`, `CLAUDE.md`, `PROGRES.md`. Kode dan tes tidak diubah.
- Hasil: Spearman −0,536 (p < 0,001), H₀ ditolak. Regresi Y = −15,51 − 14,56X, R² 0,318. Kesimpulannya sama pada tiga uji kepekaan. Angka lengkap di `HASIL.md`.
- Hasil cek: 143 tes lulus. Kamus tidak berubah sejak pengujian (SHA256 sama). X, Y, korelasi, dan regresi dihitung ulang terpisah, dan hasilnya sama. Angka hasil di laporan dan `HASIL.md` dicocokkan dengan CSV lewat skrip, dan semuanya cocok. Gambar, tabel, tautan, dan daftar pustaka juga dicek.
- Referensi: DOI dicek di Crossref atau DataCite. Halaman akhir Landis, Breusch, Newey, dan Spearman (1904) tidak tampil di Crossref, jadi berasal dari pengetahuan umum Claude dan sebaiknya dicek sekali lagi.
- Masalah: nama universitas dan dosen pengampu di sampul masih kosong. Laporan memuat NIM, sedangkan repo ini publik, jadi Ilham perlu memutuskan sebelum laporan di-push.
- Berikutnya: ⛔ Ilham membaca laporan dan menyetujuinya, lalu PPT.

### 2026-12-30, Tahap 5 (kamus dilengkapi, model diuji satu kali, HASIL.md diperbarui)
- Dikerjakan: kamus dilengkapi 41 istilah dari 248 judul pengembangan (541 menjadi 582), empat model dibandingkan ulang, lalu `--uji` dijalankan satu kali pukul 08.17. Model juga dicocokkan dengan label Rio. `HASIL.md` diisi dari semua yang sudah selesai. Sentimen semua judul dan korelasi belum dihitung. Tidak ada pengambilan data.
- File diubah: `data/kamus/kamus_sentimen.csv`, `src/04_sentimen.py` (perintah `--cek-pelabel2`), `src/07_visualisasi.py` (confusion matrix kini menyebut label acuan buatan AI, bukan "label manual"), `tests/test_sentimen.py`, `tests/test_visualisasi.py` (masing-masing 1 tes baru), `hasil/tabel/model_pengembangan.csv`, `HASIL.md`, `README.md`, `PROGRES.md`. Dibuat: `model_uji.csv`, `confusion_matrix.csv`, `model_vs_pelabel2.csv` di `hasil/tabel/`, dan `hasil/grafik/confusion_matrix.png`.
- Hasil cek: 143 tes lulus. Pembagian 248 dan 148 judul tidak berubah. Saat melengkapi kamus, hanya judul pengembangan yang ditampilkan. Istilah yang hanya terlihat di daftar Rio tidak ditambahkan.
- Kinerja: data pengembangan 0,848 (terlalu optimistis, karena istilahnya berasal dari judul yang sama), data uji 0,729, label Rio 0,565. Pada label Rio, hanya 4 dari 16 judul positif yang terbaca positif.
- Sidik jari kamus saat diuji (SHA-256): `b6cfda768ad356f76c8d16217ac7b3362b81687c66fea3be729983ed0f1a91db`. Jika sidik jarinya berubah, kinerja yang dilaporkan bukan lagi milik kamus itu.
- Masalah: batas 0,60 dibuat untuk label acuan, dan model memenuhinya. Terhadap label manusia, model berada di bawah angka itu. Kamus tidak boleh diperbaiki lagi untuk mengejar nilai ini, karena data uji sudah dipakai dan label Rio sudah dilihat.
- Berikutnya: ⛔ Ilham menyetujui model, lalu `--labeli`, `05_mingguan.py`, dan `06_statistik.py --periksa`.

### 2026-12-29, Tahap 5 (pemulihan, kappa, perbandingan model)
- Dikerjakan: Ilham menutup semua tab dan mengonfirmasi Rio bekerja menurut urutan baris. Kedua lembar dipulihkan pukul 22.41. Aturan kappa dicatat di tabel Keputusan sebelum dihitung. 55 judul Rio di luar 400 sampel dilabeli agen Claude terpisah (netral 27, negatif 16, positif 10, buang 2, ragu 15). Lalu `--kappa` dan `--bandingkan` dijalankan. Data uji belum dipakai.
- File diubah: `src/04_sentimen.py` (`--kappa` membaca `label_tambahan_ai.xlsx` jika ada, dan melaporkan judul dari sampel 400 secara terpisah), `tests/test_sentimen.py` (2 tes baru), `HASIL.md`, `README.md`, `CLAUDE.md`, `PROGRES.md`. Dibuat: `kappa.csv`, `label_manual.csv`, `model_pengembangan.csv`. Tidak masuk git: `label_ilham.xlsx`, `label_pelabel2.xlsx` (label Rio disalin tanpa diubah), `label_tambahan_ai.xlsx`, `pembagian_label.csv`, `data/bersih/cadangan/`.
- Hasil cek: 141 tes lulus. Kappa 0,675 (80 dari 100 sama), 0,711 tanpa judul "buang" (97 judul), 0,704 hanya judul dari sampel 400 (45 judul). Tidak ada label yang berlawanan langsung (positif lawan negatif). Tidak ada label yang diubah setelah kappa terlihat.
- Independensi: agen hanya membuka panduan dan daftar 55 judul, dan tidak melihat label Rio. Konteks proyek (`CLAUDE.md`, nama Rio) masuk otomatis. Agen ini Opus 5.6, sedangkan 400 label dibuat model Claude sebelumnya.
- Masalah: kamus dan label utama sama-sama disusun Claude, jadi macro-F1 kamus bisa terlalu optimistis. Terhadap label Rio, kamus cocok pada 65 dari 100 judul (hitungan pemeriksaan, bukan keluaran skrip di `hasil/`). Data pengembangan 248 dan uji 148 judul, karena 4 judul "buang" dikeluarkan.
- Berikutnya: ⛔ Ilham memutuskan model sebelum `--uji`.

### 2026-12-29, Tahap 5 (pemeriksaan label pelabel kedua)
- Dikerjakan: `label_pelabel2_rio.xlsx` diperiksa. Pelabel kedua adalah Rio Darmawanto, anggota kelompok 1 bersama Ilham. Kappa, sentimen, dan korelasi belum dihitung.
- Isi file: 100 baris, kolom `no`, `label`, `ragu`, tanpa kolom judul. Netral 51, negatif 28, positif 21, ragu 33. Tidak ada label kosong atau nomor ganda.
- Asal nomor: `no` berisi 1 sampai 100 berurutan, jadi nomor baris, bukan nomor di lembar. Empat kemungkinan diuji dengan kamus sentimen, tanpa memakai label Claude supaya pilihannya tidak dipengaruhi kappa. Hanya "baris ke-n di lembar lama 21 Desember" yang cocok: korelasi +0,41 (peluang acak di bawah 1/3.000). Tiga lainnya +0,05, −0,19, dan −0,10. Ini kesimpulan dari data dan perlu dikonfirmasi Rio.
- Akibatnya: dari 100 judul Rio, 45 ada di 400 judul berlabel Claude dan 55 tidak ada.
- Pemulihan lembar belum dijalankan pada `data/bersih/`, karena `label_ilham.xlsx` dan `label_pelabel2.xlsx` masih tercatat terbuka di VS Code, dan keduanya berubah lagi pukul 20.51 dan 21.54.
- File dibuat: `data/bersih/cadangan/` (label Claude, kunci 21 Desember, dan file asli Rio). Tidak masuk git.
- Catatan: Claude sudah melihat sebagian label Rio saat pemeriksaan ini, jadi sesi ini tidak boleh melabeli 55 judul sisanya.
- Berikutnya: ⛔ Ilham memilih cara menghitung kappa dan menutup kedua tab.

### 2026-12-29, Tahap 5 (lembar label tertimpa versi lama)
- Ditemukan: saat menyiapkan panduan pelabel kedua, nomor di `label_pelabel2.xlsx` dicocokkan dengan `kunci_label.csv`. Hanya 6 dari 100 judul yang cocok. Pemeriksaan lanjut: kedua lembar label di `data/bersih/` sama persis isinya dengan lembar lama yang dipindahkan pukul 12.29 (sampel 21 Desember dari 1.612 judul bersih). Judulnya 400 dari 400 sama, nomornya 400 dari 400 cocok dengan kunci lama, labelnya kosong, dan lembar "keterangan" tidak ada. Waktu ubahnya 13.14 (`label_ilham.xlsx`) dan 13.21 (`label_pelabel2.xlsx`), padahal tidak ada skrip Claude yang menulis xlsx pada jam itu. Kedua file sedang terbuka sebagai tab di VS Code Ilham, jadi penyebab paling mungkin adalah ekstensi xlsx yang menyimpan isi lama yang masih dipegangnya.
- Yang masih benar: `kunci_label.csv` (12.35) sama persis dengan sampel yang dibuat ulang `pilih_sampel()` dari 1.617 judul bersih. Label Claude tersimpan di cadangan `label_claude.csv` (scratchpad sesi). Kecocokannya dengan sampel baru sudah dicek: keempat judul berlabel buang di sampel baru semuanya rupiah terhadap mata uang lain (euro, shekel, riyal, ringgit/SGD), sedangkan nomor yang sama di sampel lama adalah judul rupiah terhadap dolar AS biasa. Judul berlabel negatif yang memuat kata keras: 37% di sampel baru, 14% di sampel lama.
- Pengaman yang sudah ada: `baca_label` menolak label yang judulnya tidak cocok dengan kunci, dan `hitung_kappa` menolak jika judul di kedua lembar berbeda. Jadi lembar basi tidak akan diam-diam menghasilkan kappa yang salah, tetapi label manusia yang diisi di lembar basi akan sia-sia.
- Disiapkan: skrip pemulihan di scratchpad. Skrip berhenti jika salah satu lembar sudah berisi label, atau jika sampel yang dibuat ulang tidak sama dengan kunci. Lembar basi dicadangkan dulu, lalu kedua lembar dibuat ulang dengan `tulis_excel()` dari `03_lembar_label.py`, label Claude ditulis ulang, dan hasilnya dibaca dengan `baca_label`. Uji pada salinan: 400 label kembali (netral 244, negatif 105, positif 47, buang 4, ragu 36), `label_pelabel2.xlsx` berisi 100 judul yang benar, kosong, dan dropdown-nya ada. Jika dijalankan kedua kali, skrip menolak. File asli belum diubah.
- Berikutnya: ⛔ Ilham menutup kedua tab di VS Code tanpa menyimpan, lalu Claude menjalankan pemulihan pada `data/bersih/`. Lembar label tidak lagi dibuka di VS Code.

### 2026-12-29, Tahap 8 (visualisasi, sebagian)
- Dikerjakan: atas permintaan Ilham ("gass buatkan 07_visualisasi.py dulu"), `src/07_visualisasi.py` dibuat dengan tes lebih dulu. Skrip membuat 8 grafik PNG 300 dpi dari file hasil skrip lain. Grafik yang datanya belum ada dilewati dengan pesan. Dijalankan pada data asli: 4 grafik dibuat (alur cleaning, judul per minggu, kurs mingguan, word cloud), 4 dilewati karena `data_mingguan.csv`, `confusion_matrix.csv`, dan `model_uji.csv` belum ada. Sentimen dan korelasi tidak dihitung. Tidak ada pengambilan data.
- File dibuat atau diubah: `src/07_visualisasi.py` (baru), `tests/test_visualisasi.py` (baru, 38 tes), `hasil/grafik/` (4 PNG), `README.md` (status Tahap 8, bagian 7.6 grafik, cara menjalankan), `HASIL.md` (kurs akhir minggu 1), `PROGRES.md`.
- Aturan grafik: angka dan label dibaca dari file. Tren kurs dan sentimen memakai dua panel bertumpuk, bukan dua sumbu y. Warna sentimen biru (positif), abu-abu (netral), merah (negatif), dicek dengan pemeriksa palet buta warna. Minggu bertanda digambar segitiga oranye dan diberi nomor. Scatter tidak menampilkan garis regresi dan nilai korelasi sebelum `06_statistik.py --uji`, supaya keputusan linear dan pencilan tidak dipengaruhi hasil uji. Word cloud memakai aturan yang sama dengan notebook (tanpa rupiah, dolar, dollar; Sastrawi), dan teksnya hanya untuk word cloud.
- Hasil cek: 139 tes lulus (101 lama, 38 baru). Keempat grafik asli dilihat satu per satu. Dua masalah tata letak ditemukan dan diperbaiki dengan tes lebih dulu: label "Buang di luar 5 Januari - 20 Desember 2026" terpotong di tepi kiri (margin kiri kini diukur dari label terpanjang), dan label Rp16.834 keluar dari area grafik kurs (label ujung kini rata kiri dan rata kanan). Ukuran tulisan kini diukur pada 300 dpi, sama dengan PNG. Angka di grafik cocok dengan `HASIL.md`: 7 minggu di bawah 20 judul, median 30,5, kurs Rp16.834 (minggu 1) dan Rp18.423 (minggu 50). Kata besar "ihsg" di word cloud dicek: 321 judul bersih memuatnya, dan semuanya juga menyebut rupiah, dolar, atau kurs, jadi sesuai kriteria. Empat grafik lain baru dicek dengan data buatan.
- Masalah: tidak ada.
- Berikutnya: ⛔ manusia mengisi `label_pelabel2.xlsx`. Setelah Tahap 5 sampai 7 selesai, `07_visualisasi.py` dijalankan ulang untuk membuat 4 grafik sisanya.

### 2026-12-29, dokumentasi (README utama)
- Dikerjakan: atas permintaan Ilham, `README.md` dibuat sebagai pintu masuk repo. Isinya: ringkasan, status tiap tahap, latar belakang, tujuan, hipotesis, data, etika, alur skrip, metode rinci, hasil sementara, keputusan penting, keterbatasan, struktur folder, cara menjalankan, integritas, istilah, dan pengungkapan penggunaan AI. Semua angka dicocokkan ulang dengan file sumbernya. Tidak ada pengambilan data, dan sentimen serta korelasi tidak dihitung.
- File dibuat atau diubah: `README.md` (baru), `HASIL.md` (bagian 1: alasan judul di luar topik, kategori judul bersih, label 400 judul sementara, hari kurs per minggu, kurs akhir minggu 50), `PROGRES.md`.
- Hasil cek: 101 tes lulus. Saat angka dicocokkan, ditemukan kategori ketujuh "Sharia" (1 judul), sehingga jumlah semua kategori tepat 1.617. Perubahan kurs minggu 50 tepat 0% dan sudah dicek ke data harian: kurs 11 dan 18 Desember sama-sama Rp18.423.
- Masalah: menjelang sesi ini `label_ilham.xlsx` sempat terbuka di editor Ilham. Jika label Claude sudah terlihat, Ilham tidak lagi independen sebagai pelabel kedua. Pilihannya, teman yang belum melihat label mengisi `label_pelabel2.xlsx`, atau hal ini ditulis apa adanya di keterbatasan.
- Berikutnya: ⛔ manusia mengisi `label_pelabel2.xlsx` tanpa melihat `label_ilham.xlsx`.

### 2026-12-29, Tahap 4 dan 5 (peninjauan judul dibuang, data bersih disetujui, 400 judul dilabeli Claude)
- Dikerjakan: atas permintaan Ilham ("tolong kamu labeli semuanyaa", "tinjau judul_dibuang setujui"), Claude meninjau `judul_dibuang.csv` dan melabeli 400 judul. Tiga keputusan dicatat pukul 12.34, sebelum ada label yang dibuat. Cleaning dijalankan ulang, lembar label dibuat ulang, lalu dilabeli. Sentimen dan korelasi tidak dihitung. Tidak ada pengambilan data.
- File diubah: `src/02_cleaning.py` (5 judul di `KEPUTUSAN_MANUAL`), `tests/test_cleaning_label.py`, `CLAUDE.md` (bagian 6), `PROGRES.md`, `HASIL.md` (bagian 1), `hasil/tabel/alur_cleaning.csv`, `hasil/tabel/judul_per_minggu.csv`. Dibuat ulang, tidak masuk git: `judul_bersih.csv`, `judul_dibuang.csv`, `label_ilham.xlsx` (sudah berlabel, ditambah lembar "keterangan"), `label_pelabel2.xlsx` (kosong), `kunci_label.csv`.
- Peninjauan: semua 568 judul yang dibuang dibaca. Penyaringan otomatis sudah tepat untuk IHSG (171), uang fisik (3), dan hampir semua judul lain. 5 judul dikembalikan karena tegas membahas nilai rupiah terhadap dolar AS: 3 judul harga dolar AS di money changer, 1 judul "dolar mahal" bagi warga RI, dan 1 judul arah rupiah dibanding won dkk. Judul "dolar ngamuk" tanpa kaitan tegas dengan rupiah, dan judul "mata uang Asia" yang tidak menyebut rupiah, tetap dibuang.
- Cleaning: judul bersih 1.612 menjadi 1.617. Minggu 16, 18, 21, 22, dan 27 masing-masing bertambah 1 judul. Minggu yang kurang dari 20 judul tetap 7 (1, 7, 8, 11, 12, 33, 36).
- Hasil cek: 101 tes lulus (100 lama, 1 baru). Lembar label lama dicek masih kosong sebelum diganti, lalu dipindahkan ke folder sementara di luar proyek.
- Pelabelan: Claude hanya membaca nomor dan judul dari `label_ilham.xlsx`, tanpa tanggal, kurs, prediksi model, skor kamus, atau `kunci_label.csv`. Hasil: netral 244, negatif 105, positif 47, buang 4. 36 ditandai ragu. Judul tidak netral 152 dari 396 (38,4%, tanpa yang dibuang). Label terbaca oleh `04_sentimen.py` (fungsi `baca_label`, tanpa menghitung sentimen): 400 baris cocok dengan kunci.
- Patokan yang dipakai Claude, sebagai tafsiran `PANDUAN_LABEL.md`:
  - netral: kata biasa tentang arah kurs, termasuk tertekan, dalam tekanan, koreksi, loyo, lesu, tembus, dan naik tajam;
  - negatif: kata keras tentang rupiah (anjlok, ambruk, ambles, terpuruk, terperosok, tak berdaya, keok, takluk, jatuh, hancur), rekor terlemah atau terburuk, biang kerok, kekhawatiran (khawatir, cemas, waspada, terancam, mengancam), dan dolar yang digambarkan dramatis (menggila, mengamuk, perkasa);
  - positif: kata yang mengapresiasi rupiah (perkasa, kokoh, bangkit, berpesta, menang), rekor penguatan, optimisme, nada menenangkan ("aman", "tak perlu panik"), dan dolar yang digambarkan terpuruk atau terkapar;
  - kata keras tentang IHSG, minyak, atau mata uang lain tidak dihitung, karena yang dinilai adalah nada terhadap rupiah;
  - buang: rupiah terhadap euro, shekel, riyal, atau ringgit dan SGD.
- Keterbatasan baru: label utama dibuat AI, bukan manusia. Claude juga menyusun kamus sentimen, jadi model kamus mungkin tampak lebih cocok dengan label ini daripada dengan label manusia. Kappa terhadap pelabel manusia menjadi pemeriksaan utamanya.
- Tidak dikerjakan: `label_pelabel2.xlsx` sengaja dibiarkan kosong. Jika Claude juga mengisinya, kappa hanya membandingkan Claude dengan dirinya sendiri.
- Berikutnya: ⛔ manusia mengisi `label_pelabel2.xlsx` tanpa melihat `label_ilham.xlsx`.

### 2026-12-21, Tahap 4 dan 5 (aturan judul ganda diubah, cleaning dan lembar label dibuat ulang)
- Dikerjakan: aturan judul ganda dicatat sebagai Disetujui pukul 16.40, sebelum cleaning dijalankan ulang dan sebelum sentimen dihitung. Judul ganda = teks sama persis (setelah awalan "Video:" dihapus) DAN terbit di hari yang sama. Cleaning resmi dijalankan ulang, lalu lembar label dibuat ulang dengan `random_state=42`. Tidak ada pengambilan data dan sentimen tidak dihitung.
- File diubah: `src/02_cleaning.py`, `tests/test_cleaning_label.py`, `CLAUDE.md` (bagian 5 langkah 4), `PROGRES.md`, `HASIL.md` (bagian 1), `hasil/tabel/alur_cleaning.csv`, `hasil/tabel/judul_per_minggu.csv`. Dibuat ulang, tidak masuk git: `judul_bersih.csv`, `judul_dibuang.csv`, `label_ilham.xlsx`, `label_pelabel2.xlsx`, `kunci_label.csv`.
- Huruf besar-kecil: "sama persis" diartikan huruf juga harus sama. Pada data asli hasilnya sama dengan jika huruf diabaikan, yaitu 1 judul ganda.
- Hasil cek: 100 tes lulus (99 lama dan 1 baru, dan 1 contoh di tes lama disesuaikan karena hanya berbeda huruf). Aturan baru dirusak dengan sengaja sebanyak 6 cara di salinan, semuanya tertangkap tes.
- Cleaning: judul ganda yang dibuang turun dari 4 menjadi 1 (terbit dua kali pada 5 Mei). Judul bersih naik dari 1.609 menjadi 1.612. Langkah lain tidak berubah.
- Perubahan judul per minggu: minggu 6 dari 19 menjadi 20 (tidak lagi diberi tanda), minggu 39 dari 45 menjadi 46, minggu 46 dari 34 menjadi 35. Minggu lain sama. Sekarang 43 minggu punya minimal 20 judul, dan 7 kurang: minggu 1 (19), 7 (12), 8 (17), 11 (17), 12 (9), 33 (15), 36 (16). Median tetap 30,5, rentang 9 sampai 93.
- Lembar label: dibuat ulang karena 3 judul berubah status. Sebelum diganti, lembar lama dicek: 0 sel label atau ragu terisi, tidak sedang dibuka di Excel, dan belum berubah sejak dibuat pukul 15.48. Lembar lama dipindahkan ke folder sementara di luar proyek, tidak dihapus. Lembar baru juga dicek: 400 judul (8 per minggu), 100 untuk pelabel kedua (2 per minggu), label kosong, kolom hanya no, judul, label, dan ragu.
- 400 judulnya berubah: 167 sama dengan sampel lama dan 233 berganti. Pelabel kedua: 13 dari 100 sama. Penyebabnya, pengacakan dengan `random_state=42` bergantung pada jumlah dan urutan baris, jadi 3 baris tambahan mengubah seluruh urutan acak. Ketiga judul yang baru masuk tidak ada yang terpilih. Sampelnya tetap acak dan bisa diulang dengan hasil yang sama.
- Berikutnya: ⛔ Ilham meninjau `judul_dibuang.csv` dan menyetujui data bersih, lalu melabeli lembar yang baru.

### 2026-12-21, Tahap 3, 4, dan 5 (crawling selesai, cleaning resmi, lembar label)
- Dikerjakan: dua keputusan dicatat sebagai Disetujui pukul 13.56, sebelum crawling: aturan jika crawling berhenti di tengah, dan aturan sesi crawling terakhir. Skrip crawling diberi pilihan `--ambil-ulang`. Crawling dijalankan pukul 13.57 sampai 15.46 WIB, lalu cleaning resmi dan lembar label. Sentimen dan korelasi tidak dihitung.
- File diubah: `src/01_crawling_cnbc.py`, `tests/test_crawling_cnbc.py`, `CLAUDE.md` (bagian 3 dan 4), `PROGRES.md`, `HASIL.md` (bagian 1). File baru: `hasil/tabel/alur_cleaning.csv`, `hasil/tabel/judul_per_minggu.csv`. Tidak masuk git: halaman 153 sampai 217 dan `halaman_001_ulang.csv` di `data/mentah/cnbc/`, serta `judul_bersih.csv`, `judul_dibuang.csv`, `label_ilham.xlsx`, `label_pelabel2.xlsx`, dan `kunci_label.csv` di `data/bersih/`.
- Perubahan skrip: pengambilan ulang dimulai dari halaman 1, paling banyak 5 halaman, dan berhenti di halaman pertama yang memuat URL yang sudah ada. Dengan `--sampai-halaman`, langkah ini hanya jalan jika ditambah `--ambil-ulang`. Jika ditolak di tengah, pengambilan ulang tidak dijalankan.
- Hasil cek: 99 tes lulus (96 lama, 3 baru, dan 1 tes lama diganti). Skrip crawling dirusak dengan sengaja sebanyak 10 cara di salinan, semuanya tertangkap tes.
- Crawling: 65 halaman (153 sampai 217) dan 1 halaman ulang, semuanya 10 judul. Halaman 217 seluruhnya lebih lama dari 5 Januari, jadi skrip berhenti sendiri. Koneksi tidak pernah ditutup, dan tidak ada 403, 429, atau verifikasi. Ringkasan log: halaman 177 (tertua 13 Maret), 202 (27 Januari), akhir 217 (30 Desember 2025).
- Ambil ulang: halaman 1 lama diambil 20 Desember 19.42. Halaman ulang memuat 7 berita baru, semuanya 21 Desember, dan 3 berita lama, jadi langsung bersambung. Tidak ada berita antara 19 Desember 08.15 dan 21 Desember 09.03.
- Cleaning resmi (`hasil/tabel/alur_cleaning.csv`):

| Langkah | Sisa | Dibuang |
|---|---|---|
| Judul mentah (217 halaman + 1 halaman ulang) | 2.180 | |
| Buang URL ganda | 2.170 | 10 |
| Buang di luar 5 Januari sampai 20 Desember 2026 | 2.152 | 18 |
| Hapus awalan "Video:" (742 judul diubah) | 2.152 | |
| Buang judul ganda | 2.148 | 4 |
| Buang di luar topik | 1.609 | 539 |

- Alasan judul di luar topik: tidak menyebut rupiah atau dolar AS 290, hanya IHSG 171, dolar AS tanpa kaitan dengan rupiah 62, hanya rupiah terhadap mata uang lain 13, uang fisik 3.
- Judul per minggu (`hasil/tabel/judul_per_minggu.csv`):

| Minggu | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | **19** | 29 | 52 | 34 | 21 | **19** | **12** | **17** | 30 | 25 | **17** | **9** | 37 | 41 | 44 | 39 | 23 |

| Minggu | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | 50 | 48 | 93 | 35 | 65 | 65 | 29 | 32 | 27 | 34 | 22 | 21 | 28 | 25 | 29 | **15** | 31 |

| Minggu | 35 | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 | 49 | 50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | 26 | **16** | 20 | 39 | 45 | 26 | 31 | 22 | 32 | 32 | 36 | 34 | 34 | 35 | 29 | 35 |

- Semua 50 minggu lengkap. 42 punya minimal 20 judul. 8 kurang: minggu 1 (19), 6 (19), 7 (12), 8 (17), 11 (17), 12 (9), 33 (15), 36 (16). Median 30,5 judul per minggu, rentang 9 sampai 93. Minggu 7, 11, dan 12 memang punya hari kurs lebih sedikit (3, 2, dan 3 hari, `data/kurs/jisdor.csv`), sesuai libur nasional dan cuti bersama yang sudah dicek di Tahap 2.
- Minggu 1 dianggap lengkap: halaman 217 hanya memuat berita sampai 3 Januari, dan berita baru paling jauh tertinggal sekitar 3 hari dari urutannya. Periode tetap 5 Januari sampai 20 Desember, jadi judul tidak berubah dan aturan cadangan tidak dipakai.
- Lembar label: 400 judul acak dari 50 minggu (8 per minggu), 100 di antaranya untuk pelabel kedua (2 per minggu). Dicek tanpa menampilkan judul: kolomnya hanya no, judul, label, dan ragu. Label masih kosong. Judul cocok dengan `judul_bersih.csv` lewat kunci. Tidak ada judul ganda, dan dua judul yang sudah dibahas tidak ikut.
- Masalah untuk ditinjau Ilham: 3 dari 4 judul ganda punya teks yang sama dengan judul yang terbit berbulan-bulan sebelumnya (misalnya 29 September sama dengan 14 Januari). Menurut aturan cleaning, yang lebih dulu terbit dipertahankan, jadi minggu 6, 39, dan 46 masing-masing kehilangan 1 judul. Karena itu minggu 39 menjadi 45, bukan 46 seperti hitungan pagi. **Minggu 6 menjadi 19 judul. Jika judul ganda hanya dihitung dalam minggu yang sama, minggu 6 menjadi 20 dan tidak lagi diberi tanda.** Yang keempat (5 Mei, minggu 18) terbit dua kali di hari yang sama, jadi memang ganda. Aturan cleaning tidak diubah tanpa keputusan Ilham. Lembar label dibuat dari data bersih saat ini, atas permintaan Ilham, sebelum judul yang dibuang ditinjau.
- Berikutnya: ⛔ Ilham meninjau judul yang dibuang dan menyetujui data bersih, lalu melabeli.

### 2026-12-21, Tahap 3 (crawling halaman 73 sampai 152)
- Dikerjakan: skrip crawling disesuaikan dengan syarat Ilham, lalu crawling dijalankan dari halaman 73 sampai batas halaman 152, pukul 07.44 sampai 10.05 WIB. Halaman 1 dan 2 tidak diambil ulang. Cleaning resmi, lembar label, dan sentimen tidak dijalankan. `HASIL.md` tidak diubah, karena angka di bawah belum berasal dari file di `hasil/`.
- File diubah: `src/01_crawling_cnbc.py`, `tests/test_crawling_cnbc.py`, `CLAUDE.md` (bagian 4), `notebook/analisis_kurs_sentimen_2026.ipynb` (sel 4 tidak menampilkan baris ringkasan sebagai permintaan gagal), `PROGRES.md`. File baru: halaman 73 sampai 152 di `data/mentah/cnbc/` (tidak masuk git).
- Perubahan skrip: jeda acak 60–90 detik, istirahat 15 menit setiap 25 halaman, ringkasan ke `log.csv` setiap 25 halaman dan di akhir, argumen `--sampai-halaman`. Jika koneksi ditutup: tunggu 10 menit dan coba sekali. Jika ditutup 2 kali dalam satu sesi: berhenti. Kejadian sesi sebelumnya tidak dihitung. Identitas program tidak diubah.
- Hasil cek: 14 tes crawling lulus. Skrip dirusak dengan sengaja sebanyak 8 cara di salinan, semuanya tertangkap tes.
- Crawling: 80 halaman berhasil, 10 judul per halaman. Koneksi tidak pernah ditutup, dan tidak ada 403, 429, atau verifikasi. Ringkasan log: halaman 97 (tertua 29 Juni), 122 (2 Juni), 147 (6 Mei), akhir 152 (4 Mei 2026 01.14).
- Data sementara, dihitung di memori dengan `02_cleaning.py` tanpa menulis file:

| Langkah | Sisa judul |
|---|---|
| Judul mentah (152 halaman) | 1.520 |
| Buang URL ganda | 1.518 |
| Buang di luar periode | 1.518 |
| Hapus awalan "Video:" (509 judul) | 1.518 |
| Buang judul ganda | 1.516 |
| Buang di luar topik (374 judul) | 1.142 |

| Minggu | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | 50 (sebagian) | 48 | 93 | 35 | 65 | 65 | 29 | 32 | 27 | 34 | 22 | 21 | 28 | 25 | 29 | **15** |

| Minggu | 34 | 35 | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 | 49 | 50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | 31 | 26 | **16** | 20 | 39 | 46 | 26 | 31 | 22 | 32 | 32 | 36 | 34 | 34 | 35 | 29 | 35 |

- Minggu lengkap: 32 (minggu 19 sampai 50). Yang punya minimal 20 judul: 30. Kurang: minggu 33 (17–23 Agustus, 15 judul) dan 36 (7–13 September, 16 judul). Minggu 18 (4–10 Mei) baru terambil sebagian. Minggu 34 sampai 50 sama dengan hitungan 20 Desember.
- Urutan halaman: berita baru paling jauh tertinggal sekitar 3 hari dari urutannya. Halaman 148 sampai 152 tidak memuat berita 11 Mei atau sesudahnya, jadi minggu 19 dianggap lengkap. Pergeseran terbesar (46 hari di halaman 63) berupa berita lama yang muncul lebih awal, dan itu tidak membuat minggu mana pun kurang.
- Masalah: jumlahnya pas di batas. Minggu 37 tepat 20 judul. Jika satu judulnya dibuang saat Ilham meninjau judul di luar topik atau saat melabeli "buang", minggu dengan minimal 20 judul menjadi 29. Menurut skrip, minggu lengkap tetap 32, karena minggu yang kurang dari 20 judul hanya diberi tanda. Uji kepekaan tanpa minggu bertanda akan memakai 30 minggu atau kurang.
- Perkiraan kasar jika lanjut sampai Januari: sekitar 80 halaman lagi (laju 152 halaman untuk 229 hari), sekitar 2,5 jam dengan jeda yang sama.
- Berikutnya: ⛔ keputusan Ilham, lanjut crawling dari halaman 153 atau memakai aturan cadangan (a).

### 2026-12-21, pengecekan analisis harian (hanya data buatan)
- Dikerjakan: lima usulan diubah menjadi Disetujui. Dua keputusan baru dicatat sebagai Disetujui sebelum ada data yang dianalisis: analisis mingguan adalah analisis utama, dan analisis harian hanya dijalankan jika data mingguan kurang dari 30 minggu lengkap. Keterbatasan jam terbit JISDOR ditambahkan. Pengecekan yang menolak analisis harian dibuat. Tidak ada crawling dan tidak ada perhitungan pada data asli. `HASIL.md` tidak diubah.
- File dibuat atau diubah: `src/05_mingguan.py` (fungsi `cek_boleh_harian`), `src/05_harian.py`, `src/06_statistik.py`, `tests/test_mingguan.py`, `tests/test_harian.py`, `tests/test_statistik.py`, `CLAUDE.md` (bagian 3 dan 7), `notebook/analisis_kurs_sentimen_2026.ipynb` (satu baris keterbatasan, keluaran tetap kosong), `PROGRES.md`.
- Cara kerja pengecekan: skrip menghitung minggu di `data_mingguan.csv` yang punya perubahan kurs dan skor sentimen, sama dengan hitungan `06_statistik.py`. Jika 30 atau lebih, `05_harian.py` dan `06_statistik.py --harian` berhenti tanpa membuat file. Jika `data_mingguan.csv` belum ada, keduanya juga berhenti. Batas 30 ditulis sekali di `05_mingguan.py` dan dipakai kedua skrip.
- Hasil cek: 95 tes lulus (92 lama, 3 baru, dan 3 tes lama disesuaikan). Batasnya dites tepat di 29 (boleh) dan 30 (ditolak). Pengecekan dirusak dengan sengaja sebanyak 5 cara di salinan, semuanya tertangkap tes. Jam terbit JISDOR dicek di https://www.bi.go.id/id/fungsi-utama/moneter/informasi-kurs/default.aspx: ditetapkan 09.00–15.00 WIB, dipublikasikan 15.15 WIB.
- Masalah: `05_mingguan.py --dari` hanya boleh dipakai untuk membuang minggu pertama yang beritanya terambil sebagian. Jika dipakai untuk memotong minggu lain, jumlah minggu lengkap bisa turun di bawah 30.
- Berikutnya: izin crawling dari halaman 73 dari Ilham.

### 2026-12-21, model siap pakai dan analisis harian cadangan (hanya data buatan)
- Dikerjakan: lima usulan sebelumnya diubah menjadi Disetujui. torch CPU, transformers, dan model w11wo dipasang. Model itu dicoba pada 10 judul buatan, lalu dimasukkan ke `04_sentimen.py` sebagai pembanding keempat. Skrip analisis harian cadangan dibuat. Tidak ada crawling dan tidak ada perhitungan pada data asli. `HASIL.md` tidak diubah.
- File dibuat atau diubah: `src/04_sentimen.py`, `src/05_harian.py` (baru), `src/06_statistik.py`, `tests/test_sentimen.py`, `tests/test_harian.py` (baru), `tests/test_statistik.py`, `requirements.txt`, `CLAUDE.md` (daftar file di bagian 8), `PROGRES.md`.
- Yang dipasang: `torch` 2.16.0+cpu, `transformers` 5.27.1, `huggingface_hub` 2.8.0, beserta 33 library pendukung. Versi library lama tidak ada yang berubah (`pip check` bersih). Model 498,6 MB tersimpan di cache Hugging Face pengguna, di luar folder proyek, jadi tidak masuk git.
- Hasil cek: 92 tes lulus, yaitu 77 lama dan 15 baru (6 sentimen, termasuk satu yang memakai model asli, 3 statistik, dan 6 harian). Kode baru dirusak dengan sengaja sebanyak 13 cara di salinan, semuanya tertangkap tes. Analisis harian dijalankan dari awal sampai akhir dengan data buatan, dan angkanya sama dengan hitungan terpisah.
- Uji 10 judul buatan (bukan data asli): "Rupiah melemah ke Rp18.400" netral, "Rupiah jeblok, hari berat" negatif. Model cenderung memberi netral: "Rupiah ambruk ke level terendah sepanjang sejarah" dan "Rupiah perkasa, dolar AS tak berdaya" juga netral. Waktu proses 111–127 ms per judul jika satu per satu, sekitar 52 ms per judul jika 10 sekaligus. Memuat model sekitar 17 detik, sekali saja. Hasil sama jika diulang.
- Masalah: model ini dilatih dengan komentar dan ulasan, jadi kinerjanya pada judul berita baru diketahui setelah dibandingkan dengan label Ilham.
- Berikutnya: Ilham memeriksa keputusan berstatus Usulan, lalu memberi izin crawling dari halaman 73.

### 2026-12-20, skrip Tahap 5 sampai 7 (hanya data buatan)
- Dikerjakan: tiga skrip dan tesnya, serta pencarian model sentimen siap pakai. Tidak ada crawling, cleaning resmi, pelabelan, atau perhitungan pada data asli. `HASIL.md` tidak diubah.
- File dibuat atau diubah: `src/04_sentimen.py`, `src/05_mingguan.py`, `src/06_statistik.py`, `tests/test_sentimen.py`, `tests/test_mingguan.py`, `tests/test_statistik.py`, `CLAUDE.md` (nama file di bagian 8, judul "buang" di bagian 6), `PROGRES.md`.
- Hasil cek: 77 tes lulus (31 lama, 46 baru). Skrip dirusak dengan sengaja sebanyak 22 cara di salinan. Awalnya 4 lolos, lalu tesnya diperketat sampai semuanya tertangkap. Alur lengkap dijalankan di folder sementara dengan kurs, judul, dan label buatan. Hasil statistiknya sama dengan notebook, selisih sekitar 0,0001 karena `kurs_mingguan.csv` dibulatkan 4 desimal.
- Kesalahan yang ditemukan tes: kolom `tanda` yang seluruhnya kosong terbaca sebagai angka. Ini keadaan data JISDOR yang sebenarnya. Sudah diperbaiki.
- Kandidat model siap pakai (Hugging Face, hanya keterangannya yang dibaca):

| Model | Lisensi | Label | Ukuran model | Kinerja menurut pembuatnya |
|---|---|---|---|---|
| `w11wo/indonesian-roberta-base-sentiment-classifier` | MIT | positive, neutral, negative | 498,6 MB | macro-F1 91,02% pada SmSA |
| `taufiqdp/indonesian-sentiment` | MIT | negatif, netral, positif | 442,3 MB | akurasi 95,69% |

  Keduanya memerlukan `torch` (132,2 MB) dan `transformers` (14,0 MB), belum termasuk library pendukungnya. Data latihnya komentar dan ulasan, bukan judul berita, jadi kinerjanya pada data proyek ini belum diketahui.
- Masalah: model siap pakai belum masuk ke `04_sentimen.py`, jadi baru tiga dari empat model yang dibandingkan. Skrip analisis harian untuk keadaan kurang dari 30 minggu belum ada. Data sekarang baru 17 minggu.
- Berikutnya: Ilham memeriksa keputusan berstatus Usulan, memilih model siap pakai, dan memberi izin crawling dari halaman 73.

### 2026-12-20, pembersihan sumber lama selesai
- Dikerjakan: menghapus 70 file jalur X, YouTube, dan GDELT beserta 7 cache Python lamanya, setelah Ilham menjawab "hapus" dan commit `a3de183` dipastikan ada. Lima folder yang menjadi kosong ikut dihapus. Tidak ada crawling, sentimen, atau korelasi.
- File diubah: `CLAUDE.md` bagian 4 dan 10, `PROGRES.md`, `requirements.txt` (`python-dotenv` dan `psutil` dibuang karena tidak dipakai skrip, tes, atau notebook), `docs/riwayat-sumber-data.md`.
- Hasil cek: 102 file lain tidak berubah oleh penghapusan (sidik jari SHA-256 sama), termasuk 72 halaman CNBC, log, JISDOR, kamus, dan `kurs_mingguan.csv`. 31 tes lulus, juga saat `python-dotenv` dan `psutil` diblokir. Run All notebook tanpa error.
- Tidak disentuh: `.env`, notebook dosen, serta Chromium dan Tweet Harvest di luar folder proyek.
- Berikutnya: ⛔ menunggu izin Ilham untuk melanjutkan crawling dari halaman 73.

### 2026-12-20, persiapan pembersihan sumber lama (belum ada yang dihapus)
- Dikerjakan: mencatat tenggat dan jadwal, mendata sisa jalur X, YouTube, dan GDELT, mengecek ketergantungannya, dan meringkas riwayat sumber data. Tidak ada crawling, penghapusan, sentimen, atau korelasi.
- File dibuat: `docs/riwayat-sumber-data.md`, `tests/test_notebook.py` (tes penjaga notebook, disalin dari `tests/test_crawling.py` yang akan dihapus). File diubah: `PROGRES.md`.
- Hasil cek: 70 file terdaftar (22 ada di git dan GitHub, 48 hanya di laptop). Di salinan proyek tanpa 70 file itu, 31 tes lulus, Run All tanpa error, dan skrip kurs, cleaning, serta lembar label berjalan.
- Privasi: lima tabel uji coba X di `hasil/tabel/` sudah ter-push, tetapi isinya hanya angka. Dari 273 username dan 229 potongan teks tweet lokal, tidak ada yang bocor ke riwayat git. Key dan token juga tidak ditemukan di sana.
- Masalah: repo ini publik, dan keluaran notebook dosen menampilkan tweet dari sedikitnya 15 akun.
- Setelah dihapus, yang perlu disesuaikan: rujukan sumber lama di `CLAUDE.md` bagian 4, serta `python-dotenv` dan `psutil` di `requirements.txt`.
- Berikutnya: ⛔ menunggu jawaban "hapus" dari Ilham.

### 2026-12-20, Tahap 2 dan 3 (kurs mingguan selesai, pengambilan berita berhenti di halaman 73)
- Dikerjakan: mencatat aturan cadangan pukul 20.04, memasukkan syarat Ilham ke skrip, lalu melanjutkan pengambilan pukul 20.05 dari halaman 24. Data JISDOR diperiksa dan perubahan kurs mingguan dihitung. Aturan topik diperbarui. Sentimen dan korelasi tidak dihitung.
- File dibuat: `src/02_kurs_mingguan.py`, `tests/test_kurs.py`, `hasil/tabel/kurs_mingguan.csv`, `data/kurs/jisdor.csv` (tidak masuk git), dan halaman 24 sampai 72 di `data/mentah/cnbc/` (tidak masuk git).
- File diubah: `src/01_crawling_cnbc.py`, `src/02_cleaning.py`, `tests/test_crawling_cnbc.py`, `tests/test_cleaning_label.py`, notebook analisis, `CLAUDE.md`, `HASIL.md`, `PROGRES.md`.
- Hasil cek: 89 tes lulus (31 X, 21 YouTube, 7 GDELT, 13 CNBC, 12 cleaning dan label, 5 kurs). Run All notebook tanpa error.
- Kurs: 236 hari, 29 Desember 2025 sampai 18 Desember 2026, tanpa tanggal ganda. 19 hari kerja kosong semuanya cocok dengan SKB 3 Menteri 2026. Perubahan 50 minggu sama dengan perhitungan ulang yang terpisah. File Excel asli tidak berubah (sidik jari SHA-256 sama).
- Berita: koneksi ditutup di halaman 65 (20.32, berhasil diulang setelah 5 menit) dan halaman 73 (20.42). Bersama halaman 24, itu tiga kali dalam satu malam, jadi skrip berhenti sendiri. Tidak ada 403, 429, atau verifikasi. Penyebabnya belum diketahui, dan pembatasan dari situs tetap mungkin.
- Data sementara, dihitung di memori dan belum ditulis ke `hasil/`:

| Langkah | Sisa judul |
|---|---|
| Judul mentah (72 halaman, 0 judul gagal terbaca) | 720 |
| Buang URL ganda | 720 |
| Buang di luar periode | 720 |
| Hapus awalan "Video:" (240 judul) | 720 |
| Buang judul ganda | 719 |
| Buang di luar topik (183 judul) | 536 |

| Minggu | 34 | 35 | 36 | 37 | 38 | 39 | 40 | 41 | 42 | 43 | 44 | 45 | 46 | 47 | 48 | 49 | 50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Judul | 31 | 26 | **16** | 20 | 39 | 46 | 26 | 31 | 22 | 32 | 32 | 36 | 34 | 34 | 35 | 29 | 35 |

- Dari minggu 34 sampai 50, hanya minggu 36 (7–13 September) yang di bawah 20 judul. Minggu 33 baru terambil sebagian (11 judul), dan minggu 29 baru 1 judul. Berita 19 Desember siang sampai 20 Desember belum diambil.
- Masalah: urutan halaman tidak selalu menurut tanggal. Halaman 63 memuat satu berita 23 Juli di antara berita September, jadi kelengkapan satu minggu baru pasti setelah beberapa halaman berikutnya terambil.
- Tidak dibuat: `label_ilham.xlsx` dan `label_pelabel2.xlsx`, karena periodenya belum pasti dan sampel harus tersebar di semua minggu.
- Berikutnya: ⛔ menunggu keputusan Ilham.

### 2026-12-20, Tahap 3 (judul dikunci, pengambilan penuh terhenti di halaman 24)
- Dikerjakan: mengunci judul dan objek di semua dokumen dan notebook, mencatat batas 20 judul pukul 19.42 sebelum data diambil, lalu menjalankan pengambilan penuh dengan jeda 10 detik (izin Ilham). Skrip cleaning dan lembar label dibuat dan dites. Sentimen dan korelasi tidak dihitung.
- File dibuat: `src/02_cleaning.py`, `src/03_lembar_label.py`, `tests/test_cleaning_label.py`, `docs/crawling-x.md` (aturan X lama, dipindah dari `CLAUDE.md`), serta `data/mentah/cnbc/` berisi 23 halaman dan `log.csv` (tidak masuk git).
- File diubah: `CLAUDE.md`, `PROGRES.md`, `HASIL.md`, notebook analisis, `src/01_crawling_cnbc.py`, `tests/test_crawling_cnbc.py`, `tests/test_crawling.py`, `requirements.txt` (`openpyxl`).
- Hasil cek: 77 tes lulus (31 X, 21 YouTube, 7 GDELT, 11 CNBC, 7 cleaning dan label). Run All notebook tanpa error dan tidak membuka internet.
- Data sementara: 230 judul dari halaman 1 sampai 23, terbit 12 November sampai 19 Desember 2026. Tidak ada judul yang gagal terbaca, URL ganda, atau judul ganda. 62 judul berawalan "Video:", 51 di luar topik, dan tersisa 179. Minggu 46 sampai 50 berisi 35, 34, 35, 29, dan 36 judul. Minggu 45 baru terambil sebagian (10 judul). Angka ini belum masuk `HASIL.md` karena datanya belum lengkap.
- Masalah utama: koneksi putus dua kali. Di halaman 6 (19.43) penyebabnya tidak tercatat, dan halaman itu berhasil setelah skrip dijalankan lagi. Di halaman 24 (19.49) server menutup koneksi (`ConnectionResetError 10054`). Tidak ada kode penolakan atau verifikasi, jadi belum diketahui apakah ini pembatasan atau gangguan. Skrip dihentikan sebelum halaman 24 diminta ulang.
- Kesalahan Claude Code: setelah putus pertama, skrip dibuat mengulang otomatis karena dikira gangguan internet laptop. Itu tidak sesuai dengan "jika ditolak, berhenti", dan sudah diperbaiki.
- Dicek lagi setelah data lengkap: (1) ada awalan "Video;" dengan titik koma. (2) "Rekor Terlemah! 1 SGD Setara Rp 14.240" terbuang, padahal membahas nilai rupiah.
- Berikutnya: ⛔ menunggu keputusan Ilham.

### 2026-12-20, Tahap 1 (uji 3 halaman CNBC Indonesia, berhasil)
- Dikerjakan: membaca `robots.txt` dan disclaimer, mencatat definisi label untuk berita pukul 19.32, lalu mengambil halaman 1, 175, dan 350 pukul 19.33 dengan jeda 10 detik (izin Ilham). Data penuh belum diambil, isi berita tidak dibuka, dan judul penelitian tidak diubah.
- File dibuat atau diubah: `src/01_crawling_cnbc.py`, `tests/test_crawling_cnbc.py`, dan `hasil/tabel/uji_coba_cnbc.csv` (baru), `data/uji_coba_cnbc/judul.csv` (baru, tidak masuk git), `data/kamus/kamus_sentimen.csv`, `PANDUAN_LABEL.md`, `CLAUDE.md` bagian 4 dan 6, `requirements.txt` (`requests`, `beautifulsoup4`), `docs/rencana-gdelt.md`, `PROGRES.md`.
- Hasil cek: ketiga halaman dijawab normal, tanpa penolakan atau verifikasi. Semua tes lulus: 6 CNBC, 7 GDELT, 21 YouTube, 31 X.

| Halaman | Judul | Rentang terbit (WIB) | Di luar topik |
|---|---|---|---|
| 1 | 10 | 18 Des 2026 09.05 – 19 Des 2026 08.15 | 2 |
| 175 | 10 | 30 Mar 2026 12.10 – 31 Mar 2026 16.49 | 2 |
| 350 | 10 | 24 Mar 2025 16.03 – 25 Mar 2025 12.14 | 2 |

- Judul ganda: 0 dari 30. Judul yang sama persis belum ditemukan, tetapi satu peristiwa sering ditulis beberapa kali.
- 5 Januari 2026 diperkirakan ada di halaman 215 sampai 231. Artinya sekitar 43–46 judul per minggu, dan 34–37 setelah judul di luar topik dibuang (24 dari 30 sesuai topik). Ini perkiraan dari 3 halaman saja.
- Tanggal diambil dari URL, karena halaman hanya menampilkan "2 hari yang lalu". Keduanya cocok untuk 30 judul.
- Masalah kamus: judul tentang beberapa mata uang bisa terbaca keliru. "Rupiah-Yen-Ringgit Melonjak, Won-Yuan Loyo" terbaca negatif karena "loyo", padahal rupiah naik. "Dolar AS Perkasa" menambah skor positif, padahal itu buruk bagi rupiah. Kata "merana" dan "melonjak" belum ada di kamus.
- Masalah lain: notebook dan `CLAUDE.md` bagian 1, 3, dan 5 masih memakai rancangan tweet. Diubah setelah dosen setuju.
- Berikutnya: ⛔ menunggu keputusan Ilham.

### 2026-12-20, Tahap 1 (cek kelayakan GDELT, ditolak)
- Dikerjakan: mencatat syarat 30% sebagai Disetujui pukul 19.21, membuat skrip cek, lalu menjalankannya pukul 19.22 (izin Ilham: 3 permintaan, 1 percobaan ulang).
- File dibuat atau diubah: `src/01_cek_gdelt.py` dan `tests/test_cek_gdelt.py` (baru), `docs/rencana-gdelt.md`, `PROGRES.md`.
- Hasil cek: permintaan 1 (jumlah artikel per hari) ditolak, lalu ditolak lagi setelah 60 detik dengan pesan "Please limit requests to one every 5 seconds". Skrip berhenti. Permintaan 2 dan 3 tidak dikirim. Semua tes lulus: 7 GDELT, 21 YouTube, 31 X.
- Data: BELUM ADA. Jumlah artikel, jumlah media, judul ganda, judul di luar topik, contoh judul, dan perkiraan penilaian tidak bisa dilaporkan.
- Masalah: penyebab penolakan tidak diketahui. Skrip baru mengirim satu permintaan saat ditolak, dan percobaan manual Ilham sekitar pukul 19.13 masih dijawab `{}`. Kemungkinannya alamat internet dipakai bersama banyak orang, atau GDELT sedang membatasi semua pengguna.
- Arti untuk rencana: data penuh perlu 50 sampai 350 permintaan. Jika satu permintaan saja sulit, API ini berisiko tidak cukup untuk 50 minggu, walaupun cek berikutnya berhasil.
- Berikutnya: ⛔ menunggu keputusan Ilham. Tidak ada percobaan ulang tanpa izin.

### 2026-12-20, Tahap 1 (YouTube ditahan, rencana GDELT ditulis)
- Dikerjakan: membaca dokumentasi resmi GDELT dan menulis rencananya. API data GDELT, YouTube, dan X tidak dihubungi. Judul penelitian tidak diubah.
- File dibuat atau diubah: `docs/rencana-gdelt.md` (baru), `PANDUAN_LABEL.md` ("ambruk" dihapus dari contoh negatif, "Rupiah ambruk" ditambah sebagai contoh netral), `docs/rencana-youtube.md` dan `CLAUDE.md` bagian 4 (status ditahan), `PROGRES.md`.
- Hasil cek: arsip sejak 1 Januari 2017, maksimal 250 artikel per permintaan, wajib menyebut dan menautkan GDELT Project. Permintaan dibatasi, tetapi angkanya tidak tertulis di dokumentasi resmi.
- Temuan: API mencari di terjemahan bahasa Inggris. Jadi kata "dolar" pada percobaan manual Ilham kemungkinan besar menjadi penyebab hasil `{}`. Ini belum dibuktikan.
- Masalah: (1) sumber berbeda pendapat apakah artikel lebih dari 3 bulan masih bisa diambil. Jika tidak, hanya 13 minggu yang tersedia. (2) Judul berita kemungkinan didominasi netral. (3) Pengguna lain melaporkan penolakan 429 yang sulit diatasi.
- Berikutnya: ⛔ menunggu keputusan Ilham.

### 2026-12-20, Tahap 1 (crawling X dihentikan, skrip YouTube disiapkan)
- Dikerjakan: rencana dan skrip komentar YouTube, perubahan kamus dan panduan, serta aturan saran commit. YouTube Data API belum pernah dihubungi, X tidak dibuka, dan sentimen belum dihitung.
- File dibuat: `docs/rencana-youtube.md`, `src/01_crawling_youtube.py`, `tests/test_crawling_youtube.py`.
- File diubah: `data/kamus/kamus_sentimen.csv`, `PANDUAN_LABEL.md`, `CLAUDE.md` (bagian 2, 4, dan 6), `docs/rencana-api.md` (ditandai ditolak), `PROGRES.md`. Skrip dan data X tidak diubah.
- Hasil cek: 21 tes YouTube dan 31 tes X lulus. 12 kerusakan yang sengaja dibuat di salinan skrip semuanya tertangkap tes. Permintaan HTTP dicoba ke server lokal: berhasil, key salah, server sibuk, dan internet mati.
- Perubahan kamus: dari 527 menjadi 541 istilah, tanpa duplikat. 14 istilah baru berpola "dolar as" atau "dollar as" + ambruk, anjlok, jeblok, melemah, menguat, naik, turun (netral, bobot 0). 26 istilah berubah dari -2 menjadi 0, kelasnya tetap `negatif`. "Daya beli anjlok" tetap -1, karena termasuk keluhan beban hidup.
- Masalah: (1) aturan YouTube tentang metrik turunan dan penyimpanan 30 hari, lihat `docs/rencana-youtube.md`. (2) `PANDUAN_LABEL.md` masih memakai "ambruk" sebagai contoh istilah negatif, sedangkan di kamus bobotnya kini 0. (3) Notebook masih memakai alur X. (4) Tanpa API asli, isi jawaban YouTube yang sebenarnya belum terbukti sama dengan tiruan.
- Berikutnya: ⛔ menunggu izin dosen dan keputusan Ilham.

### 2026-12-20, Tahap 1 (uji per minggu, lalu akun dikunci)
- Dikerjakan: menambah mode per minggu dan kata kunci baru, memindahkan hasil lama, lalu 2 pencarian di X (izin Ilham, limit 100). Kamus dan panduan label dibaca dan dimasukkan ke `CLAUDE.md` bagian 6. Sentimen belum dihitung.
- File dibuat atau diubah: `src/01_crawling.py` (`--minggu`), `src/sesuaikan_tweet_harvest.js` (tweet berulang dibuang), tes dan server lokal, notebook, `CLAUDE.md`, `HASIL.md` (baris kamus), `.gitignore` (`data/kamus/` tidak lagi diabaikan), `docs/rencana-api.md` (baru), `PROGRES.md`. Hasil lama dipindah ke `data/uji_coba_harian/` (5 file, isinya sama). Baru: `data/mentah/tweet_minggu_2026-01-12.csv`, `data/bersih/uji_coba_tinjauan_mingguan.csv`, dan tiga tabel di `hasil/tabel/`.
- Hasil cek: 31 tes dan 14 skenario server lokal lulus, Run All notebook tanpa error. Query diterima X utuh, tab Latest, 0 tweet di luar rentang.

| Minggu | Tweet unik | Pengguna sesuai topik | Ragu | Akun media | Lembaga atau promosi | Bahasa asing | Di luar topik | Limit 100 tercapai |
|---|---|---|---|---|---|---|---|---|
| 12–18 Januari | 100 | **27** | 19 | 10 | 5 | 29 | 10 | Ya |
| 7–13 September (tidak lengkap) | 20 | **3** | 3 | 0 | 1 | 10 | 3 | Tidak, terhenti |

| 12–18 Januari | Sen | Sel | Rab | Kam | Jum | Sab | Min |
|---|---|---|---|---|---|---|---|
| Semua tweet | 0 | 2 | 8 | 30 | 16 | 25 | 19 |
| Pengguna sesuai topik | 0 | 0 | 2 | 11 | 3 | 5 | 6 |

- Pengelompokan dibuat Claude Code dan belum dicek Ilham (kolom `koreksi_ilham`).
- Akun dikunci: setelah 20 tweet pertama minggu September, X menjawab "this account is temporarily locked". Skrip berhenti sendiri, dan log mencatatnya sebagai `gagal` karena X mengirim pesan itu dengan status HTTP 200. Akun ini dipakai untuk 7 pencarian dalam sekitar 77 menit. Penyebab pastinya tidak diketahui, tetapi pola otomatis itu kemungkinan besar memicunya. Data September tidak dimasukkan ke `data/mentah/`.
- Catatan kamus (527 istilah, tanpa duplikat, belum diubah): (1) "dolar AS anjlok" akan terbaca negatif, karena kamus hanya memuat "dolar anjlok". (2) Kata gaya judul berita seperti "anjlok", "loyo", dan "keok" berbobot -2, jadi skor kamus sebagian masih mengulang arah kurs. (3) Aturan untuk kelas `penguat` belum ada di panduan.
- Catatan panduan: dua contohnya berasal dari tweet uji coba ("19 juta lapangan kerja" dan "mendekati 17 ribu rupiah"). Keluarkan keduanya dari 400 sampel pelabelan, karena jawabannya sudah tertulis.
- Berikutnya: ⛔ menunggu keputusan Ilham.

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

- [x] Kapan tanggal presentasinya? 12 Januari 2027 (dikonfirmasi Ilham)
- [x] Adakah batas halaman laporan atau durasi presentasi dari dosen? Tidak ada (disampaikan Ilham, 30 Desember 2026)
- [x] Apa nama universitas dan dosen pengampu? Universitas Esa Unggul, Ir. Nixon Erzed, M.T.
- [x] Apakah Rio setuju dengan alasan ketertarikan di subbab 1.4? Ya (disampaikan Ilham, 30 Desember 2026)
- [ ] Apakah dosen punya kode analisis sentimen terpisah?
- [ ] Adakah aturan dosen tentang mencantumkan penggunaan AI?
- [x] Siapa yang bisa menjadi pelabel kedua? Rio Darmawanto, anggota kelompok 1
- [x] Apakah dosen mengizinkan objeknya berubah menjadi nada pemberitaan media, termasuk perubahan judul? Ya (disampaikan Ilham, 20 Desember 2026)
- [x] "Rupiah ambruk" tanpa penilaian lain dilabeli apa? Negatif untuk judul berita (keputusan Ilham, 20 Desember 2026, menggantikan netral)
