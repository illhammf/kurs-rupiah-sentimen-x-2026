"""Tes src/07_visualisasi.py dengan data buatan di folder sementara. Data asli tidak dibaca.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image


def muat(nama):
    spek = importlib.util.spec_from_file_location(nama, Path(__file__).resolve().parents[1] / "src" / f"{nama}.py")
    modul = importlib.util.module_from_spec(spek)
    spek.loader.exec_module(modul)
    return modul


visual = muat("07_visualisasi")
NAN = float("nan")


# ---------- Data buatan ----------

def alur_buatan():
    return pd.DataFrame({"langkah": ["Judul mentah", "Buang URL ganda", 'Hapus awalan "Video:"', "Buang di luar topik"],
                         "sisa": [100, 90, 90, 60], "dibuang": [0, 10, 0, 30], "diubah": [0, 0, 7, 0]})


def per_minggu_buatan():
    return pd.DataFrame({"minggu": range(1, 7), "mulai": pd.date_range("2026-01-05", periods=6, freq="7D").strftime("%Y-%m-%d"),
                         "jumlah_judul": [19, 20, 35, 5, 21, 40]})


def kurs_buatan():
    senin = pd.date_range("2026-01-05", periods=4, freq="7D")
    return pd.DataFrame({"minggu": range(1, 5), "mulai": senin.strftime("%Y-%m-%d"),
                         "selesai": (senin + pd.Timedelta(days=6)).strftime("%Y-%m-%d"),
                         "kurs_akhir": [16834.0, 16880.0, 17000.0, 18423.0], "perubahan_kurs": [0.65, 0.27, 0.71, 8.37], "tanda": ""})


def mingguan_buatan():
    # Minggu 3 tanpa judul: sentimennya kosong, kursnya tetap ada
    senin = pd.date_range("2026-01-05", periods=6, freq="7D")
    return pd.DataFrame({
        "minggu": range(1, 7), "mulai": senin.strftime("%Y-%m-%d"), "selesai": (senin + pd.Timedelta(days=6)).strftime("%Y-%m-%d"),
        "jumlah_judul": [25, 12, 0, 30, 22, 40],
        "persen_positif": [20, 10, NAN, 25, 0, 30],
        "persen_netral": [70, 60, NAN, 55, 50, 40],
        "persen_negatif": [10, 30, NAN, 20, 50, 30],
        "skor_sentimen": [10, -20, NAN, 5, -50, 0],
        "perubahan_kurs": [0.5, -0.2, 1.0, 0.0, -0.8, 0.3],
        "tanda": ["", "judul kurang dari 20", "tanpa judul", "", "", ""],
    })


def regresi_buatan():
    # Sengaja tidak sama dengan garis yang cocok untuk data buatan, supaya ketahuan jika grafik menghitung garisnya sendiri
    return pd.DataFrame({"ukuran": ["persamaan", "konstanta_a", "koefisien_b", "r_kuadrat", "galat_baku"],
                         "nilai": ["Y = 2.00 - 3.00X", "2", "-3", "0.25", "biasa"]})


def korelasi_buatan():
    return pd.DataFrame([{"metode": "Pearson", "koefisien": -0.3, "p_value": 0.04, "peran": "pembanding"},
                         {"metode": "Spearman", "koefisien": -0.41, "p_value": 0.0031, "peran": "utama"}])


def berpengaruh_buatan():
    return pd.DataFrame({"minggu": [5], "perubahan_kurs": [-0.8], "skor_sentimen": [-50], "jumlah_judul": [22], "tanda": [""],
                         "cooks_distance": [0.9], "batas": [0.8]})


def matriks_buatan():
    return pd.DataFrame({"label_manual": ["positif", "netral", "negatif"],
                         "positif": [10, 2, 1], "netral": [3, 80, 9], "negatif": [0, 5, 40]})


def model_uji_buatan():
    return pd.DataFrame({"ukuran": ["model", "jumlah_judul_uji", "akurasi", "macro_f1"], "nilai": ["SVM", "150", "0.867", "0.812"]})


def judul_buatan():
    return pd.DataFrame({"id_berita": ["1", "2", "3"], "minggu": [1, 1, 2],
                         "tanggal_terbit": ["2026-01-05 08:00:00", "2026-01-06 09:00:00", "2026-01-13 10:00:00"],
                         "kategori": "Market", "judul": ["Rupiah Menguat Tajam", "Rupiah Melemah, Pasar Cemas", "Dolar AS Perkasa"],
                         "url": ["u1", "u2", "u3"]})


# ---------- Alat bantu membaca grafik ----------

def semua_teks(fig):
    """Semua tulisan di grafik: judul, catatan, label sumbu, isi legenda, dan tulisan di dalam panel."""
    teks = [t.get_text() for t in fig.texts]
    for ax in fig.axes:
        teks += [ax.get_title(), ax.get_xlabel(), ax.get_ylabel(), *(t.get_text() for t in ax.texts)]
    return [t for t in teks + legenda(fig) if t]


def legenda(fig):
    hasil = []
    for leg in [*fig.legends, *(ax.get_legend() for ax in fig.axes)]:
        if leg:
            hasil += [t.get_text() for t in leg.get_texts()]
    return hasil


def batang_urut_x(ax):
    return sorted(ax.patches, key=lambda p: p.get_x())


def tengah_x(patch):
    return round(patch.get_x() + patch.get_width() / 2, 6)


def titik_berlabel(ax, awalan):
    titik = [tuple(map(float, xy)) for c in ax.collections if c.get_label().startswith(awalan) for xy in c.get_offsets()]
    titik += [(float(x), float(y)) for g in ax.lines if g.get_label().startswith(awalan) for x, y in zip(g.get_xdata(), g.get_ydata())]
    return titik


def garis_berlabel(ax, awalan):
    return [g for g in ax.lines if g.get_label().startswith(awalan)]


# ---------- Tes ----------

class TesFormatAngka(unittest.TestCase):
    def test_angka_memakai_titik_ribuan_dan_koma_desimal(self):
        self.assertEqual(visual.angka(1617), "1.617")
        self.assertEqual(visual.angka(18423.0), "18.423")
        self.assertEqual(visual.angka(38.4, 1), "38,4")
        self.assertEqual(visual.angka(0.5, 2), "0,50")
        self.assertEqual(visual.angka(1234567.891, 1), "1.234.567,9")

    def test_angka_negatif_memakai_tanda_minus(self):
        self.assertEqual(visual.angka(-0.8031, 2), "−0,80")
        self.assertEqual(visual.angka(-2180), "−2.180")

    def test_tanggal_ditulis_dengan_nama_bulan_indonesia(self):
        self.assertEqual(visual.tanggal("2026-01-05"), "5 Januari 2026")
        self.assertEqual(visual.tanggal("2026-12-20"), "20 Desember 2026")


class TesTeksWordCloud(unittest.TestCase):
    def test_huruf_kecil_tanpa_simbol_angka_dan_kata_umum_lalu_kata_dasar(self):
        self.assertEqual(visual.untuk_wordcloud("Rupiah Menguat Tajam ke Rp16.880/US$, Pasar Lega!"), "kuat tajam pasar lega")

    def test_kata_rupiah_dan_dolar_tidak_ditampilkan(self):
        self.assertEqual(visual.untuk_wordcloud("Dolar Dollar Rupiah"), "")


class TesAlurCleaning(unittest.TestCase):
    def setUp(self):
        self.fig = visual.grafik_alur_cleaning(alur_buatan())
        self.ax = self.fig.axes[0]

    def baris_dari_atas(self):
        """Batang dan label baris, diurutkan dari atas ke bawah seperti yang terlihat di gambar."""
        label = {round(t.get_position()[1], 6): t.get_text() for t in self.ax.get_yticklabels()}
        batang = sorted(self.ax.patches, key=lambda p: p.get_y(), reverse=not self.ax.yaxis_inverted())
        return [(label[round(p.get_y() + p.get_height() / 2, 6)], p.get_width()) for p in batang]

    def test_baris_mengikuti_urutan_langkah_dan_panjangnya_sisa_judul(self):
        self.assertEqual(self.baris_dari_atas(), [("Judul mentah", 100), ("Buang URL ganda (10 dibuang)", 90),
                                                  ('Hapus awalan "Video:" (7 judul diubah)', 90), ("Buang di luar topik (30 dibuang)", 60)])

    def test_nilai_di_ujung_batang_dari_data(self):
        self.assertEqual(sorted(t.get_text() for t in self.ax.texts), ["100", "60", "90", "90"])

    def test_judul_grafik_menyebut_jumlah_awal_dan_akhir_dari_data(self):
        self.assertTrue(any("100" in t and "60" in t for t in semua_teks(self.fig)))

    def test_label_langkah_yang_panjang_tetap_utuh_di_dalam_gambar(self):
        # Langkah terpanjang di data asli; dulu awal tulisannya terpotong di tepi kiri gambar
        alur = alur_buatan()
        alur.loc[1, "langkah"] = "Buang di luar 5 Januari - 20 Desember 2026"
        fig = visual.grafik_alur_cleaning(alur)
        renderer = FigureCanvasAgg(fig).get_renderer()
        for label in fig.axes[0].get_yticklabels():
            self.assertGreaterEqual(label.get_window_extent(renderer).x0, 0, label.get_text())

    def test_awal_label_terpanjang_sejajar_dengan_judul_pada_resolusi_simpan(self):
        # Diukur pada dpi yang dipakai saat menyimpan PNG, karena lebar huruf sedikit berubah menurut dpi
        alur = alur_buatan()
        alur.loc[1, "langkah"] = "Buang di luar 5 Januari - 20 Desember 2026"
        fig = visual.grafik_alur_cleaning(alur)
        fig.set_dpi(visual.DPI)
        renderer = FigureCanvasAgg(fig).get_renderer()
        awal_label = min(t.get_window_extent(renderer).x0 for t in fig.axes[0].get_yticklabels())
        awal_judul = fig.texts[0].get_window_extent(renderer).x0
        self.assertAlmostEqual(awal_label, awal_judul, delta=3)


class TesJudulPerMinggu(unittest.TestCase):
    def setUp(self):
        self.fig = visual.grafik_judul_per_minggu(per_minggu_buatan(), batas=20)
        self.ax = self.fig.axes[0]

    def test_minggu_di_bawah_batas_berwarna_lain_dan_tepat_batas_tidak(self):
        warna = [tuple(p.get_facecolor()) for p in batang_urut_x(self.ax)]
        self.assertEqual(len(warna), 6)
        self.assertEqual(warna[0], warna[3])          # 19 dan 5 judul: diberi tanda
        self.assertEqual(warna[1], warna[2])          # 20 judul tepat di batas: cukup
        self.assertNotEqual(warna[0], warna[1])
        self.assertEqual(len({warna[1], warna[2], warna[4], warna[5]}), 1)

    def test_tinggi_batang_sama_dengan_jumlah_judul(self):
        self.assertEqual([p.get_height() for p in batang_urut_x(self.ax)], [19, 20, 35, 5, 21, 40])

    def test_garis_batas_di_nilai_batas(self):
        garis = garis_berlabel(self.ax, "batas")
        self.assertEqual(len(garis), 1)
        self.assertTrue(all(y == 20 for y in garis[0].get_ydata()))

    def test_angka_hanya_ditulis_untuk_minggu_yang_kurang(self):
        self.assertEqual(sorted(t.get_text() for t in self.ax.texts if t.get_text().isdigit()), ["19", "5"])

    def test_sumber_disebut(self):
        self.assertTrue(any("CNBC Indonesia" in t for t in semua_teks(self.fig)))


class TesKurs(unittest.TestCase):
    def setUp(self):
        self.fig = visual.grafik_kurs(kurs_buatan())
        self.ax = self.fig.axes[0]

    def test_garis_dari_kurs_akhir_dan_kedua_ujungnya_diberi_label(self):
        garis = garis_berlabel(self.ax, "kurs")
        self.assertEqual(len(garis), 1)
        self.assertEqual(list(garis[0].get_xdata()), [1, 2, 3, 4])
        self.assertEqual(list(garis[0].get_ydata()), [16834, 16880, 17000, 18423])
        self.assertIn("Rp16.834", [t.get_text() for t in self.ax.texts])
        self.assertIn("Rp18.423", [t.get_text() for t in self.ax.texts])

    def test_periode_dan_sumber_dari_data(self):
        teks = " ".join(semua_teks(self.fig))
        self.assertIn("5 Januari 2026", teks)
        self.assertIn("1 Februari 2026", teks)
        self.assertIn("Bank Indonesia", teks)

    def test_label_ujung_tidak_keluar_dari_area_grafik(self):
        # Dengan 50 minggu, titik pertama dan terakhir sangat dekat dengan tepi area grafik
        senin = pd.date_range("2026-01-05", periods=50, freq="7D")
        kurs = pd.DataFrame({"minggu": range(1, 51), "mulai": senin.strftime("%Y-%m-%d"),
                             "selesai": (senin + pd.Timedelta(days=6)).strftime("%Y-%m-%d"),
                             "kurs_akhir": np.linspace(16834, 18423, 50), "tanda": ""})
        fig = visual.grafik_kurs(kurs)
        ax = fig.axes[0]
        renderer = FigureCanvasAgg(fig).get_renderer()
        area = ax.get_window_extent(renderer)
        for label in ax.texts:
            kotak = label.get_window_extent(renderer)
            self.assertGreaterEqual(kotak.x0, area.x0, label.get_text())
            self.assertLessEqual(kotak.x1, area.x1, label.get_text())


class TesTren(unittest.TestCase):
    def setUp(self):
        self.fig = visual.grafik_tren(mingguan_buatan())

    def test_kurs_dan_sentimen_di_dua_panel_terpisah_bukan_dua_sumbu_y(self):
        self.assertEqual(len(self.fig.axes), 2)
        atas, bawah = (ax.get_position() for ax in self.fig.axes)
        self.assertGreaterEqual(atas.y0, bawah.y1)

    def test_batang_kurs_dari_data(self):
        batang = batang_urut_x(self.fig.axes[0])
        self.assertEqual([tengah_x(p) for p in batang], [1, 2, 3, 4, 5, 6])
        self.assertEqual([p.get_height() for p in batang], [0.5, -0.2, 1.0, 0.0, -0.8, 0.3])

    def test_garis_sentimen_dari_data_tanpa_mengisi_minggu_kosong(self):
        garis = garis_berlabel(self.fig.axes[1], "skor sentimen")
        self.assertEqual(len(garis), 1)
        np.testing.assert_array_equal(garis[0].get_ydata(), [10, -20, NAN, 5, -50, 0])

    def test_minggu_bertanda_ditandai_di_panel_sentimen(self):
        self.assertEqual(titik_berlabel(self.fig.axes[1], "minggu bertanda"), [(2.0, -20.0)])
        self.assertTrue(any("judul kurang dari 20" in t for t in legenda(self.fig)))


class TesKomposisi(unittest.TestCase):
    def setUp(self):
        self.fig = visual.grafik_komposisi(mingguan_buatan())
        self.ax = self.fig.axes[0]
        self.seri = {c.get_label(): {tengah_x(p): p for p in c} for c in self.ax.containers}

    def test_tiap_minggu_bertumpuk_negatif_netral_positif_sampai_100(self):
        self.assertEqual(set(self.seri), {"positif", "netral", "negatif"})
        neg, net, pos = (self.seri[n][1] for n in ["negatif", "netral", "positif"])
        self.assertEqual([(p.get_y(), p.get_height()) for p in (neg, net, pos)], [(0, 10), (10, 70), (80, 20)])
        for minggu in [1, 2, 4, 5, 6]:
            self.assertAlmostEqual(sum(self.seri[n][minggu].get_height() for n in self.seri), 100)

    def test_minggu_tanpa_judul_tidak_digambar(self):
        for nama, batang in self.seri.items():
            self.assertNotIn(3, batang, nama)

    def test_legenda_berurutan_seperti_tumpukan(self):
        self.assertEqual(legenda(self.fig), ["positif", "netral", "negatif"])


class TesScatter(unittest.TestCase):
    def test_titik_dari_minggu_yang_punya_kurs_dan_sentimen(self):
        ax = visual.grafik_scatter(mingguan_buatan()).axes[0]
        titik = {(round(x, 6), round(y, 6)) for c in ax.collections for x, y in c.get_offsets()}
        self.assertEqual(titik, {(0.5, 10), (-0.2, -20), (0.0, 5), (-0.8, -50), (0.3, 0)})

    def test_minggu_bertanda_digambar_terpisah(self):
        ax = visual.grafik_scatter(mingguan_buatan()).axes[0]
        self.assertEqual(titik_berlabel(ax, "minggu bertanda"), [(-0.2, -20.0)])

    def test_sebelum_uji_tidak_ada_garis_regresi_dan_angka_hubungan(self):
        fig = visual.grafik_scatter(mingguan_buatan())
        self.assertEqual(garis_berlabel(fig.axes[0], "garis regresi"), [])
        teks = " ".join(semua_teks(fig))
        for kata in ["R²", "Spearman", "Pearson", "p ="]:
            self.assertNotIn(kata, teks)

    def test_garis_regresi_memakai_angka_dari_regresi_csv(self):
        fig = visual.grafik_scatter(mingguan_buatan(), regresi_buatan(), korelasi_buatan())
        garis = garis_berlabel(fig.axes[0], "garis regresi")
        self.assertEqual(len(garis), 1)
        x, y = np.asarray(garis[0].get_xdata(), float), np.asarray(garis[0].get_ydata(), float)
        np.testing.assert_allclose(y, 2 - 3 * x)
        self.assertEqual((x.min(), x.max()), (-0.8, 0.5))

    def test_keterangan_hubungan_dari_file_hasil_uji(self):
        teks = " ".join(semua_teks(visual.grafik_scatter(mingguan_buatan(), regresi_buatan(), korelasi_buatan())))
        for bagian in ["Y = 2,00 − 3,00X", "R² = 0,250", "Spearman", "ρ = −0,410", "p = 0,003"]:
            self.assertIn(bagian, teks)

    def test_label_minggu_yang_berdekatan_tidak_saling_menumpuk(self):
        data = mingguan_buatan()
        # Empat minggu bertanda hampir di titik yang sama
        for m, xy in zip([1, 2, 4, 6], [(-0.2, -20), (-0.21, -20.5), (-0.19, -19.6), (-0.2, -21)]):
            data.loc[data["minggu"] == m, ["perubahan_kurs", "skor_sentimen", "tanda"]] = [*xy, "judul kurang dari 20"]
        fig = visual.grafik_scatter(data)
        renderer = FigureCanvasAgg(fig).get_renderer()
        kotak = [t.get_window_extent(renderer) for t in fig.axes[0].texts if t.get_text().startswith("minggu")]
        self.assertEqual(len(kotak), 4)
        for i in range(4):
            for j in range(i + 1, 4):
                self.assertFalse(kotak[i].overlaps(kotak[j]), (i, j))

    def test_minggu_berpengaruh_diberi_nama(self):
        ax = visual.grafik_scatter(mingguan_buatan(), berpengaruh=berpengaruh_buatan()).axes[0]
        self.assertIn("minggu 5", [t.get_text() for t in ax.texts])


class TesConfusionMatrix(unittest.TestCase):
    def setUp(self):
        self.fig = visual.grafik_confusion(matriks_buatan(), model_uji_buatan())
        self.ax = self.fig.axes[0]

    def test_angka_sel_dari_file_baris_label_manual_kolom_tebakan(self):
        sel = {(round(t.get_position()[0]), round(t.get_position()[1])): t.get_text() for t in self.ax.texts}
        matriks = matriks_buatan().set_index("label_manual")
        for i, baris in enumerate(matriks.index):
            for j, kolom in enumerate(matriks.columns):
                self.assertEqual(sel[(j, i)], str(matriks.loc[baris, kolom]))

    def test_label_pembanding_disebut_buatan_ai(self):
        # Label pembandingnya dibuat AI, jadi grafiknya tidak boleh memberi kesan dilabeli manusia
        tulisan = " ".join([self.ax.get_ylabel(), *(t.get_text() for t in self.fig.texts)])
        self.assertIn("AI", tulisan)
        self.assertNotIn("manual", tulisan)

    def test_nama_sumbu_dari_file(self):
        self.assertEqual([t.get_text() for t in self.ax.get_xticklabels()], ["positif", "netral", "negatif"])
        self.assertEqual([t.get_text() for t in self.ax.get_yticklabels()], ["positif", "netral", "negatif"])

    def test_judul_menyebut_model_jumlah_uji_dan_kinerja_dari_file(self):
        teks = " ".join(semua_teks(self.fig))
        for bagian in ["SVM", "150", "0,867", "0,812"]:
            self.assertIn(bagian, teks)


class TesMain(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        akar = Path(self.tmp.name)
        self.tabel, self.bersih, self.grafik = akar / "tabel", akar / "bersih", akar / "grafik"
        self.tabel.mkdir()
        self.bersih.mkdir()
        for nama, nilai in [("FOLDER_TABEL", self.tabel), ("FOLDER_BERSIH", self.bersih), ("FOLDER_GRAFIK", self.grafik)]:
            tambal = mock.patch.object(visual, nama, nilai)
            tambal.start()
            self.addCleanup(tambal.stop)

    def tearDown(self):
        self.tmp.cleanup()

    def tulis(self, df, file):
        df.to_csv(file, index=False, encoding="utf-8-sig")

    def jalankan(self):
        keluaran = io.StringIO()
        with contextlib.redirect_stdout(keluaran):
            kode = visual.main([])
        return kode, keluaran.getvalue()

    def test_hanya_grafik_yang_masukannya_ada_yang_dibuat(self):
        self.tulis(alur_buatan(), self.tabel / "alur_cleaning.csv")
        self.tulis(per_minggu_buatan(), self.tabel / "judul_per_minggu.csv")
        kode, keluaran = self.jalankan()
        self.assertEqual(kode, 0)
        self.assertEqual({f.name for f in self.grafik.iterdir()}, {"alur_cleaning.png", "judul_per_minggu.png"})
        self.assertIn("data_mingguan.csv", keluaran)
        self.assertIn("confusion_matrix.csv", keluaran)

    def test_grafik_disimpan_300_dpi(self):
        self.tulis(alur_buatan(), self.tabel / "alur_cleaning.csv")
        self.jalankan()
        with Image.open(self.grafik / "alur_cleaning.png") as gambar:
            self.assertEqual(tuple(round(d) for d in gambar.info["dpi"]), (300, 300))

    def test_semua_grafik_dibuat_jika_semua_masukan_ada(self):
        for df, file in [(alur_buatan(), self.tabel / "alur_cleaning.csv"), (per_minggu_buatan(), self.tabel / "judul_per_minggu.csv"),
                         (kurs_buatan(), self.tabel / "kurs_mingguan.csv"), (judul_buatan(), self.bersih / "judul_bersih.csv"),
                         (mingguan_buatan(), self.bersih / "data_mingguan.csv"), (regresi_buatan(), self.tabel / "regresi.csv"),
                         (korelasi_buatan(), self.tabel / "korelasi.csv"), (berpengaruh_buatan(), self.tabel / "minggu_berpengaruh.csv"),
                         (matriks_buatan(), self.tabel / "confusion_matrix.csv"), (model_uji_buatan(), self.tabel / "model_uji.csv")]:
            self.tulis(df, file)
        kode, _ = self.jalankan()
        self.assertEqual(kode, 0)
        self.assertEqual({f.name for f in self.grafik.iterdir()},
                         {"alur_cleaning.png", "judul_per_minggu.png", "kurs_mingguan.png", "word_cloud.png", "tren_kurs_sentimen.png",
                          "komposisi_sentimen.png", "scatter_kurs_sentimen.png", "confusion_matrix.png"})


if __name__ == "__main__":
    unittest.main()
