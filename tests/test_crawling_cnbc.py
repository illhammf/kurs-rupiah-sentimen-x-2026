"""Tes src/01_crawling_cnbc.py tanpa internet. Halaman CNBC diganti HTML buatan.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import requests

FILE_SKRIP = Path(__file__).resolve().parents[1] / "src" / "01_crawling_cnbc.py"
spek = importlib.util.spec_from_file_location("crawling_cnbc", FILE_SKRIP)
cnbc = importlib.util.module_from_spec(spek)
spek.loader.exec_module(cnbc)


def artikel(waktu, id_berita, judul, label=""):
    return f"""<article><a href="https://www.cnbcindonesia.com/market/{waktu}-17-{id_berita}/slug"><span><img alt="x"/></span>
    <span><h2> {judul} </h2><span>{label}<span class="uppercase">Market</span><span class="text-xs">2 hari yang lalu</span></span></span></a></article>"""


def halaman(*isi):
    return f'<html><a href="/lain">Iklan</a><div>{"".join(isi)}</div></html>'


H1 = halaman(artikel("20261218150508", "3", "Rupiah &amp; Yen Menguat", "<span>VIDEO</span>"), artikel("20261217090000", "2", "IHSG Sepi"))
H2 = halaman(artikel("20261217090000", "2", "IHSG Sepi"), artikel("20251201080000", "1", "Rupiah &amp; Yen Menguat"))


class TesCnbc(unittest.TestCase):
    def jalankan(self, argumen, *jawaban):
        """Hasil: (kode keluar, halaman yang diminta, daftar jeda, tabel hasil atau None)."""
        diminta, jeda, antrean = [], [], iter(jawaban)

        def ambil(alamat, params, timeout):
            diminta.append(params["page"])
            isi = next(antrean)
            if isinstance(isi, Exception):
                raise isi
            kode, teks = isi if isinstance(isi, tuple) else (200, isi)
            return mock.Mock(status_code=kode, content=teks.encode())

        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as layar, \
                contextlib.redirect_stderr(io.StringIO()), mock.patch.object(cnbc, "FILE_HASIL", Path(folder) / "uji" / "judul.csv"), \
                mock.patch.object(cnbc, "FILE_TABEL", Path(folder) / "tabel" / "t.csv"), \
                mock.patch.object(cnbc.requests, "get", ambil), mock.patch.object(cnbc.time, "sleep", jeda.append):
            try:
                kode = cnbc.main(argumen)
            except SystemExit as berhenti:
                kode = berhenti.code
            self.layar = layar.getvalue()
            return kode, diminta, jeda, cnbc.baca_csv(cnbc.FILE_HASIL) if cnbc.FILE_HASIL.exists() else None

    def test_hanya_empat_data_yang_diambil(self):
        baris = cnbc.baca_halaman(H1.encode(), 1)[0]
        self.assertEqual(baris, {"halaman": 1, "id_berita": "3", "judul": "Rupiah & Yen Menguat",
                                 "tanggal_terbit": "2026-12-18 15:05:08", "kategori": "Market",
                                 "url": "https://www.cnbcindonesia.com/market/20261218150508-17-3/slug"})

    def test_jeda_dan_berita_ganda_antarhalaman(self):
        kode, diminta, jeda, df = self.jalankan(["--halaman", "1", "2"], H1, H2)
        self.assertEqual((kode, diminta, jeda), (0, [1, 2], [10]))
        self.assertEqual(list(df["id_berita"]), ["3", "2", "2", "1"])   # data uji disimpan apa adanya

    def test_berhenti_jika_ditolak_atau_verifikasi(self):
        for buruk in [(403, "Access Denied"), (429, ""), "<html>Please complete the CAPTCHA</html>", "<html>kosong</html>",
                      requests.ConnectionError("putus")]:
            kode, diminta, _, df = self.jalankan(["--halaman", "1", "2", "3"], H1, buruk)
            self.assertEqual((kode, diminta), (1, [1, 2]))
            self.assertIsNone(df)

    def test_lebih_dari_tiga_halaman_ditolak(self):
        self.assertEqual(self.jalankan(["--halaman", "1", "2", "3", "4"])[:2], (2, []))

    def test_tanpa_argumen_tidak_membuka_situs(self):
        self.assertEqual(self.jalankan([])[:2], (2, []))

    def test_ringkasan(self):
        df = cnbc.pd.DataFrame(cnbc.baca_halaman(H1.encode(), 1) + cnbc.baca_halaman(H2.encode(), 2))
        tabel = cnbc.ringkas(df).set_index("halaman")
        self.assertEqual(list(tabel["judul"]), [2, 2])
        self.assertEqual(list(tabel["di_luar_topik"]), [1, 1])
        self.assertEqual(tabel.loc[2, "paling_awal"], "2025-12-01 08:00:00")
        self.assertEqual(cnbc.judul_ganda(df), 2)


if __name__ == "__main__":
    unittest.main()
