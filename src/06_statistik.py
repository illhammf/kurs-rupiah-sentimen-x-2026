"""Tahap 7: menguji hubungan perubahan kurs (X) dan skor sentimen (Y).

Cara pakai (PowerShell, dari folder proyek), dua langkah:
  1. .\\.venv\\Scripts\\python.exe src\\06_statistik.py --periksa
     Lihat hasilnya dan scatter plot di notebook bagian 8A. Nilai apakah polanya lurus, dan apakah ada
     minggu yang sangat menarik garis. Nilai p hubungannya sengaja belum ditampilkan.
  2. .\\.venv\\Scripts\\python.exe src\\06_statistik.py --uji --linear ya --pencilan tidak
     Ganti ya/tidak sesuai penilaian di langkah 1. Keputusan ini dicatat dan tidak bisa diganti setelah hasil terlihat.

Masukan: data/bersih/data_mingguan.csv
Keluaran di hasil/tabel/:
  langkah 1: deskriptif.csv, uji_normalitas.csv, minggu_berpengaruh.csv
  langkah 2: keputusan_metode.csv, korelasi.csv, regresi.csv, korelasi_pelengkap.csv, uji_kepekaan.csv
"""
import argparse
import sys
from pathlib import Path

import pandas as pd
import statsmodels.api as sm
from scipy import stats
from statsmodels.stats.diagnostic import het_breuschpagan
from statsmodels.stats.stattools import durbin_watson

ROOT = Path(__file__).resolve().parents[1]
FOLDER_BERSIH = ROOT / "data" / "bersih"
FOLDER_TABEL = ROOT / "hasil" / "tabel"

X, Y = "perubahan_kurs", "skor_sentimen"
PERSEN = ["persen_positif", "persen_netral", "persen_negatif"]
ALPHA = 0.05
ALPHA_PELENGKAP = ALPHA / 3      # tiga uji sekaligus memperbesar peluang salah, jadi batasnya dibagi tiga
MIN_MINGGU = 30                  # ditetapkan sebelum sentimen dihitung


class Berhenti(Exception):
    """Keadaan yang harus dibereskan dulu. Pesannya dicetak tanpa rincian error Python."""


def tulis_csv(baris, nama):
    FOLDER_TABEL.mkdir(parents=True, exist_ok=True)
    tabel = pd.DataFrame(baris)
    # 6 angka penting, supaya nilai p yang sangat kecil tidak tertulis 0
    tabel.to_csv(FOLDER_TABEL / nama, index=False, encoding="utf-8-sig", float_format="%.6g")
    return tabel


def baca_data():
    semua = pd.read_csv(FOLDER_BERSIH / "data_mingguan.csv", dtype={"tanda": str}, encoding="utf-8-sig")
    semua["tanda"] = semua["tanda"].fillna("")
    lengkap = semua.dropna(subset=[X, Y]).reset_index(drop=True)
    if len(lengkap) < MIN_MINGGU:
        raise Berhenti(f"baru {len(lengkap)} minggu yang lengkap, minimal {MIN_MINGGU}. "
                       "Menurut aturan cadangan, kerjakan analisis harian (CLAUDE.md bagian 3).")
    for kolom, nama in [(X, "perubahan kurs"), (Y, "skor sentimen")]:
        if lengkap[kolom].nunique() < 2:
            raise Berhenti(f"{nama} sama di semua minggu, jadi hubungannya tidak bisa dihitung.")
    print(f"Dianalisis: {len(lengkap)} dari {len(semua)} minggu (minggu {lengkap['minggu'].min()}-{lengkap['minggu'].max()}). "
          f"{(lengkap['tanda'] != '').sum()} di antaranya diberi tanda.")
    return lengkap


# ---------- Perhitungan ----------

def p_shapiro(nilai):
    """Uji normalitas. Data yang semua nilainya sama tidak bisa diuji."""
    return stats.shapiro(nilai).pvalue if nilai.nunique() > 1 else float("nan")


def korelasikan(x, y, metode):
    if x.nunique() < 2 or y.nunique() < 2:
        return float("nan"), float("nan")
    hasil = {"Pearson": stats.pearsonr, "Spearman": stats.spearmanr}[metode](x, y)
    return hasil.statistic, hasil.pvalue


def keputusan(p, alpha):
    if pd.isna(p):
        return "tidak bisa dihitung karena nilainya sama di semua minggu"
    return "H0 ditolak" if p < alpha else "H0 gagal ditolak"


def pilih_metode(normal, linear, pencilan):
    """Pearson hanya jika ketiga syarat terpenuhi. Nilai p hubungan tidak ikut menentukan."""
    return "Pearson" if normal and linear and not pencilan else "Spearman"


def garis(df):
    return sm.OLS(df[Y], sm.add_constant(df[[X]])).fit()


