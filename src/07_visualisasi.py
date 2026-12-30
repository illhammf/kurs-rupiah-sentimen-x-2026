"""Tahap 8: grafik untuk laporan dan PPT.

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\07_visualisasi.py

Setiap grafik hanya dibuat jika file masukannya sudah ada. Yang belum ada dilewati dan disebutkan, supaya tidak
ada grafik dari angka perkiraan. Jalankan lagi setiap kali satu tahap selesai: grafik lama ditimpa.

Grafik (PNG 300 dpi di hasil/grafik/) dan masukannya:
  alur_cleaning.png          hasil/tabel/alur_cleaning.csv
  judul_per_minggu.png       hasil/tabel/judul_per_minggu.csv
  kurs_mingguan.png          hasil/tabel/kurs_mingguan.csv
  word_cloud.png             data/bersih/judul_bersih.csv
  tren_kurs_sentimen.png     data/bersih/data_mingguan.csv
  komposisi_sentimen.png     data/bersih/data_mingguan.csv
  scatter_kurs_sentimen.png  data/bersih/data_mingguan.csv. Garis regresi dan angka hubungan baru muncul setelah
                             06_statistik.py --uji (regresi.csv dan korelasi.csv). Sebelum itu, scatter plot ini bisa
                             dipakai untuk menilai pola linear dan pencilan tanpa melihat nilai p.
  confusion_matrix.png       hasil/tabel/confusion_matrix.csv dan model_uji.csv

Semua angka dan tulisan di grafik dibaca dari file di atas, tidak diketik manual (CLAUDE.md bagian 10).
"""
import argparse
import functools
import importlib.util
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from matplotlib import font_manager, patheffects
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
from wordcloud import WordCloud

ROOT = Path(__file__).resolve().parents[1]


def muat_skrip(nama):
    # Nama filenya diawali angka, jadi tidak bisa memakai "import" biasa
    spek = importlib.util.spec_from_file_location(nama, ROOT / "src" / f"{nama}.py")
    modul = importlib.util.module_from_spec(spek)
    spek.loader.exec_module(modul)
    return modul


mingguan_skrip = muat_skrip("05_mingguan")
FOLDER_BERSIH = ROOT / "data" / "bersih"
FOLDER_TABEL = ROOT / "hasil" / "tabel"
FOLDER_GRAFIK = ROOT / "hasil" / "grafik"

X, Y = "perubahan_kurs", "skor_sentimen"
DPI = 300
UKURAN = (10, 5.625)              # 16:9, pas untuk satu slide PPT
RANDOM_STATE = 42

# Warna. Biru dan oranye adalah dua warna pertama palet kategori yang sudah dicek aman untuk buta warna.
# Oranye kurang kontras dengan latar putih, jadi setiap batang atau titik oranye selalu diberi angka atau nama.
# Sentimen memakai dua warna yang berlawanan, biru (positif) dan merah (negatif), dengan abu-abu di tengah (netral).
BIRU = "#257de0"
ORANYE = "#f47230"
WARNA_SENTIMEN = {"positif": "#257de0", "netral": "#c2c2c2", "negatif": "#ec4647"}
RAMP_BIRU = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]   # muda ke tua
TEKS, TEKS_2 = "#191919", "#666666"   # tulisan utama dan tulisan pelengkap (sumbu, sumber)
GRID, SUMBU, PUTIH = "#e7e7e7", "#c2c2c2", "#ffffff"

FONT = "Segoe UI" if "Segoe UI" in {f.name for f in font_manager.fontManager.ttflist} else "DejaVu Sans"
FILE_FONT = font_manager.findfont(font_manager.FontProperties(family=FONT))
HALO = [patheffects.withStroke(linewidth=3, foreground=PUTIH)]   # tepi putih supaya angka tetap terbaca di atas garis
GAYA = {"font.family": FONT, "font.size": 11, "axes.edgecolor": SUMBU, "axes.labelcolor": TEKS_2, "axes.unicode_minus": True,
        "xtick.color": TEKS_2, "ytick.color": TEKS_2, "axes.spines.top": False, "axes.spines.right": False,
        "legend.frameon": False, "legend.fontsize": 10}

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
SUMBER_BERITA = "Sumber: CNBC Indonesia (tag rupiah), diolah."
SUMBER_KURS = "Sumber: JISDOR, Bank Indonesia, diolah."
SUMBER_KEDUANYA = "Sumber: JISDOR Bank Indonesia dan CNBC Indonesia (tag rupiah), diolah."

