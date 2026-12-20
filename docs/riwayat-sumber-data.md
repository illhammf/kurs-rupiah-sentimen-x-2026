# Riwayat sumber data

Penelitian ini memakai judul berita CNBC Indonesia. Sebelumnya ada tiga sumber lain yang dicoba atau direncanakan, dan semuanya dihentikan pada 20 Desember 2026. Dokumen ini meringkas alasannya. Nama akun pengguna sengaja tidak dicantumkan.

**Data dari ketiga sumber lama tidak dipakai di analisis mana pun.** Pergantian sumber diputuskan sebelum sentimen dan korelasi dihitung, jadi tidak dipengaruhi hasil penelitian.

| Urutan | Sumber | Yang diukur | Data yang didapat | Alasan berhenti |
|---|---|---|---|---|
| 1 | X, lewat Tweet Harvest | Sentimen pengguna | 183 tweet uji coba | Akun terkunci |
| 2 | API resmi X | Sentimen pengguna | Tidak ada, hanya rencana | Berbayar |
| 3 | Komentar YouTube | Sentimen pengguna | Tidak ada, skrip tidak pernah dijalankan | Aturan YouTube |
| 4 | GDELT | Nada pemberitaan | Tidak ada, permintaan ditolak | Batas permintaan |
| 5 | **CNBC Indonesia** | Nada pemberitaan | **Dipakai** | - |

## 1. X

Rencana awalnya adalah mencari tweet tentang rupiah dan dolar dengan Tweet Harvest, sesuai notebook dosen.

| Uji coba | Tweet unik | Dari pengguna dan sesuai topik |
|---|---|---|
| 14 Januari 2026 | 15 | 4 |
| 4 Juni 2026 | 40 | 27 |
| 9 September 2026 | 11 | 3 |
| 12–18 Januari 2026 | 100 | 27 |
| 7–13 September 2026 (terhenti) | 20 | 3 |

Tiga tweet muncul di dua pencarian, jadi jumlah tweet yang berbeda adalah 183. Pengelompokan ini dibuat Claude Code dan belum dicek Ilham.

- **Akun terkunci.** Pada pukul 17.07 WIB, X mengunci sementara akun yang dipakai, setelah 7 pencarian dalam sekitar 77 menit. Pengambilan penuh membutuhkan minimal 50 pencarian, jadi risikonya terlalu besar. Penelitian ini tidak berganti akun dan tidak mengakali pembatasan.
- **Tweet pengguna terlalu sedikit.** Pada hari sepi hanya ada 3–4 tweet pengguna yang sesuai topik. Sisanya berasal dari akun media, promosi, atau berbahasa asing.
- **API resmi tidak dipilih** karena berbayar, dengan perkiraan maksimal $35 untuk 7.000 tweet.

## 2. Komentar YouTube

YouTube Data API gratis dan resmi, dan skripnya sempat disiapkan. Namun, [aturan pengembang YouTube](https://developers.google.com/youtube/terms/developer-policies) tidak cocok dengan rancangan penelitian ini:

- Data tidak boleh dipakai untuk membuat metrik turunan. Skor sentimen mingguan kemungkinan besar termasuk di dalamnya.
- Data dari banyak channel tidak boleh digabungkan.
- Data hanya boleh disimpan 30 hari.

Program peneliti YouTube bisa menjadi jalan keluar, tetapi lama peninjauannya tidak diketahui dan berisiko melewati tenggat.

## 3. GDELT

[GDELT](https://www.gdeltproject.org/) adalah mesin pencari berita dunia yang gratis dan boleh dipakai untuk akademik. Pada pukul 19.22 dan 19.23 WIB, permintaan pertama ditolak dua kali karena batas permintaan. Data penuh membutuhkan 50 sampai 350 permintaan, jadi jalur ini dihentikan.

## 4. CNBC Indonesia, sumber yang dipakai

- Halaman [tag rupiah](https://www.cnbcindonesia.com/tag/rupiah) memuat berita yang jauh lebih lama dari Januari 2026, dan tanggal terbitnya bisa dibaca dari alamat berita.
- `robots.txt` situs itu mengizinkan semua halaman untuk program umum. Disclaimer-nya hanya mengizinkan pemakaian pribadi nonkomersial, jadi daftar judul tidak disebarkan.
- Yang diambil hanya judul, tanggal, kategori, dan alamat berita.
- Dosen menyetujui perubahan objeknya (disampaikan Ilham, 20 Desember 2026).

**Akibat pergantian ini:** yang diukur bukan lagi sentimen masyarakat, melainkan nada pemberitaan satu media. Judul penelitian, definisi label, dan batas minimal data per minggu ikut disesuaikan.

## Pelajaran untuk penelitian berikutnya

- Uji sumber data dengan sampel kecil dari beberapa waktu sebelum menetapkan judul.
- Baca aturan pemakaian sebelum menulis skrip.
- Tetapkan batas kelayakan data sebelum melihat hasilnya.

Rencana dan skrip lama bisa dilihat di riwayat git, commit `7746286`. Data tweet uji coba tidak pernah masuk git dan sudah dihapus permanen pada 20 Desember 2026.
