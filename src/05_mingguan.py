"""Tahap 6: menghitung sentimen per minggu, lalu menggabungkannya dengan perubahan kurs.

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\05_mingguan.py

Jika berita tidak terkumpul sampai Januari, pakai minggu yang datanya lengkap saja, misalnya:
  .\\.venv\\Scripts\\python.exe src\\05_mingguan.py --dari 16
Jangan memasukkan minggu paling awal jika beritanya baru terambil sebagian.

Masukan:  data/bersih/judul_sentimen.csv dan hasil/tabel/kurs_mingguan.csv
Keluaran: data/bersih/data_mingguan.csv
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FOLDER_BERSIH = ROOT / "data" / "bersih"
FOLDER_TABEL = ROOT / "hasil" / "tabel"
LABEL = ["positif", "netral", "negatif"]
JUMLAH_MINGGU = 50
MIN_JUDUL = 20                   # sama dengan 02_cleaning.py, ditetapkan sebelum sentimen dihitung
MIN_MINGGU_LENGKAP = 30          # aturan cadangan di CLAUDE.md bagian 3, juga batas uji di 06_statistik.py


def cek_boleh_harian(file):
    """Analisis harian HANYA boleh jika data mingguan kurang dari 30 minggu lengkap (keputusan 21 Desember 2026).
    Minggu lengkap = punya perubahan kurs dan skor sentimen, sama seperti yang dihitung 06_statistik.py."""
    if not file.exists():
        raise ValueError("data_mingguan.csv belum ada. Jalankan 05_mingguan.py dulu, supaya terbukti datanya kurang dari 30 minggu lengkap.")
    lengkap = pd.read_csv(file, encoding="utf-8-sig").dropna(subset=["perubahan_kurs", "skor_sentimen"])
    if len(lengkap) >= MIN_MINGGU_LENGKAP:
        raise ValueError(f"data mingguan sudah {len(lengkap)} minggu lengkap (minimal {MIN_MINGGU_LENGKAP}). Analisis mingguan "
                         "yang dipakai, jadi analisis harian tidak dijalankan dan tidak dilaporkan.")
    return len(lengkap)


def gabung(judul, kurs, dari, sampai):
    asing = set(judul["sentimen"].fillna("kosong")) - set(LABEL)
    if asing:
        raise ValueError(f"judul_sentimen.csv berisi sentimen yang tidak dikenal: {', '.join(sorted(asing))}.")
    minggu = pd.RangeIndex(dari, sampai + 1, name="minggu")
    jumlah = pd.crosstab(judul["minggu"], judul["sentimen"]).reindex(index=minggu, columns=LABEL, fill_value=0)
    total = jumlah.sum(axis=1)
    # Minggu tanpa judul dibiarkan kosong. Jika diisi 0, artinya menjadi "positif dan negatif seimbang", padahal tidak ada datanya
    persen = jumlah.div(total.where(total > 0), axis=0) * 100
    kurs = kurs.set_index("minggu").reindex(minggu)

    tabel = kurs[["mulai", "selesai"]].copy()
    tabel["jumlah_judul"] = total
    for nama in LABEL:
        tabel[f"jumlah_{nama}"] = jumlah[nama]
    for nama in LABEL:
        tabel[f"persen_{nama}"] = persen[nama]
    tabel["skor_sentimen"] = persen["positif"] - persen["negatif"]
    tabel[["kurs_akhir", "perubahan_kurs"]] = kurs[["kurs_akhir", "perubahan_kurs"]]
    tanda_judul = ["tanpa judul" if n == 0 else f"judul kurang dari {MIN_JUDUL}" if n < MIN_JUDUL else "" for n in total]
    tabel["tanda"] = ["; ".join(t for t in dua if t) for dua in zip(tanda_judul, kurs["tanda"].fillna(""))]
    return tabel.reset_index()


def main(argumen=None):
    parser = argparse.ArgumentParser(description="Tahap 6: data mingguan")
    parser.add_argument("--dari", type=int, default=1, choices=range(1, JUMLAH_MINGGU + 1), metavar="MINGGU")
    parser.add_argument("--sampai", type=int, default=JUMLAH_MINGGU, choices=range(1, JUMLAH_MINGGU + 1), metavar="MINGGU")
    pilihan = parser.parse_args(argumen)
    try:
        judul = pd.read_csv(FOLDER_BERSIH / "judul_sentimen.csv", encoding="utf-8-sig")
        kurs = pd.read_csv(FOLDER_TABEL / "kurs_mingguan.csv", dtype={"tanda": str}, encoding="utf-8-sig")
        tabel = gabung(judul, kurs, pilihan.dari, pilihan.sampai)
        tabel.to_csv(FOLDER_BERSIH / "data_mingguan.csv", index=False, encoding="utf-8-sig")
    except FileNotFoundError as e:
        print(f"Berhenti: {Path(e.filename).name} belum ada.")
        return 1
    except ValueError as e:
        print(f"Berhenti: {e}")
        return 1
    except PermissionError as e:
        print(f"Berhenti: {Path(e.filename).name} sedang dibuka di program lain. Tutup dulu, lalu ulangi.")
        return 1
    lengkap = tabel[["perubahan_kurs", "skor_sentimen"]].notna().all(axis=1).sum()
    print(f"{lengkap} dari {len(tabel)} minggu punya kurs dan sentimen. {tabel['jumlah_judul'].sum()} judul dipakai dari {len(judul)}.")
    print("Cukup untuk analisis mingguan." if lengkap >= MIN_MINGGU_LENGKAP else
          f"Kurang dari {MIN_MINGGU_LENGKAP} minggu lengkap. Menurut aturan cadangan, pakai analisis harian (05_harian.py).")
    bertanda = tabel.loc[tabel["tanda"] != "", ["minggu", "jumlah_judul", "tanda"]]
    print(f"Minggu yang diberi tanda:\n{bertanda.to_string(index=False)}" if len(bertanda) else "Tidak ada minggu yang diberi tanda.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
