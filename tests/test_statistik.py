"""Tes src/06_statistik.py dengan data mingguan buatan di folder sementara. Data asli tidak dibaca.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
from scipy import stats

spek = importlib.util.spec_from_file_location("statistik", Path(__file__).resolve().parents[1] / "src" / "06_statistik.py")
statistik = importlib.util.module_from_spec(spek)
spek.loader.exec_module(statistik)


def normal_rapi(n, urutan):
    """Angka yang pasti mendekati normal: kuantil normal yang urutannya diacak."""
    return np.random.default_rng(urutan).permutation(stats.norm.ppf((np.arange(n) + 0.5) / n))


def data(x, y):
    """x: perubahan kurs, y: skor sentimen. Persen netral dibuat acak supaya ketiganya tetap berjumlah 100."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    sisa = 100 - np.abs(y)
    netral = sisa * np.random.default_rng(0).uniform(0.4, 0.9, len(y))
    positif = (100 - netral + y) / 2
    return pd.DataFrame({"minggu": range(1, len(x) + 1), "jumlah_judul": 25, "persen_positif": positif, "persen_netral": netral,
                         "persen_negatif": positif - y, "skor_sentimen": y, "kurs_akhir": 16000.0, "perubahan_kurs": x, "tanda": ""})


def berkorelasi(n=50):
    x = normal_rapi(n, 1)
    return data(x * 0.8, -25 * x + 10 * normal_rapi(n, 2) - 5)


def tanpa_korelasi(n=50):
    """Bagian y yang searah x dibuang, jadi korelasi Pearson-nya tepat nol."""
    x, y = normal_rapi(n, 1), normal_rapi(n, 2)
    return data(x, 15 * (y - x * (x @ y) / (x @ x)))


class Dasar(unittest.TestCase):
    def setUp(self):
        sementara = tempfile.TemporaryDirectory()
        self.addCleanup(sementara.cleanup)
        self.bersih, self.tabel = Path(sementara.name) / "bersih", Path(sementara.name) / "tabel"
        self.bersih.mkdir()
        for nama, nilai in [("FOLDER_BERSIH", self.bersih), ("FOLDER_TABEL", self.tabel)]:
            tambalan = mock.patch.object(statistik, nama, nilai)
            tambalan.start()
            self.addCleanup(tambalan.stop)

    def jalankan(self, *argumen):
        with contextlib.redirect_stdout(io.StringIO()) as layar:
            kode = statistik.main(list(argumen))
        self.layar = layar.getvalue()
        return kode

    def simpan(self, df):
        df.to_csv(self.bersih / "data_mingguan.csv", index=False, encoding="utf-8-sig")

    def semua(self, df, linear="ya", pencilan="tidak"):
        self.simpan(df)
        self.assertEqual(self.jalankan("--periksa"), 0)
        self.assertEqual(self.jalankan("--uji", "--linear", linear, "--pencilan", pencilan), 0)

    def baca(self, nama, indeks=None):
        df = pd.read_csv(self.tabel / nama, encoding="utf-8-sig", keep_default_na=True)
        return df.set_index(indeks) if indeks else df


