# Catatan Bicara dan Latihan Tanya Jawab

Pendamping `presentasi_uas_statistika.pptx`, 12 Januari 2027. Catatan yang sama ada di kolom Notes setiap slide, dan terlihat saat memakai Presenter View.

- **Pembagian ini hanya usulan:** Ilham slide 1–5 dan 9–10, Rio slide 6–8 dan 11–12. Boleh ditukar.
- **Perkiraan lama:** sekitar 7 sampai 10 menit jika dibaca pelan, belum termasuk tanya jawab.
- Jangan dibaca kata per kata. Pahami intinya, lalu ceritakan dengan gaya sendiri.

## Catatan per slide

### Slide 1. Judul (Ilham)

Selamat pagi, Pak Nixon Erzed dan teman-teman. Kami dari Kelompok 1, saya Ilham Firmansyah dari Teknik Informatika, dan ini Rio Darmawanto dari Sistem Informasi.

Coba lihat tiga kalimat di kanan. Semuanya tentang rupiah, tetapi rasanya berbeda. "Melemah" terdengar biasa, "ambruk" terdengar gawat, dan "perkasa" terdengar bangga. Proyek kami menguji apakah nada seperti itu bergerak bersama perubahan kurs.

### Slide 2. Masalah dan alasan memilih topik (Ilham)

Sepanjang 2026, harga satu dolar naik dari Rp16.725 menjadi Rp18.423. Naiknya sekitar 10,2%. Angka naik di sini artinya rupiah melemah.

Bidang profesi yang kami pilih adalah Data Analyst bidang ekonomi. Alasannya ada dua. Pertama, dengan data, hal yang tadinya tidak kita tahu bisa menjadi jelas. Kedua, masalah ekonomi adalah hal yang paling dekat dengan kehidupan kami, apalagi sekarang Indonesia sedang mencari cara agar rupiah menguat.

### Slide 3. Tujuan dan hipotesis (Ilham)

Ada dua hal yang kami ukur setiap minggu. X adalah perubahan kurs dalam persen. Kalau positif, rupiah melemah. Y adalah skor sentimen, yaitu persentase judul positif dikurangi persentase judul negatif.

Tujuannya mengetahui apakah X dan Y berhubungan, seberapa kuat, dan ke arah mana. H nol menyatakan tidak ada hubungan, H satu menyatakan ada hubungan. Ujinya dua arah dengan alfa 0,05.

### Slide 4. Data dan kriteria (Ilham)

Beritanya dari halaman tag rupiah CNBC Indonesia, kami ambil dengan web scraping memakai Python. Yang diambil hanya judul, tanggal, kategori, dan alamatnya, bukan isi berita. Kursnya memakai JISDOR, kurs acuan resmi Bank Indonesia.

Satu data adalah satu minggu, jadi kami punya 50 data. Judul yang dipakai harus membahas rupiah terhadap dolar AS atau kondisi rupiah secara umum. Minggu dengan kurang dari 20 judul tetap dipakai, tetapi diberi tanda dan diuji ulang nanti.

### Slide 5. Pengambilan data dan cleaning (Ilham)

Kami mengambil 217 halaman dan mendapat 2.180 judul mentah. Setelah itu datanya dibersihkan lima langkah, dan jumlahnya dicatat di setiap langkah.

Langkah ketiga tidak mengurangi jumlah, karena hanya menghapus tulisan "Video:" di depan judul. Pengurangan terbesar ada di langkah terakhir, yaitu 534 judul di luar topik. Paling banyak karena tidak menyebut rupiah atau dolar AS, dan karena hanya membahas IHSG. Sisanya 1.617 judul. Sekarang saya serahkan ke Rio.

### Slide 6. Cara menilai sentimen (Rio)

Terima kasih, Ilham. Aturan terpenting kami, yang dinilai adalah pilihan katanya, bukan arah kursnya. "Rupiah melemah" kami beri label netral, karena itu kata biasa. "Rupiah ambruk" negatif, karena katanya keras.

