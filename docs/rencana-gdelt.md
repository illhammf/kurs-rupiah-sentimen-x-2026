# Rencana sumber baru: judul berita dari GDELT

Status: **Dihentikan** Ilham pada 20 Desember 2026 dan disimpan sebagai dokumentasi. Pada 20 Desember 2026 pukul 19.22 dan 19.23 WIB, permintaan pertama ditolak dua kali karena batas permintaan. Belum ada data yang diambil, dan judul penelitian belum diubah. Dokumentasi dicek pada 20 Desember 2026.

GDELT DOC 2.0 API adalah mesin pencari berita daring dari seluruh dunia. API ini gratis dan tidak memerlukan akun atau key.

## Hasil cek dokumentasi

| Hal | Ketentuan | Sumber |
|---|---|---|
| Batas arsip | Sejak 1 Januari 2017. Untuk daftar artikel, yang dibaca hanya 3 bulan terakhir **dari rentang yang diminta**, jadi pencarian per minggu tidak terpotong | [Pembaruan Mei 2018][1] |
| Jumlah hasil | Bawaan 75 artikel per permintaan, maksimal 250 | [Dokumentasi][2] |
| Jeda permintaan | Dokumentasi resmi tidak menyebut angkanya. Pesan penolakan dari GDELT menyebut paling cepat satu permintaan setiap 5 detik | [Pos Februari 2022][3], jawaban API saat cek kelayakan |
| Syarat sitasi | Bebas dipakai untuk akademik tanpa biaya. Setiap pemakaian wajib menyebut GDELT Project dan menautkan https://www.gdeltproject.org/ | [Terms of Use][5] |
| Bahasa | Bahasa Indonesia didukung lewat `sourcelang:indonesian` | [Daftar bahasa][6] |

Tiga hal yang belum pasti:
- **Arsip lama.** Dokumentasi tahun 2017 masih menulis tanggal harus dalam 3 bulan terakhir. [Pustaka Python GDELT][7] juga menyebut data yang lebih lama "not guaranteed". Jika batas itu berlaku, hanya 13 minggu yang tersedia (21 September sampai 20 Desember), jauh dari 50.
- **Jeda sebenarnya.** Pengukuran pengguna pada Juli 2026 menunjukkan API tetap menolak walaupun jedanya 60 detik, dan mencoba ulang justru memperpanjang penolakan. Penulisnya menjual layanan pesaing, tetapi pengalaman kita sejalan: permintaan pertama dari skrip langsung ditolak, dan ditolak lagi setelah jeda 60 detik. ([laporan pengguna][4])
- **Zona waktu.** Dokumentasi tidak menyebutnya. Contoh hasil berakhiran `Z`, yang berarti UTC.

## Mengapa percobaanmu menghasilkan `{}`

Kemungkinan besar karena kata "dolar". API mencari di **terjemahan bahasa Inggris** dari artikel, bukan teks aslinya, dan di sana kata itu menjadi "dollar". Penyebab lain yang mungkin adalah batas arsip, karena tanggal di alamat itu terpotong di tangkapan layar.

Query yang diusulkan: `rupiah dollar sourcelang:indonesian`

## ⚠ Dampak terhadap penelitian

1. **Objeknya berubah.** Yang diukur menjadi nada pemberitaan media, bukan sentimen masyarakat. Judul, tujuan, dan hipotesis perlu disesuaikan jika usulan ini dipilih.
2. **Skor sentimen bisa hampir datar.** Banyak judul berita hanya menyebut arah kurs, seperti "Rupiah melemah ke 16.880". Menurut `PANDUAN_LABEL.md`, itu netral. Jika hampir semua judul netral, tidak ada variasi yang bisa dihubungkan dengan kurs.
3. **Aturan netral tidak boleh dilonggarkan untuk mengatasinya.** Jika "melemah" dihitung negatif, sentimen hanya mengulang data kurs dan korelasinya semu.
4. **Panduan label perlu disesuaikan.** "Sikap penulis" menjadi "nada judul", dan kutipan narasumber perlu aturan sendiri.
5. **Kriteria data berbalik.** Akun media yang tadinya dibuang kini menjadi sumber utama. Judul yang sama di banyak situs harus dihitung sekali.

Risiko nomor 2 adalah yang terbesar, jadi diuji lebih dulu.

## Rencana uji coba

