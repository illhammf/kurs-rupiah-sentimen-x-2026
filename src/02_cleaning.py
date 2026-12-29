"""Tahap 4: membersihkan judul berita CNBC Indonesia.

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\02_cleaning.py

Keluaran:
  data/bersih/judul_bersih.csv       judul yang dipakai, lengkap dengan nomor minggunya
  data/bersih/judul_dibuang.csv      judul yang dibuang beserta alasannya, untuk dicek
  hasil/tabel/alur_cleaning.csv      jumlah judul di setiap langkah
  hasil/tabel/judul_per_minggu.csv   jumlah judul per minggu
"""
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FOLDER_MENTAH = ROOT / "data" / "mentah" / "cnbc"
FOLDER_BERSIH = ROOT / "data" / "bersih"
FOLDER_TABEL = ROOT / "hasil" / "tabel"

MULAI, SELESAI = pd.Timestamp("2026-01-05"), pd.Timestamp("2026-12-21")   # sebelum 21 Desember 00.00 WIB
JUMLAH_MINGGU = 50
MIN_JUDUL = 20                   # ditetapkan sebelum sentimen dihitung

# Dolar AS tanpa kata "rupiah" tetap sesuai topik jika dibandingkan dengan rupiah, misalnya "Dolar AS Tembus Rp17.000".
# Yang dicari Rp diikuti angka ribuan, jadi "Rp17 Triliun" dan "Rp2.500.000" tidak ikut terjaring.
DOLAR_LAIN = r"(?:singapura|australia|taiwan|hong ?kong|kanada|brunei|selandia baru)"
POLA_DOLAR = re.compile(rf"\b(?:dolar|dollar)\b(?! {DOLAR_LAIN})|\busd\b|us\$", re.IGNORECASE)
POLA_KURS = re.compile(r"\brp\.?\s?\d{1,2}[.,]?\d{3}\b(?![.,]\d|\s*(?:juta|miliar|triliun))|nilai tukar|\bkurs\b", re.IGNORECASE)

# Rupiah terhadap mata uang lain dibuang, karena variabel X memakai kurs dolar AS.
# "Rupiah, Yen, dan Ringgit Melemah" tetap dipakai, karena membahas kondisi rupiah secara umum.
MATA_UANG_LAIN = (rf"(?:(?:dolar|dollar) {DOLAR_LAIN}|ringgit|yen|yuan|won|baht|peso|rupee|euro|riyal|dong|poundsterling|pound"
                  r"|sgd|myr|jpy|cny|eur|aud)")
HADAPAN = r"(?:terhadap|lawan|melawan|vs\.?|versus|atas|hadapi|di hadapan|ke)"
POLA_PASANGAN_LAIN = re.compile(
    rf"rupiah\b.*\b{HADAPAN} {MATA_UANG_LAIN}\b|\b{MATA_UANG_LAIN}\b.*\b{HADAPAN} rupiah"
    rf"|^(?!.*rupiah).*\b{MATA_UANG_LAIN}\b.*\brp\.? ?\d",   # misalnya "1 SGD Setara Rp 14.240"
    re.IGNORECASE)
POLA_UANG_FISIK = re.compile(r"rupiah (?:ber)?tanda ?tangan|rupiah(?: baru)? dicetak|rupiah palsu|uang (?:palsu|kertas|logam)", re.IGNORECASE)
# Judul yang sudah dibaca satu per satu dan tidak bisa ditangkap pola di atas.
# Alasan kosong berarti judul tetap dipakai walaupun pola membuangnya (peninjauan judul_dibuang.csv, 29 Desember):
# harga dolar AS di money changer dan "dolar mahal" bagi warga RI adalah nilai rupiah terhadap dolar AS
KEPUTUSAN_MANUAL = {
    "763692": "hanya rupiah terhadap mata uang lain",   # transaksi rupiah-dolar Singapura
    "795026": "hanya rupiah terhadap mata uang lain",   # dolar Singapura terhadap rupiah
    "728770": "",   # arah rupiah dibanding won dkk., bukan kurs rupiah terhadap won
    "732803": "",   # harga dolar AS di money changer
    "738935": "",   # harga dolar AS (dan mata uang lain) di money changer
    "739785": "",   # dolar mahal bagi warga RI
    "749158": "",   # harga dolar AS di money changer
}
AWALAN_VIDEO = re.compile(r"^\s*video\s*[:;]\s*", re.IGNORECASE)