Kenapa begitu? Kalau setiap "melemah" dianggap negatif, skor sentimen hanya mengulang data kurs, dan hubungannya pasti terlihat kuat.

Kami jujur soal ini: 400 judul contoh dilabeli oleh AI, yaitu Claude Code. Untuk mengeceknya, saya melabeli 100 judul tanpa melihat jawaban AI. Hasilnya sama pada 80 judul, dengan Cohen's kappa 0,675, yang tergolong kuat.

### Slide 7. Algoritma dan pemilihan model (Rio)

Ini algoritma yang disebut di soal, ditambah dua dari kami, yaitu model kamus dan RoBERTa. Empat kami jalankan, dan empat lainnya kami jelaskan di laporan.

Ukurannya macro-F1, yaitu rata-rata nilai ketiga label. Makin dekat ke 1 makin baik. Model kamus paling tinggi, 0,627. Naive Bayes dan SVM sulit mengenali judul positif, karena contohnya hanya sedikit.

Setelah kamusnya dilengkapi, kami uji satu kali pada 148 judul yang belum dipakai. Hasilnya 0,729, di atas batas 0,60. Tetapi terhadap label saya nilainya hanya 0,565. Ini kelemahan yang kami akui.

### Slide 8. Tren kurs dan sentimen (Rio)

Grafik atas adalah perubahan kurs. Batang ke atas berarti rupiah melemah. Grafik bawah adalah skor sentimen. Batang ke bawah berarti judul negatif lebih banyak.

Hampir semua minggu skornya di bawah nol. Yang menarik adalah batang kuning, minggu 31 sampai 33 di bulan Agustus. Rupiah menguat tiga minggu berturut-turut, dan hanya di tiga minggu itu skornya positif. Dari gambar ini hubungannya sudah mulai terlihat, tetapi harus diuji. Ilham akan menjelaskan hasil ujinya.

### Slide 9. Hasil korelasi (Ilham)

Korelasi Spearman-nya −0,536. Tandanya negatif, jadi arahnya berlawanan: pada minggu ketika rupiah lebih melemah, skor sentimen cenderung lebih rendah. Kekuatannya sedang. Nilai p di bawah 0,001, jauh di bawah 0,05, jadi H nol ditolak.

Kami memakai Spearman karena ada tiga minggu yang nilainya menonjol. Keputusan ini diambil sebelum hasil korelasinya dihitung. Pearson juga kami hitung, hasilnya −0,564, hampir sama.

Grafik kanan menunjukkan rinciannya. Judul negatif cenderung lebih banyak dan judul positif cenderung lebih sedikit saat rupiah lebih melemah. Untuk judul netral, belum cukup bukti adanya hubungan.

### Slide 10. Hasil regresi (Ilham)

Setiap titik adalah satu minggu. Garisnya adalah garis regresi, dengan persamaan Y sama dengan −15,51 dikurangi 14,56 X.

Artinya, kalau pelemahan rupiah dalam seminggu lebih besar 1 poin persentase, skor sentimen rata-rata lebih rendah 14,56 poin. Interval kepercayaannya −20,76 sampai −8,37, tidak melewati nol.

R kuadratnya 31,8%. Jadi garis ini menjelaskan sekitar sepertiga keragaman skor. Sisanya terkait hal lain yang tidak kami ukur. Tiga titik kuning adalah minggu yang paling menarik garis, dan tanpa ketiganya kesimpulannya tetap sama.

### Slide 11. Kesimpulan (Rio)

Kesimpulannya, H nol ditolak. Perubahan kurs mingguan berhubungan dengan sentimen judul berita CNBC Indonesia. Arahnya negatif, dan kekuatannya sedang.

Kami juga mengulang uji tiga kali: tanpa minggu yang judulnya sedikit, tanpa minggu yang menonjol, dan tanpa keduanya. Kesimpulannya selalu sama.