class TesBerkorelasi(Dasar):
    def test_hubungan_ditemukan_dan_angkanya_benar(self):
        df = berkorelasi()
        self.semua(df)
        x, y = df["perubahan_kurs"].to_numpy(), df["skor_sentimen"].to_numpy()
        korelasi = self.baca("korelasi.csv", "metode")
        # Dihitung ulang dengan rumus dasar, tanpa fungsi yang dipakai skrip
        zx, zy = x - x.mean(), y - y.mean()
        r = (zx @ zy) / np.sqrt((zx @ zx) * (zy @ zy))
        self.assertAlmostEqual(korelasi.loc["Pearson", "koefisien"], r, places=5)
        self.assertEqual(korelasi["peran"].to_dict(), {"Pearson": "utama", "Spearman": "pembanding"})
        self.assertIn("H0 ditolak", korelasi.loc["Pearson", "keputusan"])
        self.assertIn("lebih negatif", self.layar)
        for kata in ["menyebabkan", "berpengaruh terhadap", "mempengaruhi"]:
            self.assertNotIn(kata, self.layar)
        regresi = self.baca("regresi.csv", "ukuran")["nilai"]
        b = (zx @ zy) / (zx @ zx)
        a = y.mean() - b * x.mean()
        sisa = y - a - b * x
        se = np.sqrt(sisa @ sisa / (len(x) - 2) / (zx @ zx))
        t = stats.t.ppf(0.975, len(x) - 2)
        self.assertEqual(regresi["galat_baku"], "biasa")
        for nama, harapan in [("konstanta_a", a), ("koefisien_b", b), ("batas_bawah_95", b - t * se), ("batas_atas_95", b + t * se), ("r_kuadrat", r * r),
                              ("durbin_watson", (np.diff(sisa) ** 2).sum() / (sisa @ sisa))]:
            self.assertAlmostEqual(float(regresi[nama]), harapan, delta=abs(harapan) * 1e-4, msg=nama)

    def test_p_yang_sangat_kecil_tidak_tertulis_nol(self):
        self.semua(berkorelasi())
        self.assertGreater(self.baca("korelasi.csv")["p_value"].min(), 0)

    def test_deskriptif(self):
        df = berkorelasi()
        self.semua(df)
        baris = self.baca("deskriptif.csv", "variabel").loc["skor_sentimen"]
        y = np.sort(df["skor_sentimen"])
        for nama, harapan in [("n", 50), ("rata_rata", y.sum() / 50), ("median", (y[24] + y[25]) / 2), ("simpangan_baku", np.sqrt(((y - y.mean()) ** 2).sum() / 49)),
                              ("minimum", y[0]), ("maksimum", y[-1])]:
            self.assertAlmostEqual(baris[nama], harapan, places=3, msg=nama)


class TesTanpaKorelasi(Dasar):
    def test_kalimat_kesimpulan(self):
        self.semua(tanpa_korelasi())
        self.assertIn("H0 gagal ditolak", self.baca("korelasi.csv", "metode").loc["Pearson", "keputusan"])
        self.assertIn("belum cukup bukti adanya hubungan", self.layar.lower())
        self.assertNotIn("tidak ada hubungan", self.layar.lower())
        self.assertEqual(self.baca("uji_kepekaan.csv")["keputusan"].unique().tolist(), ["H0 gagal ditolak"])

    def test_salah_menolak_h0_sekitar_5_persen(self):
        acak = np.random.default_rng(42)
        for metode in ["Pearson", "Spearman"]:
            p = [statistik.korelasikan(pd.Series(acak.normal(size=50)), pd.Series(acak.normal(size=50)), metode)[1] for _ in range(1000)]
            self.assertTrue(0.03 < np.mean(np.array(p) < 0.05) < 0.07, metode)


class TesMingguTidakLengkap(Dasar):
    def test_minggu_kosong_dikeluarkan_dan_jumlahnya_dilaporkan(self):
        df = berkorelasi()
        df.loc[5, ["skor_sentimen", "persen_positif", "persen_netral", "persen_negatif", "tanda"]] = [np.nan] * 4 + ["tanpa judul"]
        df.loc[[11, 12], "perubahan_kurs"] = np.nan
        df.loc[[11, 12], "tanda"] = "tanpa kurs"
        self.semua(df)
        self.assertIn("47 dari 50 minggu", self.layar)
        self.assertEqual(self.baca("korelasi.csv")["n"].tolist(), [47, 47])
        self.assertEqual(self.baca("deskriptif.csv")["n"].unique().tolist(), [47])

    def test_35_minggu_tetap_jalan(self):
        self.semua(berkorelasi(35))
        self.assertIn("35 dari 35 minggu", self.layar)
        self.assertIn("ditolak", self.baca("korelasi.csv", "metode").loc["Pearson", "keputusan"])

    def test_kurang_dari_30_minggu_berhenti(self):
        self.simpan(berkorelasi(29))
        for perintah in [["--periksa"], ["--uji", "--linear", "ya", "--pencilan", "tidak"]]:
            self.assertEqual(self.jalankan(*perintah), 1)
            self.assertIn("analisis harian", self.layar)
        self.assertFalse(self.tabel.exists())


