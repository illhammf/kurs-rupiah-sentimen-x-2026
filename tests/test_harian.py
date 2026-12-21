"""Tes src/05_harian.py dengan judul dan kurs buatan di folder sementara. Data asli tidak dibaca.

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

import pandas as pd


def muat(nama, folder="src"):
    spek = importlib.util.spec_from_file_location(nama, Path(__file__).resolve().parents[1] / folder / f"{nama}.py")
    modul = importlib.util.module_from_spec(spek)
    spek.loader.exec_module(modul)
    return modul


harian, mingguan, tes_kurs = muat("05_harian"), muat("05_mingguan"), muat("test_kurs", "tests")

# Jumat 4 Des sampai Jumat 18 Des 2026. Rabu 9 Des sengaja tanpa kurs, seperti hari libur
KURS = pd.DataFrame({"tanggal": pd.to_datetime(["2026-12-04", "2026-12-07", "2026-12-08", "2026-12-10", "2026-12-11",
                                                "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18"]),
                     "kurs": [16000.0, 16160, 16000, 16100, 16100, 16200, 16300, 16400, 16500, 16600]})


def judul_buatan(isi):
    """isi: {tanggal: (positif, netral, negatif)}"""
    baris = [(f"{t} {9 + i % 10:02d}:00:00", s) for t, jumlah in isi.items()
             for s, n in zip(["positif", "netral", "negatif"], jumlah) for i in range(n)]
    return pd.DataFrame(baris, columns=["tanggal_terbit", "sentimen"])


class TesGabung(unittest.TestCase):
    def setUp(self):
        isi = {"2026-12-07": (1, 2, 3), "2026-12-08": (0, 4, 0), "2026-12-09": (2, 2, 0), "2026-12-10": (1, 1, 1),
               "2026-12-12": (5, 0, 0), "2026-12-13": (0, 0, 5),                  # Sabtu dan Minggu
               **{t: (2, 3, 1) for t in ["2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18"]}}
        self.tabel = harian.gabung(judul_buatan(isi), KURS, pd.Timestamp("2026-12-07"), pd.Timestamp("2026-12-20")).set_index("tanggal")

    def test_hanya_hari_kerja(self):
        self.assertEqual(self.tabel.index.tolist()[:5], ["2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11"])
        self.assertEqual(len(self.tabel), 10)
        self.assertEqual(self.tabel["jumlah_judul"].sum(), 6 + 4 + 4 + 3 + 0 + 30)     # judul Sabtu dan Minggu tidak masuk

    def test_perubahan_kurs_dari_hari_kerja_sebelumnya(self):
        self.assertAlmostEqual(self.tabel.loc["2026-12-07", "perubahan_kurs"], 1.0)         # Jumat 16.000 ke Senin 16.160
        self.assertAlmostEqual(self.tabel.loc["2026-12-08", "perubahan_kurs"], -160 / 16160 * 100)
        self.assertEqual(self.tabel.loc["2026-12-11", "perubahan_kurs"], 0)

    def test_hari_tanpa_kurs_tidak_diisi_perkiraan(self):
        self.assertTrue(self.tabel.loc[["2026-12-09", "2026-12-10"], "perubahan_kurs"].isna().all())
        self.assertIn("tanpa kurs", self.tabel.loc["2026-12-09", "tanda"])
        self.assertIn("hari sebelumnya tanpa kurs", self.tabel.loc["2026-12-10", "tanda"])
        self.assertEqual(self.tabel.loc["2026-12-09", "skor_sentimen"], 50)                 # sentimennya tetap dihitung

    def test_skor_dan_tanda_judul(self):
        self.assertAlmostEqual(self.tabel.loc["2026-12-07", "skor_sentimen"], (1 - 3) / 6 * 100)
        self.assertEqual(self.tabel.loc["2026-12-08", "tanda"], "")                          # tepat 4 judul
        self.assertEqual(self.tabel.loc["2026-12-10", "tanda"], "judul kurang dari 4; hari sebelumnya tanpa kurs")
        self.assertTrue(pd.isna(self.tabel.loc["2026-12-11", "skor_sentimen"]))
        self.assertEqual(self.tabel.loc["2026-12-11", "tanda"], "tanpa judul")

    def test_batas_judul_harian_dari_batas_mingguan(self):
        self.assertEqual(harian.MIN_JUDUL_HARIAN, mingguan.MIN_JUDUL / 5)


def tulis_mingguan(file, lengkap):
    """50 minggu, hanya `lengkap` minggu terakhir yang punya kurs dan sentimen."""
    skor = [None] * (50 - lengkap) + [5.0] * lengkap
    pd.DataFrame({"minggu": range(1, 51), "skor_sentimen": skor, "perubahan_kurs": 0.5}).to_csv(file, index=False, encoding="utf-8-sig")


class TesJalan(unittest.TestCase):
    def test_dari_file_ke_file(self):
        with tempfile.TemporaryDirectory() as f, contextlib.redirect_stdout(io.StringIO()) as layar:
            bersih, file_kurs = Path(f) / "bersih", Path(f) / "jisdor.xlsx"
            bersih.mkdir()
            tes_kurs.buat_excel(file_kurs, [(f"{t.month}/{t.day}/{t.year}", f"{k:,.2f}".replace(",", "_").replace(".", ",").replace("_", "."))
                                            for t, k in zip(KURS["tanggal"], KURS["kurs"])])
            with mock.patch.object(harian, "FOLDER_BERSIH", bersih), mock.patch.object(harian, "FILE_KURS", file_kurs):
                self.assertEqual(harian.main([]), 1)
                self.assertIn("data_mingguan.csv belum ada", layar.getvalue())
                # Data mingguan sudah cukup: data harian tidak dibuat sama sekali
                tulis_mingguan(bersih / "data_mingguan.csv", 30)
                self.assertEqual(harian.main([]), 1)
                self.assertIn("30 minggu lengkap", layar.getvalue())
                tulis_mingguan(bersih / "data_mingguan.csv", 17)
                self.assertEqual(harian.main([]), 1)
                self.assertIn("judul_sentimen.csv belum ada", layar.getvalue())
                self.assertFalse((bersih / "data_harian.csv").exists())
                # Hari pertama hanya terambil sebagian (halaman terakhir), jadi bawaannya tidak dipakai
                isi = {"2026-12-04": (0, 0, 1), "2026-12-05": (1, 0, 0),
                       **{t: (2, 3, 1) for t in ["2026-12-07", "2026-12-08", "2026-12-10", "2026-12-21"]}}
                judul_buatan(isi).to_csv(bersih / "judul_sentimen.csv", index=False, encoding="utf-8-sig")
                with warnings.catch_warnings():
                    warnings.simplefilter("error")
                    self.assertEqual(harian.main([]), 0)
                tabel = pd.read_csv(bersih / "data_harian.csv", encoding="utf-8-sig")
                self.assertEqual((tabel["tanggal"].min(), tabel["tanggal"].max()), ("2026-12-07", "2026-12-18"))
                self.assertEqual(tabel["jumlah_judul"].sum(), 18)
                teks = layar.getvalue()
                self.assertIn("1 judul terbit Sabtu atau Minggu", teks)
                self.assertIn("hanya 17 minggu lengkap", teks)
                self.assertIn("7 judul di luar periode", teks)                     # 4 Desember dan 21 Desember
                self.assertEqual(harian.main(["--dari", "2026-12-04"]), 0)
                self.assertEqual(pd.read_csv(bersih / "data_harian.csv")["jumlah_judul"].sum(), 19)


if __name__ == "__main__":
    unittest.main()
