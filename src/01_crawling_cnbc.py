"""Uji coba sumber baru: judul berita CNBC Indonesia dengan tag "rupiah".

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --halaman 1 175 350    ambil halaman uji
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --ringkas              ringkas hasilnya

Yang diambil hanya judul, tanggal terbit, kategori, dan URL. Isi berita tidak dibuka.
"""
import argparse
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
FILE_TABEL = ROOT / "hasil" / "tabel" / "uji_coba_cnbc.csv"
ALAMAT = "https://www.cnbcindonesia.com/tag/rupiah"
JEDA = 10                        # detik antarhalaman, supaya tidak membebani situs
MAKS_HALAMAN = 3                 # izin saat ini hanya uji coba, bukan pengambilan data penuh

# Contoh URL: cnbcindonesia.com/market/20261218150508-17-795425/judul-berita
POLA_URL = re.compile(r"cnbcindonesia\.com/[^/]+/(\d{14})-\d+-(\d+)/")
POLA_VERIFIKASI = re.compile(r"captcha|just a moment|access denied|verify you are human", re.IGNORECASE)
# Judul tanpa kata-kata ini hampir pasti bukan tentang kurs, misalnya berita IHSG
POLA_TOPIK = r"rupiah|dolar|dollar|usd|mata uang|kurs"


class Ditolak(Exception):
    pass


def unduh(nomor):
    try:
        jawaban = requests.get(ALAMAT, params={"page": nomor}, timeout=30)
    except requests.RequestException as galat:
        raise Ditolak(f"koneksi gagal ({type(galat).__name__})") from None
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
    if not pilihan.halaman:
        parser.error("sebutkan --halaman atau --ringkas")
    if len(pilihan.halaman) > MAKS_HALAMAN:
        parser.error(f"izin saat ini hanya {MAKS_HALAMAN} halaman uji")
    return 0 if ambil(pilihan.halaman) else 1


if __name__ == "__main__":
    sys.exit(main())