# Aturan teks word cloud, sama dengan notebook bagian 5. Kata "rupiah" dan "dolar" dibuang karena ada di hampir semua judul
STEMMER = StemmerFactory().create_stemmer()
KATA_UMUM = set(StopWordRemoverFactory().get_stop_words()) | {
    "rupiah", "dolar", "dollar", "yang", "yg", "dgn", "dan", "ini", "itu", "dari", "aja", "sih", "nya", "kalo", "kalau",
    "jadi", "udah", "sudah", "gak", "nggak", "lagi", "juga", "sama", "buat", "amp",
}


# ---------- Format tulisan ----------

def angka(nilai, desimal=0):
    """Format Indonesia: titik untuk ribuan, koma untuk desimal, dan tanda minus yang sebenarnya."""
    teks = f"{abs(nilai):,.{desimal}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    nol = not any(c in "123456789" for c in teks)      # -0,001 dibulatkan menjadi 0,00, jadi tidak perlu tanda minus
    return ("−" if nilai < 0 and not nol else "") + teks


def tanggal(teks):
    t = pd.Timestamp(teks)
    return f"{t.day} {BULAN[t.month - 1]} {t.year}"


def periode(tabel):
    """Rentang tanggal dari minggu pertama sampai minggu terakhir di tabel."""
    awal = tabel["mulai"].iloc[0]
    akhir = tabel["selesai"].iloc[-1] if "selesai" in tabel else pd.Timestamp(tabel["mulai"].iloc[-1]) + pd.Timedelta(days=6)
    return f"{tanggal(awal)} sampai {tanggal(akhir)}"


def untuk_wordcloud(teks):
    kata = re.sub(r"[^a-z\s]", " ", teks.lower()).split()
    kata = [STEMMER.stem(k) for k in kata if k not in KATA_UMUM and len(k) > 2]
    return " ".join(k for k in kata if k not in KATA_UMUM)


# ---------- Tampilan yang sama untuk semua grafik ----------

def bergaya(fungsi):
    """Huruf dan warna sumbu dipasang saat grafik dibuat, tanpa mengubah pengaturan matplotlib di luar skrip ini."""
    @functools.wraps(fungsi)
    def bungkus(*args, **kwargs):
        with matplotlib.rc_context(GAYA):
            return fungsi(*args, **kwargs)
    return bungkus


def kanvas(baris=1, ukuran=UKURAN, **pilihan):
    # dpi sama dengan saat menyimpan, supaya ukuran tulisan yang diukur sama dengan yang tampak di PNG
    fig = Figure(figsize=ukuran, dpi=DPI, facecolor=PUTIH)
    return fig, fig.subplots(baris, 1, **pilihan)


def kepala(fig, judul, anak_judul, sumber):
    fig.text(0.02, 0.965, judul, ha="left", va="top", fontsize=15, fontweight="semibold", color=TEKS)
    fig.text(0.02, 0.905, anak_judul, ha="left", va="top", fontsize=11, color=TEKS_2)
    fig.text(0.02, 0.02, sumber, ha="left", va="bottom", fontsize=9, color=TEKS_2)


