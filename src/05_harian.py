"""Cadangan Tahap 6: data harian. Dipakai HANYA jika data mingguan kurang dari 30 minggu lengkap (CLAUDE.md bagian 3).
Jika data_mingguan.csv sudah mencapai 30 minggu lengkap, skrip ini menolak berjalan.

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\05_harian.py
  .\\.venv\\Scripts\\python.exe src\\05_harian.py --dari 2026-08-20 --sampai 2026-12-18
Lalu uji statistiknya, dengan aturan dan kode yang sama seperti analisis mingguan:
  .\\.venv\\Scripts\\python.exe src\\06_statistik.py --harian --periksa
  .\\.venv\\Scripts\\python.exe src\\06_statistik.py --harian --uji --linear ya --pencilan tidak

Aturan (ditetapkan sebelum sentimen dihitung):
- Satu baris = satu hari kerja, Senin sampai Jumat.
- X = perubahan kurs JISDOR dari hari kerja sebelumnya (%). Positif berarti rupiah melemah.
  Jika hari itu atau hari kerja sebelumnya tidak punya kurs, X dikosongkan dan diberi tanda, sama seperti aturan mingguan.
- Y = % positif - % negatif dari judul yang terbit pada tanggal itu (WIB).
- Judul yang terbit Sabtu atau Minggu tidak dipakai, karena tidak ada kurs pada hari itu. Jumlahnya dilaporkan.
- Hari dengan kurang dari 4 judul diberi tanda (batas mingguan 20 judul dibagi 5 hari kerja).
- Secara bawaan, tanggal pertama di data tidak dipakai, karena halaman terakhir yang diambil biasanya hanya memuat sebagian hari itu.

Masukan:  data/bersih/judul_sentimen.csv dan file Excel JISDOR di data/kurs/
Keluaran: data/bersih/data_harian.csv
"""
import argparse
import importlib.util
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def muat_skrip(nama):
    # Fungsi diambil dari skrip lain supaya hanya ada satu versi. Nama filenya diawali angka, jadi tidak bisa memakai "import" biasa
    spek = importlib.util.spec_from_file_location(nama, ROOT / "src" / f"{nama}.py")
    modul = importlib.util.module_from_spec(spek)
    spek.loader.exec_module(modul)
    return modul


kurs_mingguan, mingguan = muat_skrip("02_kurs_mingguan"), muat_skrip("05_mingguan")
FOLDER_BERSIH = ROOT / "data" / "bersih"
FILE_KURS = kurs_mingguan.FILE_ASLI
LABEL = mingguan.LABEL
MIN_JUDUL_HARIAN = mingguan.MIN_JUDUL // 5
AKHIR_PERIODE = pd.Timestamp("2026-12-20")


def gabung(judul, kurs, dari, sampai):
    """judul: tanggal_terbit dan sentimen. kurs: tanggal dan kurs JISDOR harian."""
    asing = set(judul["sentimen"].fillna("kosong")) - set(LABEL)
    if asing:
        raise ValueError(f"judul_sentimen.csv berisi sentimen yang tidak dikenal: {', '.join(sorted(asing))}.")
    tanggal = pd.to_datetime(judul["tanggal_terbit"]).dt.normalize()
    hari = pd.bdate_range(dari, sampai, name="tanggal")
    jumlah = pd.crosstab(tanggal, judul["sentimen"]).reindex(index=hari, columns=LABEL, fill_value=0)
    total = jumlah.sum(axis=1)
    # Hari tanpa judul dibiarkan kosong, tidak diisi 0
    persen = jumlah.div(total.where(total > 0), axis=0) * 100

    # Hari kerja sebelum hari pertama ikut diambil, sebagai pembanding hari pertama
    seri = kurs.set_index("tanggal")["kurs"].reindex(pd.bdate_range(hari[0] - pd.offsets.BDay(1), hari[-1]))
    pembanding = seri.shift()
    perubahan = ((seri - pembanding) / pembanding * 100).reindex(hari)

    tabel = pd.DataFrame(index=hari)
    tabel["jumlah_judul"] = total
    for nama in LABEL:
        tabel[f"jumlah_{nama}"] = jumlah[nama]
    for nama in LABEL:
        tabel[f"persen_{nama}"] = persen[nama]
    tabel["skor_sentimen"] = persen["positif"] - persen["negatif"]
    tabel["kurs"] = seri.reindex(hari)
    tabel["perubahan_kurs"] = perubahan
    tanda_judul = ["tanpa judul" if n == 0 else f"judul kurang dari {MIN_JUDUL_HARIAN}" if n < MIN_JUDUL_HARIAN else "" for n in total]
    tanda_kurs = ["tanpa kurs" if pd.isna(k) else "hari sebelumnya tanpa kurs" if pd.isna(p) else ""
                  for k, p in zip(seri.reindex(hari), pembanding.reindex(hari))]
    tabel["tanda"] = ["; ".join(t for t in dua if t) for dua in zip(tanda_judul, tanda_kurs)]
    tabel.index = tabel.index.strftime("%Y-%m-%d")
    return tabel.rename_axis("tanggal").reset_index()


def main(argumen=None):
    parser = argparse.ArgumentParser(description="Cadangan Tahap 6: data harian")
    parser.add_argument("--dari", type=pd.Timestamp, help="tanggal pertama, misalnya 2026-08-20")
    parser.add_argument("--sampai", type=pd.Timestamp, default=AKHIR_PERIODE)
    pilihan = parser.parse_args(argumen)
    try:
        jumlah_minggu = mingguan.cek_boleh_harian(FOLDER_BERSIH / "data_mingguan.csv")
        judul = pd.read_csv(FOLDER_BERSIH / "judul_sentimen.csv", encoding="utf-8-sig")
        terbit = pd.to_datetime(judul["tanggal_terbit"]).dt.normalize()
        dari = pilihan.dari or terbit.min() + pd.Timedelta(days=1)
        tabel = gabung(judul, kurs_mingguan.baca_jisdor(FILE_KURS), dari, pilihan.sampai)
        tabel.to_csv(FOLDER_BERSIH / "data_harian.csv", index=False, encoding="utf-8-sig")
    except FileNotFoundError as e:
        print(f"Berhenti: {Path(e.filename).name} belum ada.")
        return 1
    except ValueError as e:
        print(f"Berhenti: {e}")
        return 1
    except PermissionError as e:
        print(f"Berhenti: {Path(e.filename).name} sedang dibuka di program lain. Tutup dulu, lalu ulangi.")
        return 1
    print(f"Data mingguan hanya {jumlah_minggu} minggu lengkap, jadi analisis harian cadangan boleh dijalankan.")
    dalam = terbit.between(dari, pilihan.sampai)
    akhir_pekan = (dalam & (terbit.dt.day_of_week > 4)).sum()
    lengkap = tabel[["perubahan_kurs", "skor_sentimen"]].notna().all(axis=1).sum()
    print(f"Periode {tabel['tanggal'].iloc[0]} sampai {tabel['tanggal'].iloc[-1]}: {len(tabel)} hari kerja, {lengkap} punya kurs dan sentimen.")
    print(f"{tabel['jumlah_judul'].sum()} judul dipakai dari {len(judul)}. Tidak dipakai: {akhir_pekan} judul terbit Sabtu atau Minggu, "
          f"{(~dalam).sum()} judul di luar periode.")
    bertanda = tabel.loc[tabel["tanda"] != "", ["tanggal", "jumlah_judul", "tanda"]]
    print(f"Hari yang diberi tanda:\n{bertanda.to_string(index=False)}" if len(bertanda) else "Tidak ada hari yang diberi tanda.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
