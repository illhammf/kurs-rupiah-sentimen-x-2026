"""Tes src/01_crawling_cnbc.py tanpa internet. Halaman CNBC diganti HTML buatan.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import tempfile
import unittest
from datetime import datetime, timedelta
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
LAMA = halaman(artikel("20260104200000", "8", "Rupiah C"), artikel("20260103080000", "7", "Rupiah D"))
BARU = halaman(artikel("20261220150000", "9", "Rupiah Terbaru"))
# Pesan yang sama dengan kejadian nyata di halaman 24
PUTUS = requests.ConnectionError("('Connection aborted.', ConnectionResetError(10054, 'forcibly closed by the remote host'))")


class TesCnbc(unittest.TestCase):
    mentah = None   # diisi tes yang perlu melihat file per halaman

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
                mock.patch.object(cnbc, "FOLDER_MENTAH", self.mentah or Path(folder) / "mentah"), \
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

    def penuh(self, folder, *jawaban):
        self.mentah = Path(folder) / "cnbc"
        return self.jalankan(["--penuh"], *jawaban)[:3]

    def log(self):
        return cnbc.baca_csv(self.mentah / "log.csv")

    def test_penuh_sampai_januari_lalu_ambil_ulang_halaman_terbaru(self):
        batas = halaman(artikel("20260105000000", "5", "Rupiah A"), artikel("20260104235959", "4", "Rupiah B"))
        with tempfile.TemporaryDirectory() as folder:
            kode, diminta, jeda = self.penuh(folder, H1, batas, LAMA, BARU, H1)
            # Halaman 2 masih memuat 5 Januari, jadi halaman 3 tetap dibuka. Setelah itu halaman 1 dan 2 diulang
            self.assertEqual((kode, diminta), (0, [1, 2, 3, 1, 2]))
            self.assertTrue(all(30 <= j <= 45 for j in jeda) and len(jeda) == 4)
            self.assertGreater(len(set(jeda)), 1)   # jedanya acak, bukan satu angka
            self.assertEqual([f.name for f in sorted(self.mentah.glob("halaman_*.csv"))],
                             ["halaman_001.csv", "halaman_001_ulang.csv", "halaman_002.csv", "halaman_002_ulang.csv", "halaman_003.csv"])
            # Data mentah yang lama tidak berubah, dan berita baru ada di file terpisah
            self.assertEqual(list(cnbc.baca_csv(self.mentah / "halaman_001.csv")["id_berita"]), ["3", "2"])
            self.assertEqual(list(cnbc.baca_csv(self.mentah / "halaman_001_ulang.csv")["id_berita"]), ["9"])
            self.assertNotIn("terlewat", self.layar)
            self.assertEqual(self.penuh(folder)[:2], (0, []))   # sudah lengkap, jadi tidak ada permintaan lagi

    def test_penuh_memberi_tahu_jika_berita_terbaru_mungkin_terlewat(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(self.penuh(folder, H1, LAMA, BARU, BARU)[0], 0)
            self.assertIn("terlewat", self.layar)

    def test_penuh_istirahat_setiap_50_halaman(self):
        with tempfile.TemporaryDirectory() as folder:
            kode, diminta, jeda = self.penuh(folder, *[H1] * 101, LAMA, BARU, H1)
            self.assertEqual((kode, len(diminta)), (0, 104))
            self.assertEqual([i + 1 for i, j in enumerate(jeda) if j == 600], [50, 100])   # sebelum halaman 51 dan 101

    def test_penuh_langsung_berhenti_jika_ditolak_dan_bisa_dilanjutkan(self):
        for buruk in [(403, ""), (429, ""), (503, ""), (200, "<title>Just a moment</title>"), (200, "<html></html>")]:
            with tempfile.TemporaryDirectory() as folder:
                self.assertEqual(self.penuh(folder, H1, buruk)[:2], (1, [1, 2]))
                self.assertEqual(self.penuh(folder, LAMA, BARU, H1)[:2], (0, [2, 1, 2]))   # halaman 1 tidak diminta dua kali
                self.assertEqual(list(self.log()["status"])[2:], ["berhasil"] * 3)

    def test_penuh_koneksi_ditutup_menunggu_5_menit_lalu_diulang_sekali(self):
        with tempfile.TemporaryDirectory() as folder:
            kode, diminta, jeda = self.penuh(folder, H1, PUTUS, LAMA, BARU, H1)
            self.assertEqual((kode, diminta, jeda[1]), (0, [1, 2, 2, 1, 2], 300))
        for kedua in [PUTUS, (403, ""), (429, "")]:   # gagal lagi berarti berhenti total
            with tempfile.TemporaryDirectory() as folder:
                self.assertEqual(self.penuh(folder, H1, PUTUS, kedua)[:2], (1, [1, 2, 2]))
                self.assertIn("ConnectionResetError", self.log()["status"].iloc[1])

    def test_penuh_berhenti_pada_koneksi_ditutup_ketiga_dalam_satu_malam(self):
        with tempfile.TemporaryDirectory() as folder:
            # Dua kali ditutup dan selalu berhasil saat diulang. Yang ketiga tidak diulang lagi
            self.assertEqual(self.penuh(folder, PUTUS, H1, PUTUS, H1, PUTUS)[:2], (1, [1, 1, 2, 2, 3]))
            self.assertIn("3 kali", self.layar)
            self.assertEqual(self.penuh(folder)[:2], (1, []))   # dijalankan lagi malam itu juga tetap berhenti

    def test_penuh_menghitung_koneksi_ditutup_dari_log_malam_yang_sama_saja(self):
        waktu = lambda jam: (datetime.now() - timedelta(hours=jam)).strftime("%Y-%m-%d %H:%M:%S")
        for jam, harapan in [(1, (1, [1])), (30, (0, [1, 1, 2, 1, 2]))]:
            with tempfile.TemporaryDirectory() as folder:
                file = Path(folder) / "cnbc" / "log.csv"
                file.parent.mkdir()
                file.write_text("waktu_jalan,halaman,status,judul_terbaca,artikel_di_halaman\n"
                                + f'{waktu(jam)},24,"koneksi putus: (a, b)",0,0\n' * 2, encoding="utf-8-sig")
                self.assertEqual(self.penuh(folder, PUTUS, H1, LAMA, BARU, H1)[:2], harapan)


if __name__ == "__main__":
    unittest.main()