def rapikan(ax, grid="y"):
    # Garis bantu tipis dan pudar supaya datanya yang menonjol
    if grid:
        ax.grid(axis=grid, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
    ax.tick_params(length=0)


# Empat letak nama di sekitar titik: geser (dalam point), rata kiri atau kanan, rata bawah atau atas
CALON_LETAK = [((5, 5), "left", "bottom"), ((5, -5), "left", "top"), ((-5, 5), "right", "bottom"), ((-5, -5), "right", "top")]


def beri_nama_titik(ax, nama, titik, semua_titik):
    """Menulis nama di dekat titiknya. Dari empat letak di sekitar titik, dipilih yang tidak menabrak nama lain atau
    titik data lain. Jika semuanya menabrak, dipilih yang tabrakannya paling sedikit. Panggil setelah semua data digambar."""
    renderer = FigureCanvasAgg(ax.figure).get_renderer()     # untuk mengukur lebar tulisan
    ax.get_xlim(), ax.get_ylim()                              # memastikan batas sumbu sudah final
    piksel = ax.figure.dpi / 72                               # 1 point = dpi/72 piksel
    rintangan = ax.transData.transform(np.asarray(semua_titik, float))
    terpakai = []
    for teks, xy in zip(nama, titik):
        label = ax.annotate(teks, xy, xytext=(0, 0), textcoords="offset points", fontsize=8, color=TEKS,
                            path_effects=HALO, zorder=2.5)   # di bawah titik, supaya tepi putihnya tidak menutupi titik
        ukuran = label.get_window_extent(renderer)
        px, py = ax.transData.transform(xy)

        def kotak(geser, ha, va):
            x0 = px + geser[0] * piksel - (ukuran.width if ha == "right" else 0)
            y0 = py + geser[1] * piksel - (ukuran.height if va == "top" else 0)
            return x0, y0, x0 + ukuran.width, y0 + ukuran.height

        def tabrakan(k):
            nama_lain = sum(k[0] < b[2] and b[0] < k[2] and k[1] < b[3] and b[1] < k[3] for b in terpakai)
            jarak = 3 * piksel                               # jarak aman 3 point di sekitar nama
            titik_lain = sum(k[0] - jarak <= x <= k[2] + jarak and k[1] - jarak <= y <= k[3] + jarak for x, y in rintangan)
            return nama_lain * 10 + titik_lain              # menumpuk nama lebih buruk daripada menutupi titik

        geser, ha, va = min(CALON_LETAK, key=lambda calon: tabrakan(kotak(*calon)))
        label.set_position(geser)
        label.set_horizontalalignment(ha)
        label.set_verticalalignment(va)
        terpakai.append(kotak(geser, ha, va))


def sumbu_minggu(ax, minggu):
    ax.set_xticks([m for m in minggu if m == minggu.iloc[0] or m % 5 == 0])
    ax.set_xlim(minggu.min() - 0.8, minggu.max() + 0.8)


def format_sumbu(sumbu, desimal=0, depan="", belakang=""):
    sumbu.set_major_formatter(FuncFormatter(lambda v, _: f"{depan}{angka(v, desimal)}{belakang}"))


# ---------- Grafik ----------

@bergaya
def grafik_alur_cleaning(alur):
    fig, ax = kanvas()
    fig.subplots_adjust(left=0.37, right=0.95, top=0.80, bottom=0.12)
    posisi = np.arange(len(alur))
    label = [baris.langkah + (f" ({angka(baris.dibuang)} dibuang)" if baris.dibuang else "")
             + (f" ({angka(baris.diubah)} judul diubah)" if baris.diubah else "") for baris in alur.itertuples()]
    ax.barh(posisi, alur["sisa"], height=0.55, color=BIRU)
    ax.set_yticks(posisi, label)
    ax.invert_yaxis()                         # langkah pertama di atas
    terbesar = alur["sisa"].max()
    for y, nilai in zip(posisi, alur["sisa"]):
        ax.text(nilai + terbesar * 0.01, y, angka(nilai), va="center", color=TEKS)
    ax.set_xlim(0, terbesar * 1.1)
    format_sumbu(ax.xaxis)
    ax.tick_params(axis="y", labelcolor=TEKS)
    rapikan(ax, grid="x")
    # Margin kiri diukur dari label langkah terpanjang, supaya tulisannya tidak terpotong.
    # Awal label dibuat sejajar dengan awal judul grafik (0,02 dari tepi kiri).
    renderer = FigureCanvasAgg(fig).get_renderer()
    lebar_label = ax.get_window_extent(renderer).x0 - min(t.get_window_extent(renderer).x0 for t in ax.get_yticklabels())
    fig.subplots_adjust(left=0.02 + lebar_label / fig.bbox.width)
    kepala(fig, f"Alur cleaning: {angka(alur['sisa'].iloc[0])} judul mentah menjadi {angka(alur['sisa'].iloc[-1])} judul bersih",
           "Jumlah judul yang tersisa setelah setiap langkah", SUMBER_BERITA)
    return fig


@bergaya
def grafik_judul_per_minggu(per_minggu, batas=mingguan_skrip.MIN_JUDUL):
    fig, ax = kanvas()
    fig.subplots_adjust(left=0.07, right=0.90, top=0.78, bottom=0.14)
    minggu, jumlah = per_minggu["minggu"], per_minggu["jumlah_judul"]
    kurang = jumlah < batas
    ax.bar(minggu, jumlah, width=0.7, color=np.where(kurang, ORANYE, BIRU))
    for m, n in zip(minggu[kurang], jumlah[kurang]):
        ax.text(m, n + jumlah.max() * 0.01, angka(n), ha="center", va="bottom", fontsize=9, color=TEKS, path_effects=HALO)
    ax.axhline(batas, color=TEKS_2, linewidth=1.2, linestyle=(0, (6, 4)), label=f"batas {batas} judul")
    ax.text(minggu.max() + 1.2, batas, f"batas {batas} judul", va="center", fontsize=9, color=TEKS_2)
    sumbu_minggu(ax, minggu)
    ax.set_xlabel("Minggu ke-")
    ax.set_ylabel("Jumlah judul")
    ax.legend(handles=[Patch(color=BIRU, label=f"minimal {batas} judul"),
                       Patch(color=ORANYE, label=f"kurang dari {batas} judul (diberi tanda)")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncols=2)
    rapikan(ax)
    kepala(fig, f"Judul berita per minggu: {kurang.sum()} dari {len(per_minggu)} minggu di bawah {batas} judul",
           f"Median {angka(jumlah.median(), 1)} judul per minggu, {periode(per_minggu)}", SUMBER_BERITA)
    return fig


@bergaya
def grafik_kurs(kurs):
    fig, ax = kanvas()
    fig.subplots_adjust(left=0.11, right=0.95, top=0.80, bottom=0.14)
    minggu, nilai = kurs["minggu"], kurs["kurs_akhir"]
    ax.plot(minggu, nilai, color=BIRU, linewidth=2, solid_joinstyle="round", solid_capstyle="round", label="kurs akhir minggu")
    ujung = [0, len(kurs) - 1]
    ax.scatter(minggu.iloc[ujung], nilai.iloc[ujung], s=40, color=BIRU, edgecolor=PUTIH, linewidth=1.5, zorder=3)
    # Label titik pertama rata kiri dan titik terakhir rata kanan, supaya tetap di dalam area grafik
    # dan tidak menempel pada angka sumbu
    for i, rata in zip(ujung, ["left", "right"]):
        ax.annotate(f"Rp{angka(nilai.iloc[i])}", (minggu.iloc[i], nilai.iloc[i]), xytext=(0, 9), textcoords="offset points",
                    ha=rata, color=TEKS, path_effects=HALO)
    sumbu_minggu(ax, minggu)
    ax.margins(y=0.12)
    format_sumbu(ax.yaxis, depan="Rp")
    ax.set_xlabel("Minggu ke-")
    ax.set_ylabel("Rupiah per dolar AS")
    rapikan(ax)
    kepala(fig, f"Kurs JISDOR akhir minggu: Rp{angka(nilai.iloc[0])} di minggu {minggu.iloc[0]}, "
                f"Rp{angka(nilai.iloc[-1])} di minggu {minggu.iloc[-1]}",
           f"{periode(kurs)}. Garis naik berarti rupiah melemah.", SUMBER_KURS)
    return fig


@bergaya
def grafik_tren(mingguan):
    fig, (ax_kurs, ax_sentimen) = kanvas(2, sharex=True)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.82, bottom=0.12, hspace=0.45)
    minggu = mingguan["minggu"]
    ax_kurs.bar(minggu, mingguan[X], width=0.7, color=BIRU)
    ax_kurs.set_title("Perubahan kurs mingguan (%). Positif berarti rupiah melemah", loc="left", fontsize=11, color=TEKS)
    format_sumbu(ax_kurs.yaxis, 1)

    ax_sentimen.plot(minggu, mingguan[Y], color=BIRU, linewidth=2, marker="o", markersize=4.5, markeredgecolor=PUTIH,
                     label="skor sentimen")
    bertanda = mingguan[(mingguan["tanda"].fillna("") != "") & mingguan[Y].notna()]
    if len(bertanda):
        alasan = "; ".join(sorted(set(bertanda["tanda"])))
        ax_sentimen.scatter(bertanda["minggu"], bertanda[Y], marker="^", s=60, color=ORANYE, edgecolor=PUTIH, linewidth=1,
                            zorder=3, label=f"minggu bertanda ({alasan})")
        for m, y in zip(bertanda["minggu"], bertanda[Y]):
            ax_sentimen.annotate(str(m), (m, y), xytext=(0, -13), textcoords="offset points", ha="center", fontsize=8, color=TEKS,
                                 path_effects=HALO)
        ax_sentimen.legend(loc="lower right", bbox_to_anchor=(1, 1.0), ncols=2)
    ax_sentimen.set_title("Skor sentimen (% positif − % negatif)", loc="left", fontsize=11, color=TEKS)
    format_sumbu(ax_sentimen.yaxis)
    for ax in (ax_kurs, ax_sentimen):
        ax.axhline(0, color=SUMBU, linewidth=0.8)
        rapikan(ax)
    sumbu_minggu(ax_sentimen, minggu)
    ax_sentimen.set_xlabel("Minggu ke-")
    kepala(fig, "Perubahan kurs dan skor sentimen per minggu", periode(mingguan), SUMBER_KEDUANYA)
    return fig


@bergaya
def grafik_komposisi(mingguan):
    fig, ax = kanvas()
    fig.subplots_adjust(left=0.07, right=0.97, top=0.78, bottom=0.14)
    kolom = [k for k in mingguan.columns if k.startswith("persen_")]           # urutan di file: positif, netral, negatif
    ada = mingguan.dropna(subset=kolom)                                          # minggu tanpa judul dibiarkan kosong
    bawah = np.zeros(len(ada))
    for k in reversed(kolom):                                                    # negatif di bawah, positif di atas
        nama = k.removeprefix("persen_")
        ax.bar(ada["minggu"], ada[k], bottom=bawah, width=0.75, color=WARNA_SENTIMEN[nama], edgecolor=PUTIH, linewidth=0.8, label=nama)
        bawah = bawah + ada[k].to_numpy(float)
    garis, nama = ax.get_legend_handles_labels()
    ax.legend(garis[::-1], nama[::-1], loc="lower left", bbox_to_anchor=(0, 1.0), ncols=3)
    ax.set_ylim(0, 100)
    format_sumbu(ax.yaxis, belakang="%")
    sumbu_minggu(ax, mingguan["minggu"])
    ax.set_xlabel("Minggu ke-")
    ax.set_ylabel("Persentase judul")
    rapikan(ax)
    kepala(fig, "Komposisi sentimen judul berita per minggu", f"{periode(mingguan)}. Minggu tanpa judul dibiarkan kosong.",
           SUMBER_BERITA)
    return fig


@bergaya
def grafik_scatter(mingguan, regresi=None, korelasi=None, berpengaruh=None):
    fig, ax = kanvas()
    fig.subplots_adjust(left=0.09, right=0.97, top=0.78, bottom=0.14)
    df = mingguan.dropna(subset=[X, Y]).copy()
    df["tanda"] = df["tanda"].fillna("")
    ax.axhline(0, color=SUMBU, linewidth=0.8)
    ax.axvline(0, color=SUMBU, linewidth=0.8)
    biasa, bertanda = df[df["tanda"] == ""], df[df["tanda"] != ""]
    ax.scatter(biasa[X], biasa[Y], s=42, color=BIRU, edgecolor=PUTIH, linewidth=1.2, zorder=3, label="minggu")
    if len(bertanda):
        ax.scatter(bertanda[X], bertanda[Y], marker="^", s=60, color=ORANYE, edgecolor=PUTIH, linewidth=1.2, zorder=3,
                   label=f"minggu bertanda ({'; '.join(sorted(set(bertanda['tanda'])))})")

    keterangan = []
    if korelasi is not None:
        utama = korelasi[korelasi["peran"] == "utama"].iloc[0]
        simbol = "r" if utama["metode"] == "Pearson" else "ρ"
        p = float(utama["p_value"])
        keterangan.append(f"{utama['metode']} (metode utama): {simbol} = {angka(float(utama['koefisien']), 3)}, "
                          f"p {'< 0,001' if p < 0.001 else '= ' + angka(p, 3)}")
    if regresi is not None:
        nilai = regresi.set_index("ukuran")["nilai"]
        a, b = float(nilai["konstanta_a"]), float(nilai["koefisien_b"])
        persamaan = f"Y = {angka(a, 2)} {'+' if b >= 0 else '−'} {angka(abs(b), 2)}X"
        # Garisnya digambar dari angka di regresi.csv, tidak dihitung ulang di sini
        ujung = np.array([df[X].min(), df[X].max()])
        ax.plot(ujung, a + b * ujung, color=TEKS, linewidth=2, solid_capstyle="round", label=f"garis regresi: {persamaan}")
        galat = nilai.get("galat_baku", "biasa")
        keterangan.append(f"Regresi {persamaan}, R² = {angka(float(nilai['r_kuadrat']), 3)}"
                          + ("" if galat == "biasa" else f", galat baku {galat}"))

    # Minggu bertanda dan minggu berpengaruh diberi nama, supaya bisa dicari di data_mingguan.csv
    diberi_nama = set(bertanda["minggu"]) | (set(berpengaruh["minggu"]) if berpengaruh is not None else set())
    dinamai = df[df["minggu"].isin(diberi_nama)]
    beri_nama_titik(ax, [f"minggu {m}" for m in dinamai["minggu"]], list(zip(dinamai[X], dinamai[Y])), list(zip(df[X], df[Y])))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=3)
    format_sumbu(ax.xaxis, 1)
    format_sumbu(ax.yaxis)
    ax.set_xlabel("Perubahan kurs mingguan (%). Positif berarti rupiah melemah")
    ax.set_ylabel("Skor sentimen")
    rapikan(ax, grid="both")
    kepala(fig, f"Perubahan kurs dan skor sentimen, {len(df)} minggu",
           ". ".join(keterangan) if keterangan else "Garis regresi dan nilai hubungan belum ditampilkan, karena 06_statistik.py --uji belum dijalankan.",
           SUMBER_KEDUANYA)
    return fig


