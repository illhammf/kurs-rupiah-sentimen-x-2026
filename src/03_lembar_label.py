"""Tahap 5: membuat lembar pelabelan manual untuk Ilham dan pelabel kedua.

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\03_lembar_label.py

Keluaran di data/bersih/:
  label_ilham.xlsx     400 judul acak dari semua minggu
  label_pelabel2.xlsx  100 judul dari 400 itu, dengan nomor yang sama
  kunci_label.csv      pasangan nomor dan berita. Jangan dibuka saat melabeli
"""
import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

FOLDER = Path(__file__).resolve().parents[1] / "data" / "bersih"
JUMLAH, JUMLAH_PELABEL2 = 400, 100
# Maknanya sudah dibahas dengan Ilham saat uji coba, jadi labelnya tidak lagi murni penilaian sendiri
SUDAH_DIBAHAS = ["795296", "795351"]


def ambil_merata(df, jumlah):
    """Ambil acak bergiliran: satu judul dari tiap minggu, lalu putaran berikutnya, sampai cukup."""
    acak = df.sample(frac=1, random_state=42)
    giliran = acak.groupby("minggu").cumcount()
    return acak.loc[giliran.sort_values(kind="stable").index].head(jumlah)


def pilih_sampel(bersih):
    sampel = ambil_merata(bersih[~bersih["id_berita"].isin(SUDAH_DIBAHAS)], JUMLAH)
    # Diacak lagi supaya urutan nomor tidak menunjukkan minggunya
    sampel = sampel.sample(frac=1, random_state=42).reset_index(drop=True)
    sampel.insert(0, "no", range(1, len(sampel) + 1))
    kedua = ambil_merata(sampel, JUMLAH_PELABEL2)
    return sampel.assign(pelabel2=sampel["no"].isin(kedua["no"]).map({True: "ya", False: ""}))


def tulis_excel(sampel, file):
    # Tanggal, kurs mingguan, dan skor kamus sengaja tidak ada, supaya tidak memengaruhi penilaian
    buku = Workbook()
    lembar = buku.active
    lembar.title = "label"
    lembar.append(["no", "judul", "label", "ragu"])
    for no, judul in zip(sampel["no"], sampel["judul"]):
        lembar.append([no, judul])
    akhir = lembar.max_row
    for kolom, pilihan in [("C", "positif,netral,negatif,buang"), ("D", "ya")]:
        aturan = DataValidation(type="list", formula1=f'"{pilihan}"', allow_blank=True, showErrorMessage=True,
                                errorTitle="Pilihan salah", error=f"Pilih salah satu: {pilihan}")
        aturan.add(f"{kolom}2:{kolom}{akhir}")
        lembar.add_data_validation(aturan)
    for kolom, lebar in [("A", 6), ("B", 95), ("C", 12), ("D", 8)]:
        lembar.column_dimensions[kolom].width = lebar
    for sel in lembar[1]:
        sel.font = Font(bold=True)
    for (sel,) in lembar[f"B2:B{akhir}"]:
        sel.alignment = Alignment(wrap_text=True, vertical="top")
    lembar.freeze_panes = "A2"
    buku.save(file)


def main():
    tujuan = [FOLDER / nama for nama in ("label_ilham.xlsx", "label_pelabel2.xlsx", "kunci_label.csv")]
    ada = [f.name for f in tujuan if f.exists()]
    if ada:
        print(f"Berhenti: {', '.join(ada)} sudah ada dan tidak ditimpa, supaya label yang sudah diisi tidak hilang.")
        return 1
    bersih = pd.read_csv(FOLDER / "judul_bersih.csv", dtype={"id_berita": str}, encoding="utf-8-sig")
    sampel = pilih_sampel(bersih)
    kedua = sampel[sampel["pelabel2"] == "ya"]
    tulis_excel(sampel, tujuan[0])
    tulis_excel(kedua, tujuan[1])
    sampel[["no", "id_berita", "pelabel2"]].to_csv(tujuan[2], index=False, encoding="utf-8-sig")
    per_minggu = sampel["minggu"].value_counts()
    print(f"{len(sampel)} judul dari {len(per_minggu)} minggu ({per_minggu.min()}-{per_minggu.max()} per minggu), "
          f"{len(kedua)} di antaranya untuk pelabel kedua.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
