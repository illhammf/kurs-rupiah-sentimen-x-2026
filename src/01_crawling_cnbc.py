"""Tahap 1 dan 3: mengambil judul berita CNBC Indonesia dengan tag "rupiah".

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --halaman 1 175 350    ambil halaman uji
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --penuh                ambil semua sampai 5 Januari 2026
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --penuh --sampai-halaman 152
                                                       berhenti di halaman 152, tanpa mengambil ulang halaman terbaru
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --penuh --sampai-halaman 242 --ambil-ulang
                                                       sesi terakhir: setelah batas atau 5 Januari, ambil ulang halaman terbaru
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --ringkas              ringkas hasil uji coba

Yang diambil hanya judul, tanggal terbit, kategori, dan URL. Isi berita tidak dibuka.
"""
import argparse
import random
import re
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
FILE_HASIL = ROOT / "data" / "uji_coba_cnbc" / "judul.csv"
FOLDER_MENTAH = ROOT / "data" / "mentah" / "cnbc"     # hasil penuh, satu file per halaman
FILE_TABEL = ROOT / "hasil" / "tabel" / "uji_coba_cnbc.csv"
ALAMAT = "https://www.cnbcindonesia.com/tag/rupiah"
JEDA = 10                        # detik antarhalaman untuk --halaman
MAKS_HALAMAN = 3                 # untuk --halaman, yang hanya dipakai saat uji coba

# Aturan Ilham untuk --penuh (21 Desember 2026), supaya lebih ringan bagi situs
JEDA_PENUH = (60, 90)            # detik, acak
ISTIRAHAT_SETIAP = 25            # halaman. Setiap kali juga ditulis ringkasan ke log
LAMA_ISTIRAHAT = 15 * 60
JEDA_PUTUS = 10 * 60             # menunggu sebelum satu-satunya percobaan ulang
MAKS_PUTUS = 2                   # dalam satu sesi (satu kali skrip dijalankan). Sesering ini bisa berarti situs memang menolak
MAKS_ULANG = 5                   # halaman terbaru yang diambil ulang di akhir, karena berita baru terus muncul
AWAL_PERIODE = "2026-01-05 00:00:00"
BATAS_PENGAMAN = 320             # perkiraan akhir di halaman 231, jadi lebih dari ini berarti ada yang salah

# Contoh URL: cnbcindonesia.com/market/20261218150508-17-795425/judul-berita
POLA_URL = re.compile(r"cnbcindonesia\.com/[^/]+/(\d{14})-\d+-(\d+)/")
POLA_VERIFIKASI = re.compile(r"captcha|just a moment|access denied|verify you are human", re.IGNORECASE)
# Judul tanpa kata-kata ini hampir pasti bukan tentang kurs, misalnya berita IHSG
POLA_TOPIK = r"rupiah|dolar|dollar|usd|mata uang|kurs"


class Ditolak(Exception):
    """Situs menjawab dengan penolakan atau verifikasi. Tidak pernah dicoba ulang."""


class KoneksiPutus(Ditolak):
    """Koneksi ditutup atau gagal tanpa jawaban. Boleh dicoba ulang satu kali."""


def unduh(nomor):
    try:
        jawaban = requests.get(ALAMAT, params={"page": nomor}, timeout=30)
    except requests.RequestException as galat:
        raise KoneksiPutus(f"koneksi putus: {str(galat)[:150]}") from None
    if jawaban.status_code != 200:
        raise Ditolak(f"HTTP {jawaban.status_code}")
    if POLA_VERIFIKASI.search(jawaban.content.decode("utf-8", "replace")):
        raise Ditolak("muncul halaman verifikasi")
    return jawaban.content


def baca_halaman(isi, nomor):
    """Ubah HTML satu halaman menjadi daftar baris."""
    baris = []
    for artikel in BeautifulSoup(isi, "html.parser").select("article"):
        tautan, judul = artikel.find("a", href=POLA_URL), artikel.find("h2")
        if not tautan or not judul:
            continue
        # Halaman hanya menampilkan "2 hari yang lalu", jadi waktu lengkapnya diambil dari URL (WIB)
        waktu, id_berita = POLA_URL.search(tautan["href"]).groups()
        kategori = artikel.find("span", class_="uppercase")
        baris.append({
            "halaman": nomor, "id_berita": id_berita, "judul": judul.get_text(" ", strip=True),
            "tanggal_terbit": str(datetime.strptime(waktu, "%Y%m%d%H%M%S")),
            "kategori": kategori.get_text(strip=True) if kategori else "", "url": tautan["href"],
        })
    return baris


