"""Tes src/05_mingguan.py dengan data buatan di folder sementara. Data asli tidak dibaca.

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


def muat(nama):
    spek = importlib.util.spec_from_file_location(nama, Path(__file__).resolve().parents[1] / "src" / f"{nama}.py")
    modul = importlib.util.module_from_spec(spek)
    spek.loader.exec_module(modul)
    return modul


mingguan, cleaning = muat("05_mingguan"), muat("02_cleaning")


def kurs_buatan():
    senin = pd.date_range("2026-01-05", periods=50, freq="7D")
    df = pd.DataFrame({"minggu": range(1, 51), "mulai": senin.strftime("%Y-%m-%d"), "selesai": (senin + pd.Timedelta(days=6)).strftime("%Y-%m-%d"),
                       "kurs_akhir": 16000.0, "perubahan_kurs": 0.5, "tanda": ""})
    df.loc[df["minggu"] == 12, ["kurs_akhir", "perubahan_kurs", "tanda"]] = [None, None, "tanpa kurs"]
    df.loc[df["minggu"] == 13, ["perubahan_kurs", "tanda"]] = [None, "minggu sebelumnya tanpa kurs"]
    return df


def judul_buatan(isi):
    """isi: {minggu: (positif, netral, negatif)}"""
    return pd.DataFrame([(m, s) for m, jumlah in isi.items() for s, n in zip(["positif", "netral", "negatif"], jumlah) for _ in range(n)],
                        columns=["minggu", "sentimen"])


class TesGabung(unittest.TestCase):
    def setUp(self):
        isi = {m: (5, 15, 5) for m in range(1, 51) if m != 7}         # minggu 7 tidak punya judul sama sekali
        isi.update({1: (10, 20, 10), 2: (3, 9, 18), 3: (4, 10, 5), 4: (0, 0, 20)})
        self.tabel = mingguan.gabung(judul_buatan(isi), kurs_buatan(), 1, 50).set_index("minggu")

    def test_persentase_dan_skor_sama_dengan_hitungan_tangan(self):
        # Minggu 2: 3, 9, dan 18 dari 30 judul
        self.assertEqual(self.tabel.loc[2, ["persen_positif", "persen_netral", "persen_negatif", "skor_sentimen", "jumlah_judul"]].tolist(),
                         [10, 30, 60, -50, 30])
        self.assertEqual(self.tabel.loc[4, "skor_sentimen"], -100)
        self.assertEqual(self.tabel.loc[1, "skor_sentimen"], 0)
        persen = self.tabel[["persen_positif", "persen_netral", "persen_negatif"]].drop(7).sum(axis=1)
        self.assertTrue(((persen - 100).abs() < 1e-9).all())

    def test_minggu_kosong_tidak_diisi_perkiraan(self):
        self.assertEqual(len(self.tabel), 50)
        self.assertEqual(self.tabel.loc[7, "jumlah_judul"], 0)
        self.assertTrue(self.tabel.loc[7, ["skor_sentimen", "persen_positif", "persen_netral", "persen_negatif"]].isna().all())
        self.assertEqual(self.tabel.loc[7, "tanda"], "tanpa judul")
        self.assertTrue(self.tabel.loc[[12, 13], "perubahan_kurs"].isna().all())

    def test_tanda(self):
        self.assertEqual(self.tabel.loc[3, "tanda"], "judul kurang dari 20")    # 19 judul
        self.assertEqual(self.tabel.loc[4, "tanda"], "")                        # tepat 20 judul
        self.assertEqual(self.tabel.loc[[12, 13], "tanda"].tolist(), ["tanpa kurs", "minggu sebelumnya tanpa kurs"])

    def test_dua_tanda_sekaligus(self):
        tabel = mingguan.gabung(judul_buatan({12: (1, 1, 1)}), kurs_buatan(), 1, 50).set_index("minggu")
        self.assertEqual(tabel.loc[12, "tanda"], "judul kurang dari 20; tanpa kurs")

    def test_periode_lebih_pendek(self):
        tabel = mingguan.gabung(judul_buatan({15: (9, 9, 9), 16: (9, 9, 9)}), kurs_buatan(), 16, 50)
        self.assertEqual((len(tabel), tabel["minggu"].min(), tabel["minggu"].max()), (35, 16, 50))

    def test_label_asing_ditolak(self):
        with self.assertRaisesRegex(ValueError, "buang"):
            mingguan.gabung(pd.DataFrame({"minggu": [1], "sentimen": ["buang"]}), kurs_buatan(), 1, 50)

    def test_batas_sama_dengan_cleaning(self):
        self.assertEqual((mingguan.MIN_JUDUL, mingguan.JUMLAH_MINGGU), (cleaning.MIN_JUDUL, cleaning.JUMLAH_MINGGU))


class TesJalan(unittest.TestCase):
    def test_dari_file_ke_file(self):
        with tempfile.TemporaryDirectory() as f, contextlib.redirect_stdout(io.StringIO()) as layar:
            bersih, tabel = Path(f) / "bersih", Path(f) / "tabel"
            bersih.mkdir(), tabel.mkdir()
            with mock.patch.object(mingguan, "FOLDER_BERSIH", bersih), mock.patch.object(mingguan, "FOLDER_TABEL", tabel):
                self.assertEqual(mingguan.main([]), 1)
                self.assertIn("judul_sentimen.csv belum ada", layar.getvalue())
                judul_buatan({m: (5, 15, 5) for m in range(20, 51)}).to_csv(bersih / "judul_sentimen.csv", index=False, encoding="utf-8-sig")
                kurs_buatan().to_csv(tabel / "kurs_mingguan.csv", index=False, encoding="utf-8-sig")
                self.assertEqual(mingguan.main(["--dari", "20"]), 0)
                self.assertIn("31 dari 31 minggu", layar.getvalue())
                self.assertIn("Cukup untuk analisis mingguan", layar.getvalue())
                self.assertEqual(len(pd.read_csv(bersih / "data_mingguan.csv")), 31)
                # Keadaan data JISDOR yang sebenarnya: tidak ada satu pun tanda, jadi kolomnya kosong semua
                kurs_buatan().assign(perubahan_kurs=0.5, tanda="").to_csv(tabel / "kurs_mingguan.csv", index=False, encoding="utf-8-sig")
                with warnings.catch_warnings():
                    warnings.simplefilter("error")
                    self.assertEqual(mingguan.main(["--dari", "20"]), 0)
                self.assertIn("Tidak ada minggu yang diberi tanda", layar.getvalue())


if __name__ == "__main__":
    unittest.main()
