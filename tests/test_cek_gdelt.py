"""Tes src/01_cek_gdelt.py tanpa internet. GDELT diganti tiruan di memori.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

FILE_SKRIP = Path(__file__).resolve().parents[1] / "src" / "01_cek_gdelt.py"
spek = importlib.util.spec_from_file_location("cek_gdelt", FILE_SKRIP)
gdelt = importlib.util.module_from_spec(spek)
spek.loader.exec_module(gdelt)

ISI = b'{"articles": [{"title": "Rupiah melemah", "domain": "a.id"}]}'
TOLAK = urllib.error.HTTPError("https://contoh", 429, "x", {}, io.BytesIO(b"Please limit requests to one every 5 seconds"))


class TesGdelt(unittest.TestCase):
    def jalankan(self, *jawaban, argumen=("--ambil",)):
        """Hasil: (kode keluar, alamat yang diminta, daftar jeda, nama file yang tersimpan)."""
        self.alamat, jeda = [], []
        antrean = iter(jawaban)

        def buka(alamat, timeout=None):
            self.alamat.append(alamat)
            isi = next(antrean)
            if isinstance(isi, Exception):
                raise isi
            return io.BytesIO(isi)

        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as layar, \
                mock.patch.object(gdelt, "FOLDER", Path(folder) / "gdelt"), \
                mock.patch.object(gdelt.urllib.request, "urlopen", buka), \
                mock.patch.object(gdelt.time, "sleep", jeda.append):
            kode = gdelt.main(list(argumen))
            self.layar = layar.getvalue()
            return kode, len(self.alamat), jeda, sorted(f.name for f in Path(folder).rglob("*.json"))

    def test_tiga_permintaan_dengan_jeda(self):
        kode, jumlah, jeda, file = self.jalankan(ISI, ISI, ISI)
        self.assertEqual((kode, jumlah, len(file)), (0, 3, 3))
        self.assertEqual(len(jeda), 2)
        self.assertGreaterEqual(min(jeda), 10)

    def test_isi_permintaan(self):
        self.jalankan(ISI, ISI, ISI)
        hitung, januari, desember = [{k: v[0] for k, v in parse_qs(urlsplit(a).query).items()} for a in self.alamat]
        self.assertEqual({p["query"] for p in (hitung, januari, desember)}, {"rupiah dollar sourcelang:indonesian"})
        self.assertEqual((hitung["mode"], hitung["startdatetime"]), ("timelinevolraw", "20260101000000"))
        self.assertEqual((januari["mode"], januari["maxrecords"]), ("artlist", "250"))
        self.assertEqual((januari["startdatetime"], januari["enddatetime"]), ("20260111170000", "20260118165959"))
        self.assertEqual(desember["startdatetime"], "20261213170000")

    def test_ditolak_sekali_lalu_berhasil(self):
        kode, jumlah, jeda, file = self.jalankan(TOLAK, ISI, ISI, ISI)
        self.assertEqual((kode, jumlah, len(file)), (0, 4, 3))
        self.assertEqual(jeda[0], 60)

    def test_hanya_satu_percobaan_ulang_untuk_seluruh_batch(self):
        for jawaban in [(TOLAK, TOLAK), (b"Please limit requests to one every 5 seconds", TOLAK)]:
            kode, jumlah, _, file = self.jalankan(*jawaban)
            self.assertEqual((kode, jumlah, file), (1, 2, []))
        self.assertEqual(self.jalankan(TOLAK, ISI, TOLAK)[:2], (1, 3))

    def test_jawaban_lain_mengakhiri_batch(self):
        for isi in [b"Your query was too short", urllib.error.URLError("putus"),
                    urllib.error.HTTPError("https://contoh", 503, "x", {}, io.BytesIO(b"sibuk"))]:
            self.assertEqual(self.jalankan(isi)[:2], (1, 1))

    def test_hasil_kosong_bukan_penolakan(self):
        kode, jumlah, _, file = self.jalankan(b"{}", b"{}", b"{}")
        self.assertEqual((kode, jumlah, len(file)), (0, 3, 3))
        self.assertIn("kosong", self.layar)

    def test_tanpa_ambil_tidak_membuka_internet(self):
        self.assertEqual(self.jalankan(argumen=())[:2], (0, 0))


if __name__ == "__main__":
    unittest.main()