def alasan_dibuang(judul):
    """Teks kosong berarti judul sesuai topik."""
    if POLA_PASANGAN_LAIN.search(judul) and not POLA_DOLAR.search(judul):
        return "hanya rupiah terhadap mata uang lain"
    if POLA_UANG_FISIK.search(judul):
        return "tentang uang fisik, bukan kurs"
    if re.search(r"rupiah", judul, re.IGNORECASE):
        return ""
    if POLA_DOLAR.search(judul):
        return "" if POLA_KURS.search(judul) else "dolar AS tanpa kaitan dengan rupiah"
    if re.search(r"\bihsg\b", judul, re.IGNORECASE):
        return "hanya tentang IHSG"
    return "tidak menyebut rupiah atau dolar AS"


def tanpa_awalan(judul):
    return re.sub(r"\s+", " ", AWALAN_VIDEO.sub("", judul)).strip()


def bersihkan(mentah):
    """Hasil: (judul bersih, judul yang dibuang, tabel alur)."""
    alur = [{"langkah": "Judul mentah", "sisa": len(mentah), "diubah": 0}]
    dibuang = []

    def saring(nama, df, buang, alasan):
        dibuang.append(df[buang].assign(alasan=alasan if isinstance(alasan, str) else alasan[buang]))
        alur.append({"langkah": nama, "sisa": int((~buang).sum()), "diubah": 0})
        return df[~buang]

    df = saring("Buang URL ganda", mentah, mentah.duplicated("url"), "URL ganda")
    waktu = pd.to_datetime(df["tanggal_terbit"])
    df = saring("Buang di luar 5 Januari - 20 Desember 2026", df, (waktu < MULAI) | (waktu >= SELESAI), "di luar periode")

    bersih = df["judul"].map(tanpa_awalan)
    alur.append({"langkah": 'Hapus awalan "Video:"', "sisa": len(df),
                 "diubah": int(df["judul"].map(lambda j: bool(AWALAN_VIDEO.match(j))).sum())})
    df = df.assign(judul=bersih).sort_values("tanggal_terbit", kind="stable")   # yang terbit lebih dulu dipertahankan
    # Ganda = teks sama persis DAN terbit di hari yang sama, misalnya berita dan videonya (aturan Ilham, 21 Desember).
    # Judul sama yang terbit di hari lain adalah berita lain dengan judul berulang, jadi tetap dipakai
    hari = df["tanggal_terbit"].str[:10]
    df = saring("Buang judul ganda", df, pd.DataFrame({"judul": df["judul"], "hari": hari}).duplicated(), "judul ganda")
    alasan = df["id_berita"].map(KEPUTUSAN_MANUAL).fillna(df["judul"].map(alasan_dibuang))
    df = saring("Buang di luar topik", df, alasan != "", alasan)

    alur = pd.DataFrame(alur)
    alur.insert(2, "dibuang", (-alur["sisa"].diff()).fillna(0).astype(int))
    minggu = (pd.to_datetime(df["tanggal_terbit"]) - MULAI).dt.days // 7 + 1
    df = df.assign(minggu=minggu)[["id_berita", "minggu", "tanggal_terbit", "kategori", "judul", "url"]]
    return df.reset_index(drop=True), pd.concat(dibuang, ignore_index=True), alur


def hitung_mingguan(bersih):
    jumlah = bersih["minggu"].value_counts().reindex(range(1, JUMLAH_MINGGU + 1), fill_value=0)
    mulai = [str((MULAI + pd.Timedelta(weeks=m - 1)).date()) for m in jumlah.index]
    return pd.DataFrame({"minggu": jumlah.index, "mulai": mulai, "jumlah_judul": jumlah.to_numpy(),
                         "kurang_dari_20": ["ya" if n < MIN_JUDUL else "" for n in jumlah]})


def main():
    file = sorted(FOLDER_MENTAH.glob("halaman_*.csv"))
    if not file:
        print("BELUM ADA data mentah. Jalankan src/01_crawling_cnbc.py --penuh.")
        return 1
    mentah = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False, encoding="utf-8-sig") for f in file], ignore_index=True)
    bersih, dibuang, alur = bersihkan(mentah)
    mingguan = hitung_mingguan(bersih)
    for tabel, tujuan in [(bersih, FOLDER_BERSIH / "judul_bersih.csv"), (dibuang, FOLDER_BERSIH / "judul_dibuang.csv"),
                          (alur, FOLDER_TABEL / "alur_cleaning.csv"), (mingguan, FOLDER_TABEL / "judul_per_minggu.csv")]:
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        tabel.to_csv(tujuan, index=False, encoding="utf-8-sig")
    print(alur.to_string(index=False))
    n = mingguan["jumlah_judul"]
    print(f"\nJudul per minggu: {n.min()}-{n.max()}, median {n.median():g}. "
          f"Minggu dengan kurang dari {MIN_JUDUL} judul: {mingguan.loc[n < MIN_JUDUL, 'minggu'].tolist() or 'tidak ada'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
