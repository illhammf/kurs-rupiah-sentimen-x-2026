# Rencana Tahap 1: Uji Coba Crawling

> **Untuk Claude Code:** kerjakan per tugas dengan skill superpowers:executing-plans. Status: Tugas 1 sampai 4 selesai kecuali pengisian token. Tugas 5 menunggu izin Ilham.

**Tujuan:** membuktikan Tweet Harvest berjalan di laptop ini, lalu mengukur apakah query, limit 40, dan tab LATEST layak dipakai untuk 250 tanggal.

**Cara:** satu skrip Python memanggil Tweet Harvest per tanggal, memeriksa hasilnya, dan mencatat status. Uji coba hanya 3 tanggal: 14 Januari, 4 Juni, 9 September 2026.

**Alat:** Python 3.12 (`.venv`), pandas, python-dotenv, Node v24, tweet-harvest 2.7.1.

**Acuan:** `CLAUDE.md` bagian 3, 4, 9, 10 dan `PROGRES.md` Tahap 1.

## Batasan

- Query tepat: `rupiah dolar since:YYYY-MM-DD until:YYYY-MM-DD`, `until` satu hari setelah `since`. Tanpa `lang:id` dan `-filter:links`.
- Versi tepat `tweet-harvest@2.7.1`, tab `LATEST`, limit 40.
- Maksimal 25 tanggal per sesi, jeda acak 30–60 detik.
- Token hanya dibaca dari `.env`, tidak pernah dicetak atau dicatat.
- File di `data/mentah/` tidak pernah ditimpa. Kolom ID dibaca sebagai teks.
- Tidak ada commit tanpa diminta.

## Temuan dari kode sumber Tweet Harvest 2.7.1

Dibaca dari paket npm, belum dijalankan.

| Perilaku | Akibat | Penanganan |
|---|---|---|
| Saat rate limit, alat menunggu 60 detik lalu mencoba lagi tanpa batas | Melanggar aturan "berhenti dan laporkan" | Baca output langsung, hentikan proses begitu ada tulisan rate limit |
| Token salah atau galat crawling tetap berakhir dengan exit code 0 | Kegagalan tampak seperti sukses | Status ditentukan dari output dan isi file |
| LATEST kosong, alat pindah ke TOP dan menulis ke file yang sama | Data tidak sebanding | Deteksi `trying "TOP" tab`, simpan dengan akhiran `_TOP` |
| "No tweets found" juga muncul saat halaman macet atau diblokir | Hari gagal tampak seperti hari sepi | Status `kosong` hanya jika alat juga mencoba pindah ke tab TOP |
| `created_at` ditulis dalam UTC | Jam bisa salah dibaca | Konversi ke WIB saat meringkas |
| Teks diambil dari `legacy.full_text` | Tweet panjang mungkin terpotong | Hitung teks yang berakhir dengan `…` |

**Dugaan bias yang harus diuji:** satu hari pencarian berakhir pukul 06.59 WIB hari berikutnya, dan LATEST mulai dari yang paling akhir. Jadi 40 tweet itu bisa saja semuanya dari dini hari sampai pagi, bukan dari jam kerja.

## Yang perlu diwaspadai

1. Rate limit di tengah jalan: file setengah jadi tidak boleh masuk `data/mentah/`.
2. Token kosong atau salah: berhenti dengan pesan jelas, sebelum tanggal berikutnya dicoba.
3. Alat macet tanpa output: dihentikan setelah 5 menit.
4. Skrip dijalankan dua kali: tanggal yang sudah ada dilewati.
5. ID tweet 19 digit: tidak boleh dibulatkan.

## File

| File | Isi |
|---|---|
| `requirements.txt` | Versi library utama |
| `src/01_crawling.py` | Crawling, pencatatan status, ringkasan uji coba |
| `tests/test_crawling.py` | Tes logika tanpa internet, memakai `unittest` bawaan Python |
| `data/mentah/tweet_YYYY-MM-DD.csv` | Hasil mentah |
| `data/mentah/log_crawling.csv` | Status tiap tanggal |
| `hasil/tabel/uji_coba_crawling.csv` | Ringkasan tiga tanggal |
| `data/bersih/uji_coba_akun.csv` | Daftar akun untuk ditinjau Ilham |

---

### Tugas 1: Menutup Tahap 0

- [ ] Ilham mengisi `X_AUTH_TOKEN=` di `.env` sendiri. Token tidak dikirim lewat chat.
- [x] Claude membuat `requirements.txt` berisi versi terpasang: pandas, numpy, scipy, statsmodels, scikit-learn, matplotlib, seaborn, wordcloud, Sastrawi, python-dotenv, ipykernel.
- [x] Cek: `.\.venv\Scripts\python.exe -m pip install --dry-run -r requirements.txt` hanya menampilkan "already satisfied".
- [ ] Cek: token terisi (hanya benar/salah yang ditampilkan) dan `git check-ignore .env` mengembalikan `.env`.

### Tugas 2: Logika skrip dan tesnya

Fungsi crawling sudah ada dan sudah diuji dengan alat tiruan di `notebook/analisis_kurs_sentimen_2026.ipynb` bagian 2B. Pindahkan ke skrip, lalu notebook mengimpornya supaya hanya ada satu versi.

**Antarmuka di `src/01_crawling.py`:**
- `buat_query(tanggal: date) -> str`
- `tentukan_status(output: str, jumlah_baris: int, habis_waktu: bool) -> str`
- `baca_csv(path: Path) -> pd.DataFrame` (semua kolom teks)
- `sudah_ada(tanggal: date, folder: Path) -> bool` (True jika ada file biasa atau `_TOP`. Tanggal `kosong` boleh diulang, sesuai Tahap 3)
- `ringkas(df: pd.DataFrame) -> dict`