def cari_berpengaruh(df):
    """Cook's distance mengukur seberapa jauh garis bergeser jika satu minggu dihapus. Di atas 4/n perlu diperiksa."""
    cook = garis(df).get_influence().cooks_distance[0]
    return df.assign(cooks_distance=cook, batas=4 / len(df))[cook > 4 / len(df)].sort_values("cooks_distance", ascending=False)


def hitung_regresi(df):
    model = garis(df)
    p_bp = het_breuschpagan(model.resid, model.model.exog)[1]
    dw = durbin_watson(model.resid)
    galat = "biasa"
    if p_bp < ALPHA or not 1.5 <= dw <= 2.5:
        # Garisnya tetap sama, tetapi ketidakpastiannya dihitung ulang karena syarat galat baku biasa tidak terpenuhi
        lag = int(4 * (len(df) / 100) ** (2 / 9))
        model = model.get_robustcov_results("HAC", maxlags=lag, use_t=True)
        galat = f"HAC (Newey-West), lag {lag}"
    (a, b), (_, p) = model.params, model.pvalues
    bawah, atas = model.conf_int()[1] if galat != "biasa" else model.conf_int().loc[X]
    return {"persamaan": f"Y = {a:.2f} {'+' if b >= 0 else '-'} {abs(b):.2f}X", "n": len(df), "konstanta_a": a, "koefisien_b": b,
            "batas_bawah_95": bawah, "batas_atas_95": atas, "p_value_b": p, "r_kuadrat": model.rsquared, "galat_baku": galat,
            "shapiro_residual_p": p_shapiro(pd.Series(model.resid)), "breusch_pagan_p": p_bp, "durbin_watson": dw}


def hitung_kepekaan(df, metode):
    """Analisis utama diulang tanpa minggu yang meragukan, untuk melihat apakah kesimpulannya bertahan."""
    bertanda = set(df.loc[df["tanda"] != "", "minggu"])
    berpengaruh = set(cari_berpengaruh(df)["minggu"])
    baris = []
    for skenario, buang in [("semua minggu (analisis utama)", set()), ("tanpa minggu bertanda", bertanda),
                            ("tanpa minggu berpengaruh", berpengaruh), ("tanpa keduanya", bertanda | berpengaruh)]:
        sisa = df[~df["minggu"].isin(buang)]
        if len(sisa) < 3:
            raise Berhenti(f"uji kepekaan '{skenario}' hanya menyisakan {len(sisa)} minggu.")
        r, p = korelasikan(sisa[X], sisa[Y], metode)
        hasil = keputusan(p, ALPHA)
        utama = baris[0] if baris else {"keputusan": hasil, "koefisien": r}
        sama = hasil == utama["keputusan"] and (hasil != "H0 ditolak" or r * utama["koefisien"] > 0)
        baris.append({"skenario": skenario, "n": len(sisa), "minggu_dikeluarkan": ", ".join(map(str, sorted(buang))) or "tidak ada",
                      "metode": metode, "koefisien": r, "p_value": p, "keputusan": hasil, "sama_dengan_utama": "ya" if sama else "tidak"})
    return baris


# ---------- Dua langkah ----------

def periksa():
    df = baca_data()
    ringkas = df[[X, Y, *PERSEN]].agg(["count", "mean", "median", "std", "min", "max"]).T
    ringkas.columns = ["n", "rata_rata", "median", "simpangan_baku", "minimum", "maksimum"]
    ringkas["n"] = ringkas["n"].astype(int)
    deskriptif = tulis_csv(ringkas.rename_axis("variabel").reset_index(), "deskriptif.csv")
    normal = tulis_csv([{"variabel": k, "shapiro_w": stats.shapiro(df[k]).statistic, "p_value": p_shapiro(df[k]),
                         "kesimpulan": "mendekati normal" if p_shapiro(df[k]) >= ALPHA else "tidak normal"} for k in (X, Y)], "uji_normalitas.csv")
    berpengaruh = tulis_csv(cari_berpengaruh(df)[["minggu", X, Y, "jumlah_judul", "tanda", "cooks_distance", "batas"]], "minggu_berpengaruh.csv")
    print(f"\n{deskriptif.round(3).to_string(index=False)}\n\nUji normalitas Shapiro-Wilk\n{normal.to_string(index=False)}")
    print(f"\nMinggu yang perlu diperiksa (Cook's distance di atas 4/n)\n{berpengaruh.round(3).to_string(index=False) if len(berpengaruh) else 'tidak ada'}")
    print("\nLihat scatter plot di notebook bagian 8A, lalu jalankan --uji dengan --linear dan --pencilan.")