Yang perlu diingat, ini hubungan, bukan sebab-akibat. Kami tidak bisa mengatakan kurs yang membuat berita menjadi negatif, atau sebaliknya.

### Slide 12. Keterbatasan dan saran (Rio)

Ada beberapa keterbatasan. Model sentimen kami bisa salah, terutama untuk judul positif. Kata keras memang cenderung lebih sering muncul saat kurs turun tajam, jadi sebagian hubungan bisa berasal dari cara mengukurnya. Kami juga hanya memakai satu media, dan 8 minggu punya kurang dari 20 judul.

Untuk penelitian berikutnya, kami menyarankan menambah media, memperbanyak label manusia, dan menguji jeda waktu.

Sekian dari kami, terima kasih. Kami siap menerima pertanyaan.

## Latihan tanya jawab

Jawab dengan kata-kata sendiri. Yang ditulis di sini hanya intinya.

### Tentang data

**1. Kenapa hanya CNBC Indonesia?**
Rencana awal kami memakai unggahan pengguna X, tetapi akun yang dipakai terkunci dan API resminya berbayar. Dosen menyetujui perubahan ke CNBC Indonesia. Karena hanya satu media, hasilnya tidak mewakili seluruh pemberitaan. Itu kami tulis sebagai keterbatasan.

**2. Apakah web scraping-nya boleh?**
Kami membaca `robots.txt` lebih dulu, dan situsnya mengizinkan program umum. Program kami memakai jeda antarhalaman dan tidak menyamar sebagai browser. Ketentuan situs hanya mengizinkan pemakaian pribadi nonkomersial, jadi daftar judulnya tidak kami sebarkan.

**3. Kenapa per minggu, bukan per hari?**
Dalam satu hari judulnya terlalu sedikit, jadi persentasenya mudah berubah. Per minggu lebih stabil, dan tetap memberi 50 data.

**4. Bagaimana dengan minggu yang judulnya sedikit?**
Ada 8 minggu dengan kurang dari 20 judul. Minggu itu tetap dipakai, lalu ujinya diulang tanpa minggu tersebut. Hasilnya −0,579, dan kesimpulannya sama.

### Tentang sentimen

**5. Kenapa "melemah" berlabel netral?**
Karena itu kata biasa untuk menyebut arah kurs. Kalau dianggap negatif, skor sentimen hanya mengulang data kurs, dan hubungannya tinggi secara semu.

**6. Kenapa labelnya dibuat AI?**
Supaya 400 judul dinilai dengan aturan yang sama dan selesai tepat waktu. Kami mengeceknya dengan 100 judul yang dilabeli Rio tanpa melihat jawaban AI. Hasilnya sama pada 80 judul, dengan kappa 0,675. Ini kami tulis terbuka di laporan.

**7. Apa itu Cohen's kappa?**
Ukuran kesepakatan dua penilai, setelah dikurangi kesepakatan yang terjadi karena kebetulan. Nilai di atas 0,60 tergolong kuat menurut Landis dan Koch.

**8. Kenapa memakai macro-F1, bukan akurasi?**
Karena judul netral jauh lebih banyak. Model yang selalu menebak netral sudah mendapat akurasi 0,617, padahal tidak berguna. Macro-F1 menilai ketiga label dengan bobot yang sama.

**9. Nilai terhadap label manusia 0,565, di bawah batas 0,60. Kenapa tetap dipakai?**
Batas 0,60 ditetapkan sejak awal untuk data uji, dan di sana hasilnya 0,729. Nilai 0,565 kami laporkan apa adanya sebagai kelemahan. Model sering melewatkan judul positif, jadi skor sentimen bisa lebih rendah daripada penilaian manusia.