def baca_csv(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def simpan(baris):
    FILE_HASIL.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(baris).to_csv(FILE_HASIL, index=False, encoding="utf-8-sig")


def ambil(daftar_halaman):
    semua = []
    for i, nomor in enumerate(daftar_halaman):
        if i > 0:
            time.sleep(JEDA)
        try:
            baris = baca_halaman(unduh(nomor), nomor)
            if not baris:
                raise Ditolak("tidak ada judul yang terbaca")
        except Ditolak as galat:
            print(f"Berhenti di halaman {nomor}: {galat}. Tidak dicoba ulang.")
            return False
        print(f"Halaman {nomor}: {len(baris)} judul")
        semua += baris
    simpan(semua)
    return True


def catat_log(nomor, status, jumlah=0, artikel=0):
    file_log = FOLDER_MENTAH / "log.csv"
    baru = not file_log.exists()
    pd.DataFrame([{"waktu_jalan": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "halaman": nomor, "status": status,
                   "judul_terbaca": jumlah, "artikel_di_halaman": artikel,   # berbeda = ada judul yang terlewat
                   }]).to_csv(file_log, mode="a", index=False, header=baru, encoding="utf-8-sig" if baru else "utf-8")


def putus_sesi(sejak):
    """Berapa kali koneksi ditutup sejak sesi ini dimulai, dihitung dari log."""
    file_log = FOLDER_MENTAH / "log.csv"
    if not file_log.exists():
        return 0
    log = baca_csv(file_log)
    baru = pd.to_datetime(log["waktu_jalan"]) >= sejak
    return int((log["status"].str.startswith("koneksi putus") & baru).sum())


def unduh_sabar(nomor, sejak):
    """Jika koneksi ditutup: tunggu 10 menit, lalu coba satu kali lagi. Yang kedua dalam satu sesi tidak diulang."""
    try:
        return unduh(nomor)
    except KoneksiPutus as galat:
        if putus_sesi(sejak) + 1 >= MAKS_PUTUS:
            raise
        catat_log(nomor, str(galat))
        print(f"Halaman {nomor}: {galat}. Diulang sekali setelah {JEDA_PUTUS // 60} menit.", flush=True)
        time.sleep(JEDA_PUTUS)
        return unduh(nomor)


def ambil_penuh(sampai=None, ulang=None):
    """Ambil dari halaman 1 sampai seluruh isi halaman terbit sebelum 5 Januari 2026, lalu ulangi halaman terbaru.

    Setiap halaman langsung disimpan. Jika terhenti, jalankan lagi (hanya dengan izin Ilham): halaman yang sudah ada dilewati.
    Dengan `sampai`, pengambilan berhenti di halaman itu. Halaman terbaru hanya diambil ulang jika `ulang` benar,
    yaitu di sesi terakhir. Tanpa `sampai`, halaman terbaru selalu diambil ulang.
    """
    ulang = sampai is None if ulang is None else ulang
    FOLDER_MENTAH.mkdir(parents=True, exist_ok=True)
    sejak = datetime.now().replace(microsecond=0)
    jumlah_diminta, tertua, terakhir = 0, None, None

    def ambil_halaman(nomor, akhiran=""):
        nonlocal jumlah_diminta, tertua, terakhir
        file = FOLDER_MENTAH / f"halaman_{nomor:03d}{akhiran}.csv"
        if file.exists():
            return baca_csv(file)
        if jumlah_diminta and jumlah_diminta % ISTIRAHAT_SETIAP == 0:
            print(f"Istirahat {LAMA_ISTIRAHAT // 60} menit.", flush=True)
            time.sleep(LAMA_ISTIRAHAT)
        elif jumlah_diminta:
            time.sleep(random.uniform(*JEDA_PENUH))
        jumlah_diminta += 1
        isi = unduh_sabar(nomor, sejak)
        df = pd.DataFrame(baca_halaman(isi, nomor))
        if df.empty:
            raise Ditolak("tidak ada judul yang terbaca")
        df.to_csv(file, index=False, encoding="utf-8-sig")
        catat_log(nomor, "berhasil", len(df), isi.count(b"<article"))
        print(f"Halaman {nomor}: {len(df)} judul, {df['tanggal_terbit'].min()} sampai {df['tanggal_terbit'].max()}", flush=True)
        if not akhiran:
            terakhir, tertua = nomor, min(filter(None, [tertua, df["tanggal_terbit"].min()]))
        if jumlah_diminta % ISTIRAHAT_SETIAP == 0:
            tulis_ringkasan(f"{jumlah_diminta} halaman sesi ini")
        return df

    def tulis_ringkasan(keterangan):
        if terakhir:
            catat_log(terakhir, f"ringkasan {keterangan}: halaman terakhir {terakhir}, terbit tertua {tertua}")
            print(f"Ringkasan {keterangan}: halaman terakhir {terakhir}, terbit tertua {tertua}", flush=True)

    url_lama, bersambung = set(), False
    try:
        for nomor in range(1, min(sampai or BATAS_PENGAMAN, BATAS_PENGAMAN) + 1):
            df = ambil_halaman(nomor)
            url_lama |= set(df["url"])
            if df["tanggal_terbit"].max() < AWAL_PERIODE:
                print(f"Halaman {nomor} seluruhnya lebih lama dari 5 Januari 2026.", flush=True)
                break
        else:
            if not sampai:
                print(f"Berhenti: sudah {BATAS_PENGAMAN} halaman, tetapi 5 Januari belum terlewati.")
                return False
            print(f"Selesai sampai halaman {nomor}, batas sesi ini.", flush=True)
        if not ulang:
            tulis_ringkasan("akhir")
            print("Halaman terbaru tidak diambil ulang di sesi ini.", flush=True)
            return True
        print("Halaman terbaru diambil ulang.", flush=True)
        # Disimpan di file terpisah, karena data mentah tidak boleh diubah. URL ganda dibuang saat cleaning.
        # Berhenti di halaman pertama yang memuat berita lama: di situ data baru sudah bersambung dengan yang lama
        for nomor in range(1, MAKS_ULANG + 1):
            if set(ambil_halaman(nomor, "_ulang")["url"]) & url_lama:
                bersambung = True
                break
    except Ditolak as galat:
        catat_log(nomor, str(galat))
        print(f"Berhenti di halaman {nomor}: {galat}", flush=True)
        if putus_sesi(sejak) >= MAKS_PUTUS:
            print(f"Koneksi sudah ditutup {MAKS_PUTUS} kali dalam sesi ini. Jangan dilanjutkan tanpa izin Ilham.", flush=True)
        tulis_ringkasan("akhir")
        return False
    if not bersambung:
        print(f"Perhatian: setelah {MAKS_ULANG} halaman belum bersambung, mungkin ada berita terbaru yang terlewat.", flush=True)
    tulis_ringkasan("akhir")
    print("Selesai.", flush=True)
    return True


def judul_ganda(df):
    return int(df["judul"].str.lower().duplicated().sum())


def ringkas(df):
    df = df.assign(luar=~df["judul"].str.contains(POLA_TOPIK, case=False))
    return df.groupby("halaman", sort=False).agg(
        judul=("judul", "size"), paling_awal=("tanggal_terbit", "min"), paling_akhir=("tanggal_terbit", "max"),
        di_luar_topik=("luar", "sum")).reset_index()


def perkirakan_halaman(tabel, target="2026-01-05"):
    """Perkiraan halaman yang memuat tanggal target, dari laju berita sebelum dan sesudahnya."""
    nomor = tabel["halaman"].astype(int).tolist()
    waktu = pd.to_datetime(tabel["paling_akhir"]).tolist()
    target = pd.Timestamp(target)
    i = next(i for i, w in enumerate(waktu) if w < target)   # halaman uji pertama yang lebih lama dari target
    jarak = (waktu[i - 1] - target).days
    laju = [(nomor[j] - nomor[j - 1]) / (waktu[j - 1] - waktu[j]).days for j in (i, i - 1)]   # halaman per hari
    return sorted(round(nomor[i - 1] + jarak * x) for x in laju)


def main(argumen=None):
    parser = argparse.ArgumentParser(description="Mengambil judul berita rupiah dari CNBC Indonesia.")
    parser.add_argument("--halaman", nargs="+", type=int, help=f"nomor halaman, maksimal {MAKS_HALAMAN}")
    parser.add_argument("--penuh", action="store_true", help="ambil semua halaman sampai 5 Januari 2026")
    parser.add_argument("--sampai-halaman", type=int, help="dengan --penuh: berhenti di halaman ini, tanpa mengambil ulang halaman terbaru")
    parser.add_argument("--ambil-ulang", action="store_true",
                        help=f"dengan --sampai-halaman: tetap ambil ulang halaman terbaru, maksimal {MAKS_ULANG}, sampai bersambung")
    parser.add_argument("--ringkas", action="store_true", help="ringkas hasil uji coba")
    pilihan = parser.parse_args(argumen)
    if pilihan.ringkas:
        if not FILE_HASIL.exists():
            print("BELUM ADA hasil uji coba CNBC.")
            return 1
        df = baca_csv(FILE_HASIL)
        tabel = ringkas(df)
        FILE_TABEL.parent.mkdir(parents=True, exist_ok=True)
        tabel.to_csv(FILE_TABEL, index=False, encoding="utf-8-sig")
        print(tabel.to_string(index=False))
        print(f"Judul ganda: {judul_ganda(df)}. Perkiraan halaman 5 Januari 2026: {perkirakan_halaman(tabel)}")
        return 0
    if pilihan.penuh:
        return 0 if ambil_penuh(pilihan.sampai_halaman, pilihan.ambil_ulang or None) else 1
    if not pilihan.halaman:
        parser.error("sebutkan --penuh, --halaman, atau --ringkas")
    if len(pilihan.halaman) > MAKS_HALAMAN:
        parser.error(f"--halaman hanya untuk uji coba, maksimal {MAKS_HALAMAN} halaman")
    return 0 if ambil(pilihan.halaman) else 1


if __name__ == "__main__":
    sys.exit(main())
