"""Tahap 1 dan 3: mengambil judul berita CNBC Indonesia dengan tag "rupiah".

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --halaman 1 175 350    ambil halaman uji
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --penuh                ambil semua sampai 5 Januari 2026
  .\\.venv\\Scripts\\python.exe src\\01_crawling_cnbc.py --ringkas              ringkas hasil uji coba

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
FOLDER_MENTAH = ROOT / "data" / "mentah" / "cnbc"     # hasil penuh, satu file per halaman
FILE_TABEL = ROOT / "hasil" / "tabel" / "uji_coba_cnbc.csv"
ALAMAT = "https://www.cnbcindonesia.com/tag/rupiah"
JEDA = 10                        # detik antarhalaman, supaya tidak membebani situs
JEDA_PUTUS = 60
MAKS_PUTUS = 5                   # lebih sering dari ini bisa berarti situs memang menolak
MAKS_HALAMAN = 3                 # untuk --halaman, yang hanya dipakai saat uji coba
AWAL_PERIODE = "2026-01-05 00:00:00"
BATAS_PENGAMAN = 320             # perkiraan akhir di halaman 231, jadi lebih dari ini berarti ada yang salah

# Contoh URL: cnbcindonesia.com/market/20261218150508-17-795425/judul-berita
POLA_URL = re.compile(r"cnbcindonesia\.com/[^/]+/(\d{14})-\d+-(\d+)/")
POLA_VERIFIKASI = re.compile(r"captcha|just a moment|access denied|verify you are human", re.IGNORECASE)
# Judul tanpa kata-kata ini hampir pasti bukan tentang kurs, misalnya berita IHSG
POLA_TOPIK = r"rupiah|dolar|dollar|usd|mata uang|kurs"


class Ditolak(Exception):
    """Situs menolak, meminta verifikasi, atau menutup koneksi. Tidak pernah dicoba ulang."""


class KoneksiPutus(Ditolak):
    """Situs tidak terhubung sama sekali, misalnya internet laptop terputus sesaat."""


def unduh(nomor):
    try:
        jawaban = requests.get(ALAMAT, params={"page": nomor}, timeout=30)
    except requests.RequestException as galat:
        # "Connection aborted" berarti sudah terhubung, lalu server menutupnya. Bisa jadi itu penolakan
        if "Connection aborted" in str(galat):
            raise Ditolak(f"koneksi ditutup oleh server: {str(galat)[:150]}") from None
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


def ambil_penuh():
    """Ambil dari halaman 1 sampai seluruh isi halaman terbit sebelum 5 Januari 2026.

    Setiap halaman langsung disimpan. Jika terhenti, jalankan lagi: halaman yang sudah ada dilewati.
    """
    FOLDER_MENTAH.mkdir(parents=True, exist_ok=True)
    sudah_meminta, jumlah_putus = False, 0
    for nomor in range(1, BATAS_PENGAMAN + 1):
        file = FOLDER_MENTAH / f"halaman_{nomor:03d}.csv"
        if file.exists():
            df = baca_csv(file)
        else:
            if sudah_meminta:
                time.sleep(JEDA)
            sudah_meminta = True
            try:
                try:
                    isi = unduh(nomor)
                except KoneksiPutus as galat:
                    jumlah_putus += 1
                    if jumlah_putus > MAKS_PUTUS:
                        raise
                    catat_log(nomor, str(galat))
                    print(f"Halaman {nomor}: {galat}. Diulang sekali setelah {JEDA_PUTUS} detik.", flush=True)
                    time.sleep(JEDA_PUTUS)
                    isi = unduh(nomor)
                df = pd.DataFrame(baca_halaman(isi, nomor))
                if df.empty:
                    raise Ditolak("tidak ada judul yang terbaca")
            except Ditolak as galat:
                catat_log(nomor, str(galat))
                print(f"Berhenti di halaman {nomor}: {galat}", flush=True)
                return False
            df.to_csv(file, index=False, encoding="utf-8-sig")
            catat_log(nomor, "berhasil", len(df), isi.count(b"<article"))
            print(f"Halaman {nomor}: {len(df)} judul, paling lama {df['tanggal_terbit'].min()}", flush=True)
        if df["tanggal_terbit"].max() < AWAL_PERIODE:
            print("Selesai: seluruh isi halaman ini lebih lama dari 5 Januari 2026.", flush=True)
            return True
    print(f"Berhenti: sudah {BATAS_PENGAMAN} halaman, tetapi 5 Januari belum terlewati.")
    return False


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
        return 0 if ambil_penuh() else 1
    if not pilihan.halaman:
        parser.error("sebutkan --penuh, --halaman, atau --ringkas")
    if len(pilihan.halaman) > MAKS_HALAMAN:
        parser.error(f"--halaman hanya untuk uji coba, maksimal {MAKS_HALAMAN} halaman")
    return 0 if ambil(pilihan.halaman) else 1


if __name__ == "__main__":
    sys.exit(main())