Status dan urutan pemeriksaannya: `rate_limit`, `login_gagal`, `timeout`, `pindah_top`, `berhasil`, `kosong`, `gagal`. Hanya `berhasil`, `pindah_top`, dan `kosong` yang boleh lanjut ke tanggal berikutnya. Status lain menghentikan sesi.

- [x] Tulis tes lebih dulu. Skrip dimuat dengan `importlib` karena namanya diawali angka.

```python
buat_query(date(2026, 1, 31)) == "rupiah dolar since:2026-01-31 until:2026-02-01"
tentukan_status("exceeded the Twitter rate limit", 20, False) == "rate_limit"
tentukan_status("Invalid twitter auth token", 0, False) == "login_gagal"
tentukan_status("", 5, True) == "timeout"
tentukan_status('trying "TOP" tab... Got 12 tweets, done scrolling...', 12, False) == "pindah_top"
tentukan_status("Got 40 tweets, done scrolling...", 40, False) == "berhasil"
tentukan_status('trying "TOP" tab... No tweets found', 0, False) == "kosong"
tentukan_status("No tweets found for the search criteria", 0, False) == "gagal"
tentukan_status("TimeoutError", 0, False) == "gagal"
# id_str "2011234567890123457" tetap sama setelah baca_csv
# ringkas(): 2026-06-04T17:00:00Z dan 2026-06-04T23:30:00Z -> rentang_jam 6.5, jam akhir WIB 2026-06-05 06:30
# sudah_ada(): True untuk file biasa dan file _TOP
```

- [x] Jalankan `.\.venv\Scripts\python.exe -m unittest discover tests`: harus gagal karena fungsi belum ada.
- [x] Tulis fungsinya, jalankan lagi: semua harus lulus.

### Tugas 3: Menjalankan Tweet Harvest dari Python

**Antarmuka:**
- `jalankan_harvest(tanggal, token) -> tuple[str, bool]` mengembalikan output dan tanda habis waktu
- `crawl_tanggal(tanggal, token)` mengembalikan status, jumlah, dan output
- Perintah: `--tanggal 2026-01-14 ...`, `--cek`, `--ringkas`. Limit tetap 40 di skrip supaya sama untuk semua tanggal

Ketentuan:
- Output dibaca baris demi baris. Saat muncul rate limit atau lewat 300 detik, hanya proses yang dibuka skrip ini beserta turunannya yang dihentikan.
- Token disensor dari output sebelum ditampilkan.
- File dipindah dari `tweets-data/` ke `data/mentah/` hanya jika status `berhasil` atau `pindah_top`.
- Kolom log: `waktu_jalan, tanggal, query, limit, status, tab, jumlah_tweet, file, durasi_detik`.
- `--cek` menampilkan query dan tanggal yang akan dijalankan tanpa membuka X. Lebih dari 25 tanggal ditolak.

- [x] Tambah tes: daftar 26 tanggal ditolak, dan token tidak muncul di output yang sudah disensor.
- [x] Jalankan semua tes: harus lulus.
- [x] Jalankan `--cek` untuk 3 tanggal: tampil 3 query yang benar, tanpa crawling.

### Tugas 4: Memastikan alat terpasang, tanpa membuka X

- [x] Jalankan `npx -y tweet-harvest@2.7.1 --version`. Harus tampil `2.7.1`. Langkah ini mengunduh alat dan Chromium.
- [x] Jika Chromium tidak ikut terpasang, jalankan `npx -y playwright@1.41.1 install chromium`.
- [x] Jika gagal karena Node v24, laporkan ke Ilham dan usulkan Node v22. Jangan mengganti versi Node tanpa izin.

### Tugas 5: ⛔ Uji coba crawling, hanya setelah Ilham mengizinkan

- [ ] Jalankan 14 Januari saja. Periksa status, jumlah baris, kolom, dan isi beberapa tweet.
- [ ] Jika `berhasil`, lanjutkan 4 Juni dan 9 September dengan jeda 30–60 detik.
- [ ] Jika rate limit, login gagal, atau verifikasi: berhenti dan laporkan.

### Tugas 6: Mengukur hasil dan mengambil keputusan

- [ ] `--ringkas` menulis `hasil/tabel/uji_coba_crawling.csv` dengan kolom: tanggal, tab, jumlah tweet, jumlah unik, jumlah `lang` in/id, jam awal dan akhir (WIB), rentang jam, jumlah teks terpotong, proporsi dugaan media.
- [ ] Skrip juga menulis `data/bersih/uji_coba_akun.csv`: username, jumlah tweet, dugaan media, dan kolom keputusan kosong. Dugaan dibuat dari kata pada username (misalnya "news", "com", "tv"), jadi hanya perkiraan. Ilham menentukan keputusan akhirnya.
- [ ] Catat angkanya di `HASIL.md`, perbarui `PROGRES.md`.

| Hasil ukur | Usulan |
|---|---|
| Rentang minimal 6 jam di semua tanggal dan perkiraan tweet bersih minimal 20 | Pakai rancangan sekarang |
| Rentang kurang dari 6 jam | Bandingkan pilihan A, B, dan C di `PROGRES.md`. Jangan langsung memakai 4 jendela per hari |
| Perkiraan tweet bersih kurang dari 20 | Naikkan limit |
| Tab pindah ke TOP | Bahas dulu, jangan dicampur dengan LATEST |

- [ ] ⛔ Ilham menyetujui query, limit, dan pembagian jam. Tahap 1 selesai.