def uji(linear, pencilan):
    df = baca_data()
    if not (FOLDER_TABEL / "uji_normalitas.csv").exists():
        raise Berhenti("jalankan --periksa dulu, supaya metode dipilih sebelum hasilnya terlihat.")
    file = FOLDER_TABEL / "keputusan_metode.csv"
    if file.exists():
        lama = pd.read_csv(file, encoding="utf-8-sig").iloc[0]
        if (lama["pola_linear"], lama["ada_pencilan_berpengaruh"]) != (linear, pencilan):
            raise Berhenti(f"keputusan sudah dicatat (linear: {lama['pola_linear']}, pencilan: {lama['ada_pencilan_berpengaruh']}) "
                           "dan tidak boleh diganti setelah hasilnya terlihat.")
    normal = all(p_shapiro(df[k]) >= ALPHA for k in (X, Y))
    utama = pilih_metode(normal, linear == "ya", pencilan == "ya")
    tulis_csv([{"x_dan_y_mendekati_normal": "ya" if normal else "tidak", "pola_linear": linear,
                "ada_pencilan_berpengaruh": pencilan, "metode_utama": utama}], file.name)

    baris = []
    for metode in ["Pearson", "Spearman"]:
        r, p = korelasikan(df[X], df[Y], metode)
        baris.append({"metode": metode, "koefisien": r, "p_value": p, "n": len(df), "alpha": ALPHA,
                      "peran": "utama" if metode == utama else "pembanding", "keputusan": keputusan(p, ALPHA)})
    korelasi = tulis_csv(baris, "korelasi.csv")

    regresi = tulis_csv(pd.Series(hitung_regresi(df)).map(lambda v: f"{v:.6g}" if isinstance(v, float) else v)
                        .rename_axis("ukuran").reset_index(name="nilai"), "regresi.csv")

    baris = []
    for kolom in PERSEN:
        # Aturan yang sama dengan analisis utama: Pearson hanya jika variabelnya juga mendekati normal
        metode = utama if p_shapiro(df[kolom]) >= ALPHA else "Spearman"
        r, p = korelasikan(df[X], df[kolom], metode)
        baris.append({"variabel": kolom, "metode": metode, "koefisien": r, "p_value": p, "n": len(df),
                      "alpha": ALPHA_PELENGKAP, "keputusan": keputusan(p, ALPHA_PELENGKAP)})
    pelengkap = tulis_csv(baris, "korelasi_pelengkap.csv")
    kepekaan = tulis_csv(hitung_kepekaan(df, utama), "uji_kepekaan.csv")

    for judul, tabel in [("Korelasi", korelasi), ("Regresi linear sederhana", regresi),
                         ("Korelasi pelengkap", pelengkap), ("Uji kepekaan", kepekaan)]:
        print(f"\n{judul}\n{tabel.to_string(index=False)}")
    r, p = korelasi.loc[korelasi["metode"] == utama, ["koefisien", "p_value"]].iloc[0]
    if p < ALPHA:
        print(f"\nKesimpulan ({utama}, p = {p:.3g}): H0 ditolak. Perubahan kurs berhubungan dengan skor sentimen. "
              f"Saat rupiah melemah, skor sentimen cenderung {'lebih negatif' if r < 0 else 'lebih positif'}.")
    else:
        print(f"\nKesimpulan ({utama}, p = {p:.3g}): H0 gagal ditolak. Belum cukup bukti adanya hubungan.")
    berubah = kepekaan.loc[kepekaan["sama_dengan_utama"] == "tidak", "skenario"].tolist()
    print(f"Perhatian: kesimpulan berubah pada uji kepekaan {', '.join(berubah)}. Ini wajib ditulis di laporan." if berubah
          else "Kesimpulan tetap sama di semua uji kepekaan.")


def main(argumen=None):
    parser = argparse.ArgumentParser(description="Tahap 7: uji statistik. Jalankan --periksa dulu, baru --uji.")
    langkah = parser.add_mutually_exclusive_group(required=True)
    langkah.add_argument("--periksa", action="store_true")
    langkah.add_argument("--uji", action="store_true")
    parser.add_argument("--linear", choices=["ya", "tidak"], help="apakah titik di scatter plot mengikuti garis lurus")
    parser.add_argument("--pencilan", choices=["ya", "tidak"], help="apakah ada minggu yang sangat menarik garis")
    pilihan = parser.parse_args(argumen)
    if pilihan.uji and None in (pilihan.linear, pilihan.pencilan):
        parser.error("--uji memerlukan --linear ya/tidak dan --pencilan ya/tidak")
    try:
        periksa() if pilihan.periksa else uji(pilihan.linear, pilihan.pencilan)
    except Berhenti as pesan:
        print(f"Berhenti: {pesan}")
        return 1
    except FileNotFoundError as e:
        print(f"Berhenti: {Path(e.filename).name} belum ada.")
        return 1
    except PermissionError as e:
        print(f"Berhenti: {Path(e.filename).name} sedang dibuka di program lain. Tutup dulu, lalu ulangi.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