class TesMetode(Dasar):
    def test_p_value_hubungan_belum_terlihat_saat_periksa(self):
        self.simpan(berkorelasi())
        self.assertEqual(self.jalankan("--periksa"), 0)
        self.assertEqual({f.name for f in self.tabel.iterdir()}, {"deskriptif.csv", "uji_normalitas.csv", "minggu_berpengaruh.csv"})
        for kata in ["pearson", "spearman", "h0"]:
            self.assertNotIn(kata, self.layar.lower())

    def test_uji_harus_didahului_periksa(self):
        self.simpan(berkorelasi())
        self.assertEqual(self.jalankan("--uji", "--linear", "ya", "--pencilan", "tidak"), 1)
        self.assertIn("--periksa", self.layar)

    def test_keputusan_tidak_bisa_diganti_setelah_hasil_terlihat(self):
        self.semua(berkorelasi())
        isi = (self.tabel / "korelasi.csv").read_bytes()
        self.assertEqual(self.jalankan("--uji", "--linear", "ya", "--pencilan", "ya"), 1)
        self.assertEqual((self.tabel / "korelasi.csv").read_bytes(), isi)
        self.assertEqual(self.jalankan("--uji", "--linear", "ya", "--pencilan", "tidak"), 0)    # keputusan yang sama boleh diulang

    def utama(self):
        return self.baca("korelasi.csv").query("peran == 'utama'")["metode"].tolist()

    def test_spearman_jika_satu_syarat_tidak_terpenuhi(self):
        miring = berkorelasi()
        miring = data(np.exp(1.5 * miring["perubahan_kurs"]), miring["skor_sentimen"])
        for nama, df, linear, pencilan in [("tidak linear", berkorelasi(), "tidak", "tidak"), ("pencilan", berkorelasi(), "ya", "ya"), ("tidak normal", miring, "ya", "tidak")]:
            with self.subTest(nama):
                for f in self.tabel.glob("*.csv"):
                    f.unlink()
                self.semua(df, linear, pencilan)
                self.assertEqual(self.utama(), ["Spearman"])

    def test_skor_yang_sama_di_semua_minggu(self):
        self.simpan(data(normal_rapi(50, 1), np.zeros(50)))
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.assertEqual(self.jalankan("--periksa"), 1)
        self.assertIn("sama di semua minggu", self.layar)

    def test_kelas_yang_tidak_pernah_muncul(self):
        df = berkorelasi()
        df["persen_positif"], df["persen_negatif"] = 0.0, df["skor_sentimen"].rank() + 10
        df["persen_netral"], df["skor_sentimen"] = 100 - df["persen_negatif"], -df["persen_negatif"]
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.semua(df)
        self.assertIn("tidak bisa dihitung", self.baca("korelasi_pelengkap.csv", "variabel").loc["persen_positif", "keputusan"])