**Langkah 1. Tiga permintaan untuk memastikan kelayakan** (`src/01_cek_gdelt.py`, belum berhasil)
1. Mode `timelinevolraw`, 5 Januari sampai 20 Desember: jumlah artikel per hari sepanjang tahun, tanpa mengambil judulnya.
2. Mode `artlist`, 12–18 Januari, maksimal 250: memastikan judul lama masih bisa diambil.
3. Mode `artlist`, 14–20 Desember, maksimal 250: pembanding dari periode yang pasti masih tersedia.

Jika permintaan 1 menunjukkan ada artikel pada Januari tetapi permintaan 2 kosong dan permintaan 3 berisi, batas 3 bulan berlaku dan jalur ini berhenti.

**Langkah 2. Uji coba 3 minggu**, sama seperti rencana YouTube: 12–18 Januari, 1–7 Juni, dan 7–13 September. Minggu yang mencapai 250 artikel dipecah per hari.

**Langkah 3. Penilaian**, dengan batas yang ditetapkan sebelum melihat data:

| Ukuran | Batas lanjut |
|---|---|
| Judul unik yang sesuai topik | Minimal 60 di setiap minggu (Usulan) |
| Judul yang tidak netral, dari 100 judul acak yang dilabeli Ilham | Minimal 30% (Disetujui) |

Angka 30% adalah batas kerja, bukan standar baku.

## Cara pengambilan data

- Satu permintaan per minggu, Senin 00.00 WIB sampai sebelum Senin berikutnya, ditulis dalam UTC: `startdatetime=20260111170000`, `enddatetime=20260118165959`.
- Diurutkan menurut tanggal (`sort=dateasc`). Urutan bawaan mengutamakan media terkenal.
- Maksimal 10 permintaan per sesi dengan jeda 60 detik. Jika muncul 429, berhenti dan lanjut di hari lain, tanpa percobaan ulang.
- Jawaban kosong, penolakan, dan pesan galat dibedakan dan dicatat di log. Penolakan tidak boleh tercatat sebagai "tidak ada berita".
- Yang disimpan: judul, alamat, domain, bahasa, dan waktu. Isi artikel tidak diambil.
- Pencarian mencakup isi artikel, jadi judul disaring lagi dengan kata "rupiah", "dolar", "dollar", atau "kurs".

Perkiraan: 50 permintaan jika semua minggu di bawah 250 artikel (5 sesi), dan sampai 350 jika semuanya harus dipecah per hari (35 sesi). Langkah 1 akan menunjukkan mana yang lebih dekat.

## Cadangan

- **Nada rata-rata dari GDELT** (mode `timelinetone`) bisa menjadi pembanding skor buatan sendiri. Cara hitungnya perlu dipelajari dulu.
- **File mentah GKG** memuat judul artikel sejak September 2019, tetapi 50 minggu berarti sekitar 33.600 file. Dipakai hanya jika API tidak bisa diandalkan dan Ilham setuju.

## Perbandingan sumber

| | X | YouTube | GDELT |
|---|---|---|---|
| Yang diukur | Sentimen pengguna | Sentimen pengguna | Nada pemberitaan |
| Aturan pemakaian | Akun terkunci | Perlu program peneliti | Bebas, wajib sitasi |
| Biaya | API resmi berbayar | Gratis | Gratis |
| Risiko terbesar | Data tidak lengkap | Persetujuan terlambat | Judul didominasi netral |
| Status | Dihentikan | Ditahan | Usulan |

## Contoh sitasi

> Data judul berita berasal dari The GDELT Project, DOC 2.0 API (https://www.gdeltproject.org/), diakses pada [tanggal pengambilan].

## Pertanyaan untuk dosen

1. Bolehkah objeknya berubah dari sentimen pengguna X menjadi nada pemberitaan media daring?
2. Apakah pengambilan data lewat API dengan Python memenuhi ketentuan "web scraping"?

[1]: https://blog.gdeltproject.org/doc-2-0-updates-1-5-year-searching-and-updated-mobile-interface/
[2]: https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/
[3]: https://blog.gdeltproject.org/ukraine-api-rate-limiting-web-ngrams-3-0/
[4]: https://github.com/apitube/gdelt-apitube-migration-kit
[5]: https://www.gdeltproject.org/about.html
[6]: http://data.gdeltproject.org/api/v2/guides/LOOKUP-LANGUAGES.TXT
[7]: https://github.com/alex9smith/gdelt-doc-api
