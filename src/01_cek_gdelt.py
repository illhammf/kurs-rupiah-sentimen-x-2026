"""Cek kelayakan GDELT DOC 2.0 API: 3 permintaan saja, sesuai docs/rencana-gdelt.md.

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\01_cek_gdelt.py            lihat permintaannya saja, tanpa internet
  .\\.venv\\Scripts\\python.exe src\\01_cek_gdelt.py --ambil    kirim permintaan (perlu izin Ilham)

Jawaban asli disimpan apa adanya di data/uji_coba_gdelt/.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlencode

FOLDER = Path(__file__).resolve().parents[1] / "data" / "uji_coba_gdelt"
ALAMAT = "https://api.gdeltproject.org/api/v2/doc/doc?"
# "dollar", bukan "dolar", karena GDELT mencari di terjemahan bahasa Inggris
QUERY = "rupiah dollar sourcelang:indonesian"
JEDA = 15                        # detik antarpermintaan, izinnya minimal 10
JEDA_DITOLAK = 60

# Waktu dalam UTC. Satu minggu = Senin 00.00 WIB sampai Minggu 23.59 WIB
PERMINTAAN = {
    "jumlah_harian_2026": {"mode": "timelinevolraw", "startdatetime": "20260101000000", "enddatetime": "20261220165959"},
    "judul_2026-01-12": {"mode": "artlist", "maxrecords": 250, "sort": "dateasc",
                         "startdatetime": "20260111170000", "enddatetime": "20260118165959"},
    "judul_2026-12-14": {"mode": "artlist", "maxrecords": 250, "sort": "dateasc",
                         "startdatetime": "20261213170000", "enddatetime": "20261220165959"},
}


def buat_alamat(parameter):
    sekarang = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    akhir = min(parameter["enddatetime"], sekarang)   # jangan meminta waktu yang belum terjadi
    return ALAMAT + urlencode({"query": QUERY, "format": "json", **parameter, "enddatetime": akhir}, quote_via=quote)


def minta(alamat):
    """Satu permintaan. Hasil: (status, isi asli)."""
    try:
        with urllib.request.urlopen(alamat, timeout=60) as jawaban:
            isi = jawaban.read()
    except urllib.error.HTTPError as galat:
        return ("ditolak" if galat.code == 429 else "gagal"), galat.read()
    except OSError as galat:     # internet putus atau waktu habis
        return "gagal", str(galat).encode()
    # GDELT bisa mengirim pesan galat sebagai teks biasa, jadi isinya yang diperiksa
    if b"limit requests" in isi.lower():
        return "ditolak", isi
    try:
        data = json.loads(isi, strict=False)
    except ValueError:
        return "gagal", isi
    return ("berhasil" if data.get("articles") or data.get("timeline") else "kosong"), isi


def ambil():
    FOLDER.mkdir(parents=True, exist_ok=True)
    boleh_ulang = True           # satu percobaan ulang untuk seluruh batch, bukan per permintaan
    for i, (nama, parameter) in enumerate(PERMINTAAN.items()):
        if i > 0:
            time.sleep(JEDA)
        status, isi = minta(buat_alamat(parameter))
        if status == "ditolak" and boleh_ulang:
            print(f"{nama}: ditolak, menunggu {JEDA_DITOLAK} detik untuk satu percobaan ulang")
            boleh_ulang = False
            time.sleep(JEDA_DITOLAK)
            status, isi = minta(buat_alamat(parameter))
        print(f"{nama}: {status}, {len(isi)} byte")
        if status in {"ditolak", "gagal"}:
            print(f"Berhenti. Pesan: {isi[:300].decode('utf-8', 'replace')}")
            return False
        waktu = datetime.now().strftime("%Y%m%d-%H%M%S")   # supaya jawaban lama tidak tertimpa
        (FOLDER / f"{nama}_{waktu}.json").write_bytes(isi)
    return True


def main(argumen=None):
    parser = argparse.ArgumentParser(description="Cek kelayakan GDELT.")
    parser.add_argument("--ambil", action="store_true", help="kirim 3 permintaan ke GDELT")
    if parser.parse_args(argumen).ambil:
        return 0 if ambil() else 1
    for nama, parameter in PERMINTAAN.items():
        print(f"{nama}\n  {buat_alamat(parameter)}")
    print("Hanya pengecekan. GDELT tidak dihubungi.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