class TesResidual(Dasar):
    def test_hac_dipakai_jika_residual_berurutan(self):
        acak, e = np.random.default_rng(3), [0.0]
        for _ in range(49):
            e.append(0.85 * e[-1] + acak.normal())
        self.semua(data(normal_rapi(50, 1), 5 * np.array(e)))
        regresi = self.baca("regresi.csv", "ukuran")["nilai"]
        self.assertLess(float(regresi["durbin_watson"]), 1.5)
        self.assertIn("HAC", regresi["galat_baku"])

    def test_hac_dipakai_jika_sebaran_residual_melebar(self):
        x = normal_rapi(50, 1)
        self.semua(data(x, 5 * x + 4 * np.exp(0.9 * x) * np.random.default_rng(1).choice([-1, 1], 50)))
        regresi = self.baca("regresi.csv", "ukuran")["nilai"]
        self.assertTrue(1.5 < float(regresi["durbin_watson"]) < 2.5)         # jadi penyebabnya hanya sebaran residual
        self.assertLess(float(regresi["breusch_pagan_p"]), 0.05)
        self.assertIn("HAC", regresi["galat_baku"])


class TesPelengkapDanKepekaan(Dasar):
    def test_batas_pelengkap_lebih_ketat(self):
        self.assertEqual(statistik.keputusan(0.03, statistik.ALPHA), "H0 ditolak")
        self.assertEqual(statistik.keputusan(0.03, statistik.ALPHA_PELENGKAP), "H0 gagal ditolak")
        self.semua(berkorelasi())
        tabel = self.baca("korelasi_pelengkap.csv", "variabel")
        self.assertEqual(tabel.index.tolist(), ["persen_positif", "persen_netral", "persen_negatif"])
        self.assertTrue((tabel["alpha"].round(4) == 0.0167).all())
        self.assertGreater(tabel.loc["persen_negatif", "koefisien"], 0)      # rupiah melemah, judul negatif bertambah

    def test_satu_minggu_ekstrem_ketahuan(self):
        df = tanpa_korelasi()
        df.loc[20, ["perubahan_kurs", "skor_sentimen"]] = [9.0, -95.0]       # satu minggu ini saja yang membuat tampak berhubungan
        df.loc[[3, 4], ["tanda", "jumlah_judul"]] = ["judul kurang dari 20", 12]
        self.semua(df, pencilan="ya")
        self.assertIn(21, self.baca("minggu_berpengaruh.csv")["minggu"].tolist())
        tabel = self.baca("uji_kepekaan.csv", "skenario")
        self.assertEqual(tabel["n"].iloc[0], 50)
        self.assertEqual(tabel.loc["tanpa minggu bertanda", "n"], 48)
        self.assertIn("21", tabel.loc["tanpa minggu berpengaruh", "dikeluarkan"])
        self.assertLess(tabel.loc["tanpa minggu berpengaruh", "n"], 50)
        self.assertEqual(len(tabel), 4)

    def test_kesimpulan_yang_berubah_dilaporkan(self):
        df = tanpa_korelasi()
        df.loc[[7, 8, 9, 10], ["perubahan_kurs", "skor_sentimen", "tanda"]] = [[4.0, -90, "judul kurang dari 20"], [-4.0, 90, "judul kurang dari 20"],
                                                                              [4.5, -95, "judul kurang dari 20"], [-4.5, 95, "judul kurang dari 20"]]
        self.simpan(df)
        self.jalankan("--periksa")
        with mock.patch.object(statistik, "pilih_metode", return_value="Pearson"):
            self.jalankan("--uji", "--linear", "ya", "--pencilan", "tidak")
        tabel = self.baca("uji_kepekaan.csv", "skenario")
        self.assertEqual(tabel.loc["tanpa minggu bertanda", "sama_dengan_utama"], "tidak")
        self.assertIn("kesimpulan berubah", self.layar.lower())