**10. Kenapa Random Forest, XGBoost, dan yang lain tidak dijalankan?**
Data pengembangannya hanya 248 judul, dan data uji hanya boleh dipakai satu kali. Menambah model setelah hasil uji terlihat akan membuat hasilnya terlalu optimistis. Cara kerja keenam algoritma dari soal kami jelaskan di Bab 2 laporan.

**11. Bagaimana cara kerja model kamus?**
Kamusnya berisi 582 istilah, dan setiap istilah punya bobot. Bobot istilah yang ada di judul dijumlahkan. Di atas 0 berarti positif, di bawah 0 negatif, dan 0 netral. Kata negasi seperti "tak" membalik bobotnya. Kelemahannya, "Rupiah Tak Makin Jatuh" bisa terbaca positif, padahal nadanya khawatir.

### Tentang statistik

**12. Kenapa Spearman, bukan Pearson?**
Pearson peka terhadap pencilan, dan ada tiga minggu yang berpengaruh: minggu 20, 32, dan 33. Aturan pemilihannya dibuat sebelum korelasi dihitung. Pearson juga kami laporkan, hasilnya −0,564, hampir sama.

**13. Apa arti nilai p di bawah 0,001?**
Kalau sebenarnya tidak ada hubungan, peluang mendapat korelasi sekuat ini atau lebih kuat kurang dari 0,1%. Nilai p bukan peluang H₀ benar, dan bukan ukuran kekuatan hubungan. Kekuatannya dilihat dari koefisien −0,536.

**14. R² hanya 31,8%, apakah itu kecil?**
Artinya garis regresi menjelaskan sekitar sepertiga keragaman skor. Sisanya, 68,2%, terkait hal lain yang tidak kami ukur. Tujuan kami menguji hubungan, bukan meramal, jadi angka ini tetap berguna.

**15. Apakah pelemahan rupiah menyebabkan berita menjadi negatif?**
Tidak bisa disimpulkan. Yang kami uji adalah hubungan pada minggu yang sama. Bisa saja ada peristiwa lain di balik keduanya, misalnya gejolak global.

**16. Bukankah wajar kalau rupiah turun lalu beritanya negatif?**
Dugaannya memang begitu, dan kami mengujinya dengan data. Hasilnya, hubungannya ada tetapi hanya sedang. Contohnya minggu 20: pelemahannya terbesar, 1,26%, tetapi skornya −19,35, hampir sama dengan rata-rata. Kami juga mengakui sebagian hubungan bisa berasal dari kata keras yang cenderung muncul saat kurs turun tajam.

**17. Bagaimana pemeriksaan regresinya?**
Residualnya mendekati normal (p = 0,695), dan tidak ada cukup bukti heteroskedastisitas (p = 0,072). Durbin-Watson 1,542, masih dalam rentang 1,5 sampai 2,5 tetapi dekat batas bawah, jadi autokorelasi ringan masih mungkin ada.

**18. Apakah hasil ini bisa dipakai untuk meramal kurs?**
Tidak. Kami tidak menguji minggu berikutnya. Itu menjadi saran untuk penelitian selanjutnya.

**19. Bagian mana yang dikerjakan AI?**
Jawab jujur, sesuai "Pernyataan Penggunaan AI" di laporan. AI membantu menulis dan menguji kode, melabeli 400 judul, melengkapi kamus, meninjau judul yang dibuang, memberi saran penilaian scatter plot, dan menyusun draf laporan serta PPT. Topik, sumber data, persetujuan setiap tahap, pelabelan pembanding, dan keputusan akhir dari kami.

## Lima hal yang harus hafal

1. **X** adalah perubahan kurs mingguan. Positif berarti rupiah **melemah**.
2. **Y** adalah % judul positif dikurangi % judul negatif.
3. **Spearman −0,536**, p < 0,001, jadi H₀ **ditolak**. Arahnya negatif, kekuatannya sedang.
4. **Y = −15,51 − 14,56X**, dengan R² 31,8%.
5. Ini **hubungan, bukan sebab-akibat**.
