"""Tahap 2: menghitung perubahan kurs mingguan (variabel X) dari kurs JISDOR, Bank Indonesia.

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\02_kurs_mingguan.py

File asli hanya dibaca, tidak pernah diubah. Keluaran:
  data/kurs/jisdor.csv            kurs harian dengan tanggal dan angka yang sudah dirapikan
  hasil/tabel/kurs_mingguan.csv   kurs akhir minggu dan perubahannya
"""
import re
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
FILE_ASLI = ROOT / "data" / "kurs" / "Informasi Kurs Jisdor.xlsx"
FILE_HARIAN = ROOT / "data" / "kurs" / "jisdor.csv"
FILE_MINGGUAN = ROOT / "hasil" / "tabel" / "kurs_mingguan.csv"

MULAI = pd.Timestamp("2026-01-05")   # Senin, awal minggu 1
JUMLAH_MINGGU = 50

# Di file Bank Indonesia keduanya berupa teks: tanggal bulan/hari/tahun, angka dengan titik ribuan dan koma desimal.
# Bentuknya dicek ketat, karena "1/2/2026" bisa terbaca 1 Februari tanpa pesan error.
POLA_TANGGAL = re.compile(r"(\d{1,2}/\d{1,2}/\d{4}) 12:00:00 AM")
POLA_KURS = re.compile(r"\d{2}\.\d{3},\d{2}")


def baca_jisdor(file):
    lembar = load_workbook(file).active
    if [sel.value for sel in lembar[5][:3]] != ["NO", "Tanggal", "Kurs"]:
        raise ValueError("Susunan kolom berubah. Baris 5 seharusnya NO, Tanggal, Kurs.")
    baris = []
    for nomor, (_, tanggal, kurs) in enumerate(lembar.iter_rows(min_row=6, max_col=3, values_only=True), 6):
        cocok = POLA_TANGGAL.fullmatch(str(tanggal))
        if not cocok or not POLA_KURS.fullmatch(str(kurs)):
            raise ValueError(f"Baris {nomor} tidak sesuai format: {tanggal!r}, {kurs!r}")
        baris.append((pd.to_datetime(cocok[1], format="%m/%d/%Y"), float(kurs.replace(".", "").replace(",", "."))))
    df = pd.DataFrame(baris, columns=["tanggal", "kurs"])
    if df["tanggal"].duplicated().any() or not df["tanggal"].is_monotonic_increasing:
        raise ValueError("Ada tanggal ganda atau tidak urut.")
    if (df["tanggal"].dt.day_of_week > 4).any():
        raise ValueError("Ada kurs di akhir pekan. JISDOR hanya terbit pada hari kerja, jadi tanggalnya mungkin salah baca.")
    return df


def hitung_mingguan(harian):
    """Satu baris per minggu. Minggu tanpa kurs diberi tanda dan dibiarkan kosong, tidak diisi perkiraan."""
    sebelum = harian[harian["tanggal"] < MULAI]
    if sebelum.empty:
        raise ValueError("Tidak ada kurs sebelum 5 Januari 2026, jadi perubahan minggu 1 tidak bisa dihitung.")
    per_minggu = harian.groupby((harian["tanggal"] - MULAI).dt.days // 7 + 1)
    minggu = pd.RangeIndex(1, JUMLAH_MINGGU + 1, name="minggu")
    tabel = pd.DataFrame(index=minggu)
    tabel["mulai"] = [str((MULAI + pd.Timedelta(weeks=m - 1)).date()) for m in minggu]
    tabel["selesai"] = [str((MULAI + pd.Timedelta(weeks=m - 1, days=6)).date()) for m in minggu]
    tabel["hari_kurs"] = per_minggu.size().reindex(minggu, fill_value=0)
    tabel["tanggal_kurs_akhir"] = per_minggu["tanggal"].last().dt.strftime("%Y-%m-%d").reindex(minggu)
    tabel["kurs_akhir"] = per_minggu["kurs"].last().reindex(minggu)
    tabel["kurs_pembanding"] = tabel["kurs_akhir"].shift().astype(float)
    tabel.loc[1, "kurs_pembanding"] = sebelum["kurs"].iloc[-1]
    # Positif berarti satu dolar makin mahal, jadi rupiah melemah
    tabel["perubahan_kurs"] = (tabel["kurs_akhir"] - tabel["kurs_pembanding"]) / tabel["kurs_pembanding"] * 100
    tabel["tanda"] = ""
    tabel.loc[tabel["kurs_pembanding"].isna(), "tanda"] = "minggu sebelumnya tanpa kurs"
    tabel.loc[tabel["kurs_akhir"].isna(), "tanda"] = "tanpa kurs"
    return tabel.reset_index()


def main():
    if not FILE_ASLI.exists():
        print(f"BELUM ADA: {FILE_ASLI.name}. Unduh kurs JISDOR dari bi.go.id ke data/kurs/.")
        return 1
    harian = baca_jisdor(FILE_ASLI)
    mingguan = hitung_mingguan(harian)
    FILE_MINGGUAN.parent.mkdir(parents=True, exist_ok=True)
    harian.assign(tanggal=harian["tanggal"].dt.strftime("%Y-%m-%d")).to_csv(FILE_HARIAN, index=False, encoding="utf-8-sig")
    mingguan.round({"perubahan_kurs": 4}).to_csv(FILE_MINGGUAN, index=False, encoding="utf-8-sig")
    hari_kerja = pd.bdate_range(harian["tanggal"].min(), harian["tanggal"].max())
    print(f"{len(harian)} hari kurs, {harian['tanggal'].min().date()} sampai {harian['tanggal'].max().date()}. "
          f"Hari kerja tanpa kurs: {len(hari_kerja.difference(harian['tanggal']))}")
    print("Pembanding minggu 1:", harian.loc[harian["tanggal"] < MULAI, "tanggal"].max().date())
    bertanda = mingguan.loc[mingguan["tanda"] != "", "minggu"].tolist()
    print("Minggu yang diberi tanda:", bertanda or "tidak ada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
