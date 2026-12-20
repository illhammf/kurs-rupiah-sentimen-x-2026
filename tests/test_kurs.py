"""Tes src/02_kurs_mingguan.py dengan file Excel buatan yang bentuknya sama dengan unduhan Bank Indonesia.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd
from openpyxl import Workbook

FILE_SKRIP = Path(__file__).resolve().parents[1] / "src" / "02_kurs_mingguan.py"
spek = importlib.util.spec_from_file_location("kurs_mingguan", FILE_SKRIP)
kurs = importlib.util.module_from_spec(spek)
spek.loader.exec_module(kurs)


def buat_excel(file, baris, kepala=("NO", "Tanggal", "Kurs")):
    ws = Workbook()
    ws.active.append([])
    ws.active["A3"] = "Informasi Kurs Jisdor"
    for kolom, isi in enumerate(kepala, 1):
        ws.active.cell(5, kolom, isi)
    for i, (tanggal, nilai) in enumerate(baris, 1):
        for kolom, isi in enumerate([i, f"{tanggal} 12:00:00 AM" if tanggal else tanggal, nilai], 1):
            ws.active.cell(5 + i, kolom, isi)
    ws.save(file)


NORMAL = [("12/31/2025", "16.700,00"), ("1/2/2026", "16.000,00"),      # sebelum minggu 1
          ("1/5/2026", "16.100,00"), ("1/9/2026", "16.160,00"),        # minggu 1
          ("1/12/2026", "16.079,20"),                                   # minggu 2, hanya satu hari
          ("1/26/2026", "16.200,00"),                                   # minggu 3 kosong, ini minggu 4
          ("2/2/2026", "16.362,00"), ("12/18/2026", "18.000,00")]


class TesKurs(unittest.TestCase):
    def setUp(self):
        sementara = tempfile.TemporaryDirectory()
        self.addCleanup(sementara.cleanup)
        self.file = Path(sementara.name) / "jisdor.xlsx"

    def baca(self, baris, **lain):
        buat_excel(self.file, baris, **lain)
        return kurs.baca_jisdor(self.file)

    def test_tanggal_amerika_dan_angka_indonesia(self):
        df = self.baca(NORMAL)
        self.assertEqual(str(df["tanggal"].iloc[1].date()), "2026-01-02")   # 2 Januari, bukan 1 Februari
        self.assertEqual(df["kurs"].iloc[[0, 4]].tolist(), [16700.0, 16079.2])

    def test_isi_yang_salah_tidak_dibaca_diam_diam(self):
        salah = {
            "tanggal ganda": [*NORMAL, ("12/18/2026", "18.001,00")],
            "tanggal tidak urut": [NORMAL[1], NORMAL[0], *NORMAL[2:]],
            "akhir pekan": [*NORMAL[:2], ("1/4/2026", "16.000,00"), *NORMAL[2:]],
            "hari dan bulan tertukar": [*NORMAL, ("19/12/2026", "18.000,00")],
            "format angka Amerika": [*NORMAL[:-1], ("12/18/2026", "18,000.00")],
            "angka tanpa ribuan": [*NORMAL[:-1], ("12/18/2026", "18,00")],
            "kurs kosong": [*NORMAL[:-1], ("12/18/2026", None)],
            "tanggal kosong": [*NORMAL[:-1], (None, "18.000,00")],
        }
        for nama, baris in salah.items():
            with self.subTest(nama), self.assertRaises(ValueError):
                self.baca(baris)
        with self.assertRaises(ValueError):
            self.baca(NORMAL, kepala=("NO", "Kurs", "Tanggal"))

    def test_perubahan_mingguan_dan_minggu_kosong(self):
        tabel = kurs.hitung_mingguan(self.baca(NORMAL)).set_index("minggu")
        self.assertEqual(list(tabel.index), list(range(1, 51)))
        # Minggu 1 dibandingkan dengan 2 Januari, memakai kurs terakhir minggu itu: (16160 - 16000) / 16000
        self.assertAlmostEqual(tabel.loc[1, "perubahan_kurs"], 1.0)
        self.assertAlmostEqual(tabel.loc[2, "perubahan_kurs"], -0.5)
        self.assertEqual(tabel.loc[1, ["mulai", "selesai", "hari_kurs", "tanggal_kurs_akhir"]].tolist(),
                         ["2026-01-05", "2026-01-11", 2, "2026-01-09"])
        # Minggu 3 kosong, jadi minggu 4 juga tidak punya pembanding. Keduanya tidak diisi perkiraan
        self.assertEqual(tabel.loc[[2, 3, 4], "tanda"].tolist(), ["", "tanpa kurs", "minggu sebelumnya tanpa kurs"])
        self.assertTrue(tabel.loc[[3, 4], "perubahan_kurs"].isna().all())
        self.assertAlmostEqual(tabel.loc[5, "perubahan_kurs"], 1.0)
        self.assertEqual((tabel.loc[50, "kurs_akhir"], tabel.loc[50, "selesai"]), (18000.0, "2026-12-20"))

    def test_harus_ada_kurs_sebelum_minggu_pertama(self):
        with self.assertRaises(ValueError):
            kurs.hitung_mingguan(self.baca(NORMAL[2:]))

    def test_file_asli_tidak_berubah(self):
        buat_excel(self.file, NORMAL)
        isi, folder = self.file.read_bytes(), self.file.parent
        with mock.patch.object(kurs, "FILE_ASLI", self.file), mock.patch.object(kurs, "FILE_HARIAN", folder / "jisdor.csv"), \
                mock.patch.object(kurs, "FILE_MINGGUAN", folder / "tabel" / "mingguan.csv"), \
                contextlib.redirect_stdout(io.StringIO()) as layar:
            self.assertEqual(kurs.main(), 0)
        self.assertEqual(self.file.read_bytes(), isi)
        harian = pd.read_csv(folder / "jisdor.csv", encoding="utf-8-sig")
        self.assertEqual(harian.iloc[1].tolist(), ["2026-01-02", 16000.0])
        self.assertEqual(len(pd.read_csv(folder / "tabel" / "mingguan.csv", encoding="utf-8-sig")), 50)
        self.assertIn("3", layar.getvalue())


if __name__ == "__main__":
    unittest.main()