class TesHarian(Dasar):
    """Analisis harian memakai kode yang sama dengan mingguan. Yang berbeda hanya file masukan dan folder hasilnya."""
    def simpan_harian(self, df):
        tanggal = pd.bdate_range("2026-08-20", periods=len(df)).strftime("%Y-%m-%d")
        df.drop(columns="minggu").assign(tanggal=tanggal).to_csv(self.bersih / "data_harian.csv", index=False, encoding="utf-8-sig")

    def mingguan_kurang(self, lengkap=17):
        """50 baris mingguan, tetapi hanya `lengkap` minggu terakhir yang punya sentimen, seperti saat crawling terhenti."""
        df = berkorelasi()
        df.loc[: 49 - lengkap, ["skor_sentimen", "persen_positif", "persen_netral", "persen_negatif"]] = np.nan
        self.simpan(df)

    def test_ditolak_jika_mingguan_sudah_30_minggu(self):
        self.simpan_harian(berkorelasi(80))
        for lengkap in [30, 50]:
            self.mingguan_kurang(lengkap)
            for perintah in [["--harian", "--periksa"], ["--harian", "--uji", "--linear", "ya", "--pencilan", "tidak"]]:
                self.assertEqual(self.jalankan(*perintah), 1)
                self.assertIn(f"{lengkap} minggu lengkap", self.layar)
                self.assertIn("tidak dijalankan dan tidak dilaporkan", self.layar)
        self.assertFalse(self.tabel.exists())

    def test_boleh_jika_kurang_dari_30_minggu(self):
        self.mingguan_kurang(29)
        self.simpan_harian(berkorelasi(80))
        self.assertEqual(self.jalankan("--harian", "--periksa"), 0)
        self.assertIn("hanya 29 minggu lengkap", self.layar)

    def test_ditolak_jika_data_mingguan_belum_ada(self):
        self.simpan_harian(berkorelasi(80))
        self.assertEqual(self.jalankan("--harian", "--periksa"), 1)
        self.assertIn("05_mingguan.py", self.layar)
        self.assertFalse(self.tabel.exists())

    def test_hasil_terpisah_dari_mingguan(self):
        self.mingguan_kurang(17)
        self.assertEqual(self.jalankan("--periksa"), 1)                     # mingguan memang tidak bisa diuji
        self.assertIn("analisis harian", self.layar)
        self.simpan_harian(berkorelasi(80))
        self.assertEqual(self.jalankan("--harian", "--periksa"), 0)
        self.assertIn("80 dari 80 hari", self.layar)
        for kata in ["pearson", "spearman", "h0"]:
            self.assertNotIn(kata, self.layar.lower())
        self.assertEqual(self.jalankan("--harian", "--uji", "--linear", "tidak", "--pencilan", "tidak"), 0)
        harian = self.tabel / "harian"
        self.assertEqual(self.baca("harian/korelasi.csv").query("peran == 'utama'")["metode"].tolist(), ["Spearman"])
        self.assertIn("H0 ditolak", self.baca("harian/korelasi.csv")["keputusan"].iloc[0])
        self.assertEqual(self.baca("harian/uji_kepekaan.csv")["skenario"].iloc[2], "tanpa hari berpengaruh")
        self.assertIn("tanggal", self.baca("harian/hari_berpengaruh.csv").columns)
        self.assertEqual([f.name for f in self.tabel.iterdir()], ["harian"])     # tidak ada hasil harian di folder mingguan
        # Keputusan harian juga dikunci, terpisah dari keputusan mingguan
        self.assertEqual(self.jalankan("--harian", "--uji", "--linear", "ya", "--pencilan", "tidak"), 1)
        self.assertTrue((harian / "keputusan_metode.csv").exists())

    def test_harian_harus_didahului_periksa_harian(self):
        self.mingguan_kurang()
        self.simpan_harian(berkorelasi(80))
        self.assertEqual(self.jalankan("--harian", "--uji", "--linear", "ya", "--pencilan", "tidak"), 1)
        self.assertIn("--periksa", self.layar)

    def test_hari_terlalu_sedikit(self):
        self.mingguan_kurang()
        self.simpan_harian(berkorelasi(29))
        self.assertEqual(self.jalankan("--harian", "--periksa"), 1)
        self.assertIn("29 hari", self.layar)
        self.assertNotIn("analisis harian (CLAUDE", self.layar)


if __name__ == "__main__":
    unittest.main()
