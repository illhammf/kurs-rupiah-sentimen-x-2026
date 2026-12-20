# Rencana pengambilan tweet lewat API

Status: **Ditolak** Ilham pada 20 Desember 2026 karena berbayar. Disimpan sebagai dokumentasi, dan tidak ada yang didaftarkan, dibeli, atau dijalankan. Penggantinya ada di `docs/rencana-youtube.md`. Harga dan ketentuan dicek pada 20 Desember 2026.

## Mengapa berpindah

Pada 20 Desember 2026 pukul 17.07, X mengunci sementara akun yang dipakai crawling (kode 326). Pencarian otomatis lewat browser berisiko membuat akun terkunci lagi, sedangkan crawling penuh membutuhkan minimal 50 pencarian.

## Pilihan

| | API resmi X (disarankan) | Layanan pihak ketiga |
|---|---|---|
| Data sejak Januari 2026 | Bisa, lewat `search/all` pada paket bayar sesuai pemakaian | Tergantung layanan |
| Harga | $0,005 per tweet. Harga khusus `search/all` tidak tertulis, jadi perlu dicek di Developer Console | Lebih murah, tetapi belum diverifikasi |
| Batas tanggal | `start_time` dan `end_time` | Tergantung layanan |
| Saring bahasa | `lang:in` | Tergantung layanan |
| Risiko | Biaya, dan perlu akun X untuk mendaftar | Bisa berhenti mendadak. twitterapi.io tutup permanen pada 19 Desember 2026 |

API resmi disarankan karena aturannya jelas, tidak memakai token login akun, dan sumbernya mudah dijelaskan di laporan.

## Perkiraan biaya API resmi

| Langkah | Perhitungan | Biaya |
|---|---|---|
| Menghitung jumlah tweet 50 minggu, tanpa mengambil isinya | 50 permintaan × $0,010 | $0,50 |
| Uji coba 2 minggu | 2 × 7 hari × 20 tweet × $0,005 | $1,40 |
| Crawling penuh | 50 × 7 hari × 20 tweet × $0,005 | maksimal $35 |

- X menawarkan kredit gratis $20 setelah kartu pembayaran disimpan dan pembelian kredit pertama selesai. Minimal pembelian pertama tidak tertulis.
- Data profil penulis mungkin dihitung terpisah. Ini dicek pada uji coba.

## Query yang diusulkan

`rupiah (dolar OR dollar OR usd) lang:in -has:links -is:retweet`

- Kata "kurs" dibuang, karena juga dipakai dalam bahasa Polandia, Jerman, dan Turki. Dari 100 tweet minggu 12–18 Januari, 29 berbahasa asing. Tanpa "kurs", hanya 2 dari 27 tweet pengguna sesuai topik yang hilang.
- Diambil per hari (00.00 WIB sampai sebelum 00.00 WIB berikutnya), supaya tweet tidak menumpuk di akhir minggu.
- Perlu diuji: apakah `-has:links` juga membuang tweet bergambar.

## Langkah

1. Ilham memulihkan akun yang terkunci lewat proses resmi X.
2. Ilham memutuskan anggaran, lalu mendaftar di console.x.com dan menyetujui ketentuannya sendiri.
3. Ilham memasang batas pengeluaran jika tersedia, dan menyimpan kunci API di `.env` sebagai `X_BEARER_TOKEN`.
4. Claude Code membuat skrip Python dan mengujinya tanpa internet.
5. ⛔ Dengan izin Ilham: hitung jumlah tweet 50 minggu. Dari angka ini, batas minimal per minggu ditetapkan sebelum sentimen dihitung.
6. ⛔ Dengan izin Ilham: uji coba 2 minggu, lalu tinjau hasilnya.
7. ⛔ Dengan izin Ilham: crawling penuh. Semua minggu diambil dari API, tidak dicampur dengan data Tweet Harvest.

## Sumber

- Harga: https://docs.x.com/x-api/getting-started/pricing
- Pemakaian dan batas bulanan: https://docs.x.com/x-api/fundamentals/post-cap
- Pencarian arsip penuh: https://docs.x.com/x-api/posts/search/quickstart/full-archive-search
- Operator query: https://docs.x.com/x-api/posts/search/integrate/operators
- Pendaftaran: https://docs.x.com/x-api/getting-started/getting-access
- Penutupan twitterapi.io: https://twitterapi.io/pricing