@bergaya
def grafik_confusion(matriks, model_uji):
    fig, ax = kanvas()
    fig.subplots_adjust(left=0.30, right=0.75, top=0.80, bottom=0.12)
    tabel = matriks.set_index("label_manual")
    nilai = tabel.to_numpy(float)
    ax.imshow(nilai, cmap=LinearSegmentedColormap.from_list("biru", RAMP_BIRU), vmin=0, vmax=nilai.max())
    for i in range(nilai.shape[0]):
        for j in range(nilai.shape[1]):
            # Tulisan putih di sel gelap, hitam di sel terang
            ax.text(j, i, angka(nilai[i, j]), ha="center", va="center", fontsize=13,
                    color=PUTIH if nilai[i, j] > nilai.max() * 0.55 else TEKS)
    # Celah putih antarsel, sebagai pemisah tanpa garis tepi
    ax.set_xticks(np.arange(nilai.shape[1] + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(nilai.shape[0] + 1) - 0.5, minor=True)
    ax.grid(which="minor", color=PUTIH, linewidth=3)
    ax.tick_params(which="minor", length=0)
    ax.set_xticks(range(len(tabel.columns)), tabel.columns)
    ax.set_yticks(range(len(tabel.index)), tabel.index)
    ax.set_xlabel("Tebakan model")
    ax.set_ylabel("Label acuan (buatan AI)")
    for sisi in ax.spines.values():
        sisi.set_visible(False)
    rapikan(ax, grid=None)
    info = model_uji.set_index("ukuran")["nilai"]
    kepala(fig, f"Confusion matrix {info['model']} pada {angka(float(info['jumlah_judul_uji']))} judul uji",
           f"Akurasi {angka(float(info['akurasi']), 3)}, macro-F1 {angka(float(info['macro_f1']), 3)}. "
           "Baris: label acuan buatan AI, kolom: tebakan model.", SUMBER_BERITA)
    return fig


def warna_kata(*_, random_state=None, **__):
    # Satu warna (biru) dengan beberapa tingkat gelap, dipilih acak tetapi tetap sama karena random_state=42
    return random_state.choice(RAMP_BIRU[3:])


@bergaya
def grafik_word_cloud(judul):
    fig, ax = kanvas()
    fig.subplots_adjust(left=0.02, right=0.98, top=0.82, bottom=0.07)
    teks = " ".join(judul["judul"].map(untuk_wordcloud)).strip()
    awan = WordCloud(width=2400, height=1100, background_color=PUTIH, collocations=False, font_path=FILE_FONT,
                     color_func=warna_kata, random_state=RANDOM_STATE).generate(teks)
    ax.imshow(awan.to_array(), interpolation="bilinear")
    ax.axis("off")
    kepala(fig, f"Kata yang sering muncul dalam {angka(len(judul))} judul berita",
           "Huruf kecil, tanpa simbol, angka, dan kata umum, lalu diubah ke kata dasar (Sastrawi). Kata rupiah dan dolar tidak ditampilkan.",
           SUMBER_BERITA)
    return fig


# ---------- Menjalankan ----------

def daftar_grafik():
    """(nama PNG, fungsi, file wajib, file tambahan). Dibuat saat dipanggil, supaya selalu memakai folder yang berlaku."""
    t, b = FOLDER_TABEL, FOLDER_BERSIH
    return [
        ("alur_cleaning.png", grafik_alur_cleaning, [t / "alur_cleaning.csv"], []),
        ("judul_per_minggu.png", grafik_judul_per_minggu, [t / "judul_per_minggu.csv"], []),
        ("kurs_mingguan.png", grafik_kurs, [t / "kurs_mingguan.csv"], []),
        ("word_cloud.png", grafik_word_cloud, [b / "judul_bersih.csv"], []),
        ("tren_kurs_sentimen.png", grafik_tren, [b / "data_mingguan.csv"], []),
        ("komposisi_sentimen.png", grafik_komposisi, [b / "data_mingguan.csv"], []),
        ("scatter_kurs_sentimen.png", grafik_scatter, [b / "data_mingguan.csv"],
         [t / "regresi.csv", t / "korelasi.csv", t / "minggu_berpengaruh.csv"]),
        ("confusion_matrix.png", grafik_confusion, [t / "confusion_matrix.csv", t / "model_uji.csv"], []),
    ]


def baca(file):
    return pd.read_csv(file, encoding="utf-8-sig", dtype={"tanda": str, "nilai": str, "id_berita": str})


def main(argumen=None):
    argparse.ArgumentParser(description="Tahap 8: grafik PNG 300 dpi di hasil/grafik/.").parse_args(argumen)
    FOLDER_GRAFIK.mkdir(parents=True, exist_ok=True)
    kode = 0
    for nama, fungsi, wajib, tambahan in daftar_grafik():
        belum = [f.name for f in wajib if not f.exists()]
        if belum:
            print(f"Dilewati  {nama}: {', '.join(belum)} belum ada.")
            continue
        fig = fungsi(*(baca(f) for f in wajib), *(baca(f) if f.exists() else None for f in tambahan))
        try:
            with matplotlib.rc_context(GAYA):
                fig.savefig(FOLDER_GRAFIK / nama, dpi=DPI, facecolor=PUTIH)
        except PermissionError:
            print(f"Gagal     {nama}: file sedang dibuka di program lain. Tutup dulu, lalu ulangi.")
            kode = 1
            continue
        print(f"Dibuat    {nama}")
    return kode


if __name__ == "__main__":
    sys.exit(main())
