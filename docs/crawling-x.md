# Dokumentasi crawling X (dihentikan)

Crawling X dihentikan permanen pada 20 Desember 2026 karena akun terkunci. Teks di bawah dipindahkan apa adanya dari `CLAUDE.md` dan **tidak berlaku lagi**. Sumber data sekarang adalah CNBC Indonesia.

## Aturan crawling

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

## Aturan cleaning tweet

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

## Lingkup data tweet

| Komponen | Ketentuan |
|---|---|
| Periode | 5 Januari sampai 20 Desember 2026 |
| Unit analisis | Minggu (Senin sampai Minggu), n = 50. Minggu 1 = 5–11 Januari, minggu 50 = 14–20 Desember |
| Hari pengambilan tweet | Senin sampai Jumat, 250 hari |
| Target | 20 tweet bersih per hari, sekitar 100 per minggu, sekitar 5.000 total |
| Sumber tweet | Pencarian X melalui Tweet Harvest |
| Sumber kurs | Kurs referensi JISDOR, Bank Indonesia (bi.go.id), termasuk kurs terakhir sebelum 5 Januari sebagai pembanding minggu 1 |

**Kriteria tweet yang dipakai:** berbahasa Indonesia, membahas kurs rupiah terhadap dolar AS, ditulis pengguna (bukan akun media atau bot), bukan promosi, dan bukan duplikat.
