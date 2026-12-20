"""Tes src/01_crawling.py tanpa internet.

npx diganti dengan program tiruan yang meniru pesan Tweet Harvest 2.7.1,
jadi X tidak pernah dibuka dan token asli tidak pernah dipakai.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest import mock

import pandas as pd
import psutil

FILE_SKRIP = Path(__file__).resolve().parents[1] / "src" / "01_crawling.py"
# Nama file diawali angka, jadi tidak bisa memakai "import" biasa
spek = importlib.util.spec_from_file_location("crawling", FILE_SKRIP)
crawling = importlib.util.module_from_spec(spek)
spek.loader.exec_module(crawling)

TOKEN = "abc123" * 7   # token palsu
HARI = date(2026, 1, 14)
QUERY = "(rupiah OR kurs) (dolar OR dollar OR usd) -filter:links since_time:1768323600 until_time:1768410000"
SENIN = date(2026, 1, 12)
QUERY_MINGGU = "(rupiah OR kurs) (dolar OR dollar OR usd) -filter:links since_time:1768150800 until_time:1768755600"

NPX_TIRUAN = r'''
import json, os, pathlib, subprocess, sys, time
arg = sys.argv[1:]
nilai = lambda nama: arg[arg.index(nama) + 1]
pathlib.Path(os.environ["CATATAN"]).open("a").write(json.dumps(arg) + "\n")

def tulis(n):
    folder = pathlib.Path("tweets-data"); folder.mkdir(exist_ok=True)
    baris = [f'"2026-01-14T10:00:00.000Z","20112345678901234{10 + i}"' for i in range(n)]
    (folder / (nilai("-o") + ".csv")).write_text("\n".join(['"created_at","id_str"', *baris]) + "\n")

def anak_lalu_diam():
    # Meniru node yang membuka Chromium, lalu macet
    anak = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    pathlib.Path(os.environ["PID_ANAK"]).write_text(str(anak.pid))
    return anak

print("memakai token", nilai("--token"), flush=True)
PINDAH = 'No tweets found on "LATEST" tab, trying "TOP" tab...'
mode = os.environ["MODE"]
if mode == "berhasil":
    tulis(40); print("Got 40 tweets, done scrolling...")
elif mode == "pindah_top":
    print(PINDAH); tulis(12); print("Got 12 tweets, done scrolling...")
elif mode == "kosong":
    print(PINDAH); print("No tweets found for the search criteria")
elif mode == "login_gagal":
    print("Invalid twitter auth token. Please check your auth token", file=sys.stderr)
elif mode == "gagal":
    print("No tweets found for the search criteria")
elif mode == "rate_limit":
    tulis(20); anak_lalu_diam()
    print("Most likely, you have already exceeded the Twitter rate limit.", file=sys.stderr, flush=True)
    time.sleep(60)
elif mode == "timeout":
    anak_lalu_diam(); time.sleep(60)
'''


class TesLogika(unittest.TestCase):
    def test_query_satu_hari_penuh_wib(self):
        self.assertEqual(crawling.buat_query(HARI), QUERY)
        for tanggal in [date(2026, 6, 4), date(2026, 1, 31), date(2026, 12, 20)]:
            awal, akhir = [int(bagian.split(":")[1]) for bagian in crawling.buat_query(tanggal).split()[-2:]]
            self.assertEqual(akhir - awal, 24 * 3600)
            self.assertEqual(pd.Timestamp(awal, unit="s", tz="Asia/Jakarta"), pd.Timestamp(tanggal, tz="Asia/Jakarta"))

    def test_query_satu_minggu_wib(self):
        self.assertEqual(crawling.MINGGU_UJI, [SENIN, date(2026, 9, 7)])
        self.assertEqual(crawling.buat_query(SENIN, 7), QUERY_MINGGU)
        self.assertTrue(crawling.buat_query(date(2026, 9, 7), 7).endswith("since_time:1788714000 until_time:1789318800"))

    def test_ringkas_mingguan_menghitung_sebaran_per_hari(self):
        df = pd.DataFrame({"id_str": list("abcd"), "lang": ["in"] * 4, "username": ["budi"] * 4, "full_text": ["a"] * 4,
                           "created_at": ["2026-01-11T17:00:00.000Z", "2026-01-12T16:59:59.000Z",   # Senin WIB
                                          "2026-01-18T16:59:59.000Z", "2026-01-18T17:00:00.000Z"]})  # Minggu, lalu di luar
        hasil = crawling.ringkas(df, SENIN, 7)
        self.assertEqual((hasil["jumlah_tweet"], hasil["di_luar_tanggal"], hasil["limit_tercapai"]), (3, 1, "tidak"))
        self.assertEqual([hasil[h] for h in crawling.NAMA_HARI], [2, 0, 0, 0, 0, 0, 1])

    def test_tweet_di_luar_tanggal_dibuang(self):
        df = pd.DataFrame({"id_str": ["sebelum", "awal", "akhir", "besok"], "created_at": [
            "2026-01-13T16:59:59.000Z", "2026-01-13T17:00:00.000Z", "2026-01-14T16:59:59.000Z", "2026-01-14T17:00:00.000Z"]})
        self.assertEqual(list(crawling.saring_tanggal(df, HARI)["id_str"]), ["awal", "akhir"])
        self.assertEqual(len(df), 4)   # data asalnya tidak berubah

    def test_pengaturan_sesuai_rancangan(self):
        self.assertEqual(crawling.VERSI_HARVEST, "2.7.1")
        self.assertEqual(crawling.BATAS_DETIK, 300)
        self.assertEqual(crawling.MAKS_TANGGAL, 25)
        self.assertEqual(crawling.LIMIT, {1: 40, 7: 100})

    def test_semua_status(self):
        kasus = [
            ("Got 40 tweets, done scrolling...", 40, False, "berhasil"),
            ('trying "TOP" tab... No tweets found', 0, False, "kosong"),
            ('trying "TOP" tab... Got 12 tweets, done scrolling...', 12, False, "pindah_top"),
            # Formulir baru X bisa membuka tab Top walaupun LATEST yang diminta
            ("Tab pencarian: Top\nGot 40 tweets, done scrolling...", 40, False, "pindah_top"),
            ("Tab pencarian: Latest\nGot 40 tweets, done scrolling...", 40, False, "berhasil"),
            ("Tab pencarian: Top", 0, False, "gagal"),
            ("Pencarian ditolak X: HTTP 401, Could not authenticate you", 0, False, "login_gagal"),
            ("Pencarian ditolak X: HTTP 403, ditolak", 0, False, "gagal"),
            ("you have already exceeded the Twitter rate limit", 20, False, "rate_limit"),
            ("Invalid twitter auth token", 0, False, "login_gagal"),
            ("", 5, True, "timeout"),
            # Dijawab X dengan benar, tetapi memang tidak ada tweet
            ("Pencarian dijawab X tanpa tweet\nNo tweets found for the search criteria", 0, False, "kosong"),
            # Halaman macet atau diblokir tidak boleh dianggap hari kosong
            ("No tweets found for the search criteria", 0, False, "gagal"),
            # Ada file, tetapi alat tidak pernah melaporkan selesai
            ("TimeoutError", 15, False, "gagal"),
        ]
        for output, jumlah, lewat_waktu, harapan in kasus:
            with self.subTest(harapan=harapan, output=output):
                self.assertEqual(crawling.tentukan_status(output, jumlah, lewat_waktu), harapan)

    def test_sensor_token(self):
        self.assertNotIn(TOKEN, crawling.sensor(f"a {TOKEN} b {TOKEN}", TOKEN))
        self.assertEqual(crawling.sensor("tetap utuh", ""), "tetap utuh")

    def test_ringkas_memakai_wib(self):
        df = pd.DataFrame({
            "id_str": ["1", "2", "2", "3"], "lang": ["in", "en", "en", "in"],
            "username": ["detikcom", "budi", "budi", "besok"], "full_text": ["a", "b…", "b…", "c"],
            "created_at": ["2026-06-04T17:00:00.000Z", "2026-06-04T23:30:00.000Z", "2026-06-04T23:30:00.000Z",
                           "2026-06-05T17:00:00.000Z"],
        })
        hasil = crawling.ringkas(df, date(2026, 6, 5))
        # X bisa mengirim halaman yang sama berkali-kali, jadi yang dihitung tweet unik, bukan baris
        self.assertEqual((hasil["baris_file"], hasil["tweet_mentah"], hasil["di_luar_tanggal"]), (4, 3, 1))
        with mock.patch.dict(crawling.LIMIT, {1: 4}):
            self.assertEqual(crawling.ringkas(df, date(2026, 6, 5))["limit_tercapai"], "tidak")
        with mock.patch.dict(crawling.LIMIT, {1: 3}):
            self.assertEqual(crawling.ringkas(df, date(2026, 6, 5))["limit_tercapai"], "ya")
        kosong = crawling.ringkas(df, date(2026, 6, 9))
        self.assertEqual((kosong["tweet_mentah"], kosong["di_luar_tanggal"], kosong["jumlah_tweet"]), (3, 3, 0))
        self.assertEqual(hasil["rentang_jam"], 6.5)
        self.assertEqual(hasil["paling_awal_wib"], "2026-06-05 00:00")
        self.assertEqual(hasil["paling_akhir_wib"], "2026-06-05 06:30")
        self.assertEqual((hasil["jumlah_tweet"], hasil["bahasa_indonesia"]), (2, 1))
        self.assertEqual(hasil["teks_terpotong"], 1)
        self.assertEqual(hasil["persen_dugaan_media"], 50.0)


class TesDenganNpxTiruan(unittest.TestCase):
    def setUp(self):
        sementara = tempfile.TemporaryDirectory()
        self.addCleanup(sementara.cleanup)
        self.root = Path(sementara.name)
        self.mentah = self.root / "data" / "mentah"
        self.mentah.mkdir(parents=True)
        self.catatan = self.root / "argumen.txt"
        self.pid_anak = self.root / "pid_anak.txt"
        folder_npx = self.root / "npx tiruan"   # ada spasi, seperti folder proyek ini
        folder_npx.mkdir()
        (folder_npx / "tiruan.py").write_text(NPX_TIRUAN, encoding="utf-8")
        (folder_npx / "npx.cmd").write_text(f'@"{sys.executable}" "%~dp0tiruan.py" %*\n')
        self.isi_token(TOKEN)

        self.jeda = []
        for tambalan in [
            mock.patch.multiple(crawling, ROOT=self.root, FOLDER_MENTAH=self.mentah,
                                FOLDER_TABEL=self.root / "tabel", FOLDER_BERSIH=self.root / "bersih"),
            mock.patch.object(crawling.time, "sleep", self.jeda.append),
            mock.patch.dict(os.environ, {
                "PATH": str(folder_npx) + os.pathsep + os.environ["PATH"],
                "CATATAN": str(self.catatan), "PID_ANAK": str(self.pid_anak), "MODE": "berhasil"}),
        ]:
            tambalan.start()
            self.addCleanup(tambalan.stop)

    def isi_token(self, token):
        (self.root / ".env").write_text(f"X_AUTH_TOKEN={token}\n", encoding="utf-8")

    def batch(self, mode, *tanggal, batas=60):
        """Jalankan crawl_semua, kembalikan (aman, teks yang tampil)."""
        layar = io.StringIO()
        with mock.patch.dict(os.environ, {"MODE": mode}), mock.patch.object(crawling, "BATAS_DETIK", batas), \
                contextlib.redirect_stdout(layar), contextlib.redirect_stderr(layar):
            aman = crawling.crawl_semua(list(tanggal))
        return aman, layar.getvalue()

    def log(self):
        return pd.read_csv(self.mentah / "log_crawling.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")

    def anak_masih_hidup(self):
        pid = int(self.pid_anak.read_text())
        batas = time.time() + 5
        while psutil.pid_exists(pid) and time.time() < batas:
            pass
        return psutil.pid_exists(pid)

    def test_status_aman_melanjutkan_batch(self):
        besok = HARI + timedelta(days=1)
        for mode, jumlah, tab, akhiran in [("berhasil", "40", "LATEST", ""), ("pindah_top", "12", "TOP", "_TOP"),
                                           ("kosong", "0", "LATEST", None)]:
            with self.subTest(mode=mode):
                aman, _ = self.batch(mode, HARI, besok)
                self.assertTrue(aman)
                akhir = self.log().tail(2)
                self.assertEqual(list(akhir["status"]), [mode, mode])
                self.assertEqual(list(akhir["jumlah_tweet"]), [jumlah, jumlah])
                self.assertEqual(list(akhir["tab"]), [tab, tab])
                for file in self.mentah.glob("tweet_*.csv"):
                    self.assertEqual(file.name[16:-4], akhiran)
                    file.unlink()

    def test_status_bermasalah_mengakhiri_batch(self):
        for mode in ["login_gagal", "gagal"]:
            with self.subTest(mode=mode):
                aman, layar = self.batch(mode, HARI, HARI + timedelta(days=1))
                self.assertFalse(aman)
                self.assertIn("Batch diakhiri", layar)
                self.assertEqual(self.log().iloc[-1]["status"], mode)
                self.assertNotIn("2026-01-15", set(self.log()["tanggal"]))
                self.assertEqual(list(self.mentah.glob("tweet_*.csv")), [])

    def test_rate_limit_dan_timeout_mematikan_proses_turunan_saja(self):
        # Proses lain milik pengguna tidak boleh ikut mati
        lain = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        self.addCleanup(lain.wait)
        self.addCleanup(lain.kill)
        for mode, batas in [("rate_limit", 60), ("timeout", 3)]:
            with self.subTest(mode=mode):
                mulai = time.time()
                aman, _ = self.batch(mode, HARI, HARI + timedelta(days=1), batas=batas)
                self.assertFalse(aman)
                self.assertLess(time.time() - mulai, 30)
                self.assertFalse(self.anak_masih_hidup())
                self.assertIsNone(lain.poll())
                self.assertEqual(self.log().iloc[-1]["status"], mode)
                self.assertNotIn("2026-01-15", set(self.log()["tanggal"]))
                # Data setengah jadi tidak masuk data mentah
                self.assertEqual(list(self.mentah.glob("tweet_*.csv")), [])

    def test_argumen_utuh_lewat_npx_cmd(self):
        self.batch("berhasil", HARI)
        import json
        arg = json.loads(self.catatan.read_text().splitlines()[0])
        self.assertEqual(arg, ["-y", "tweet-harvest@2.7.1", "-o", "tweet_2026-01-14",
                               "-s", QUERY,
                               "--tab", "LATEST", "-l", "40", "--token", TOKEN])

    def test_crawling_mingguan(self):
        import json
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(crawling.main(["--minggu", "2026-01-12"]), 0)
            self.assertEqual(crawling.main(["--minggu", "2026-01-12"]), 0)   # kedua kalinya dilewati
        semua = self.catatan.read_text().splitlines()
        self.assertEqual(len(semua), 1)
        self.assertEqual(json.loads(semua[0])[2:10], ["-o", "tweet_minggu_2026-01-12", "-s", QUERY_MINGGU, "--tab", "LATEST", "-l", "100"])
        self.assertTrue((self.mentah / "tweet_minggu_2026-01-12.csv").exists())
        baris = self.log().iloc[-1]
        self.assertEqual((baris["tanggal"], baris["query"], baris["limit"]), ("minggu_2026-01-12", QUERY_MINGGU, "100"))

    def test_minggu_harus_dimulai_senin(self):
        with contextlib.redirect_stderr(io.StringIO()) as layar, self.assertRaises(SystemExit):
            crawling.main(["--minggu", "2026-01-14"])
        self.assertIn("Senin", layar.getvalue())
        self.assertFalse(self.catatan.exists())

    def test_token_tidak_bocor(self):
        for mode in ["berhasil", "login_gagal", "gagal"]:
            _, layar = self.batch(mode, HARI)
            self.assertNotIn(TOKEN, layar)
        # Pesan error Python bisa memuat seluruh perintah, termasuk token
        galat = OSError(f"gagal menjalankan --token {TOKEN}")
        with mock.patch.object(crawling.subprocess, "Popen", side_effect=galat):
            aman, layar = self.batch("berhasil", date(2026, 2, 2), date(2026, 2, 3))
        self.assertFalse(aman)
        self.assertIn("gagal menjalankan", layar)
        self.assertNotIn(TOKEN, layar)
        self.assertEqual(self.log().iloc[-1]["status"], "gagal")
        self.assertNotIn(TOKEN, (self.mentah / "log_crawling.csv").read_text(encoding="utf-8"))

    def test_token_kosong_atau_aneh_tidak_menjalankan_apa_pun(self):
        for token, pesan in [("", "X_AUTH_TOKEN"), ("abc&calc", "tidak wajar")]:
            with self.subTest(token=token):
                self.isi_token(token)
                aman, layar = self.batch("berhasil", HARI)
                self.assertFalse(aman)
                self.assertIn(pesan, layar)
                self.assertFalse(self.catatan.exists())
                self.assertNotIn("abc&calc", layar)

    def test_alat_dijalankan_dengan_penyimpan_screenshot(self):
        asli = subprocess.Popen
        with mock.patch.dict(os.environ, {"NODE_OPTIONS": "--trace-warnings"}), \
                mock.patch.object(crawling.subprocess, "Popen", side_effect=asli) as popen:
            self.batch("berhasil", HARI)
        env = popen.call_args.kwargs["env"]
        for preload in (crawling.PENYESUAIAN_HARVEST, crawling.PENYIMPAN_SCREENSHOT):
            self.assertTrue(preload.exists())
            self.assertIn(f'--require "{preload.as_posix()}"', env["NODE_OPTIONS"])
        self.assertRegex(Path(env["FILE_RESPONS"]).name, r"^Respons-2026-01-14_\d{8}-\d{6}\.json$")
        self.assertIn("--trace-warnings", env["NODE_OPTIONS"])   # pengaturan lama tidak hilang
        screenshot = Path(env["FILE_SCREENSHOT"])
        self.assertEqual(screenshot.parent, self.root / "tweets-data")
        self.assertRegex(screenshot.name, r"^Error-2026-01-14_\d{8}-\d{6}\.png$")
        self.assertNotIn(TOKEN, str({k: v for k, v in env.items() if k != "PATH"}))

    def test_npx_tidak_ditemukan(self):
        with mock.patch.object(crawling.shutil, "which", return_value=None):
            aman, layar = self.batch("berhasil", HARI)
        self.assertFalse(aman)
        self.assertIn("npx", layar)

    def test_tanggal_yang_sudah_ada_dilewati_dan_tidak_ditimpa(self):
        biasa, top = self.mentah / "tweet_2026-01-14.csv", self.mentah / "tweet_2026-01-15_TOP.csv"
        biasa.write_text("asli"); top.write_text("asli")
        aman, _ = self.batch("berhasil", HARI, HARI + timedelta(days=1))
        self.assertTrue(aman)
        self.assertFalse(self.catatan.exists())
        self.assertEqual((biasa.read_text(), top.read_text()), ("asli", "asli"))

    def test_file_sisa_percobaan_lama_tidak_dihitung(self):
        sisa = self.root / "tweets-data" / "tweet_2026-01-14.csv"
        sisa.parent.mkdir()
        sisa.write_text('"id_str"\n"1"\n"2"\n')
        os.utime(sisa, (time.time() - 3600,) * 2)
        self.batch("kosong", HARI)
        self.assertEqual(self.log().iloc[-1]["status"], "kosong")
        self.assertEqual(self.log().iloc[-1]["jumlah_tweet"], "0")

    def test_lebih_dari_25_tanggal_ditolak(self):
        aman, layar = self.batch("berhasil", *[HARI + timedelta(days=i) for i in range(26)])
        self.assertFalse(aman)
        self.assertIn("maksimal 25", layar)
        self.assertFalse(self.catatan.exists())

    def test_jeda_antar_tanggal(self):
        self.batch("berhasil", *[HARI + timedelta(days=i) for i in range(3)])
        self.assertEqual(len(self.jeda), 2)
        self.assertTrue(all(30 <= j <= 60 for j in self.jeda))

    def test_id_19_digit_tidak_berubah(self):
        self.batch("berhasil", HARI)
        self.assertEqual(crawling.baca_csv(self.mentah / "tweet_2026-01-14.csv")["id_str"][0], "2011234567890123410")

    def test_cek_tidak_menjalankan_crawling(self):
        layar = io.StringIO()
        with contextlib.redirect_stdout(layar):
            kode = crawling.main(["--cek", "--tanggal", "2026-06-04", "2026-01-14"])
        self.assertEqual(kode, 0)
        self.assertIn(QUERY, layar.getvalue())
        self.assertIn("X tidak dibuka", layar.getvalue())
        self.assertFalse(self.catatan.exists())

    def test_ringkasan_tidak_menimpa_keputusan_akun(self):
        pd.DataFrame({
            "id_str": ["1", "2"], "lang": ["in", "in"], "username": ["detikcom", "budi"], "full_text": ["a", "b"],
            "created_at": ["2026-01-13T17:00:00.000Z", "2026-01-13T23:30:00.000Z"],
        }).to_csv(self.mentah / "tweet_minggu_2026-01-12.csv", index=False)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(crawling.main(["--ringkas"]), 0)
            akun = self.root / "bersih" / "uji_coba_akun.csv"
            akun.write_text("sudah diisi Ilham")
            crawling.main(["--ringkas"])
        self.assertEqual(akun.read_text(), "sudah diisi Ilham")
        tabel = pd.read_csv(self.root / "tabel" / "uji_coba_mingguan.csv", encoding="utf-8-sig")
        self.assertEqual((tabel["tanggal"][0], tabel["tab"][0], tabel["rentang_jam"][0]), ("minggu_2026-01-12", "LATEST", 6.5))


class TesNotebook(unittest.TestCase):
    def test_run_all_tidak_membuka_x(self):
        import json
        file = FILE_SKRIP.parents[1] / "notebook" / "analisis_kurs_sentimen_2026.ipynb"
        sel = ["".join(c["source"]) for c in json.loads(file.read_text(encoding="utf-8"))["cells"] if c["cell_type"] == "code"]
        pemanggil = [s for s in sel if "crawl_semua" in s or "crawl_tanggal" in s or "jalankan_harvest" in s or "crawling.main" in s]
        self.assertEqual(len(pemanggil), 1)
        self.assertTrue(pemanggil[0].startswith("JALANKAN_CRAWLING = False\n\nif JALANKAN_CRAWLING:\n    crawling.crawl_semua("))
        self.assertEqual(sum("JALANKAN_CRAWLING =" in s for s in sel), 1)


class TesPenyimpanScreenshot(unittest.TestCase):
    """Menjalankan simpan_screenshot.js di Node dengan playwright-extra tiruan."""

    PLAYWRIGHT_TIRUAN = """
    const fs = require("fs");
    const halaman = {url: () => "https://x.com/i/flow/login?rahasia=1",
                     screenshot: async ({path}) => fs.writeFileSync(path, "gambar")};
    exports.chromium = {launch: async () => ({contexts: () => [{pages: () => [halaman]}],
                                              close: async () => console.log("browser ditutup")})};
    """

    def jalankan(self, kode, batas_ms=60000):
        with tempfile.TemporaryDirectory() as sementara:
            akar = Path(sementara)
            modul = akar / "node_modules" / "playwright-extra"
            modul.mkdir(parents=True)
            (modul / "index.js").write_text(self.PLAYWRIGHT_TIRUAN)
            (akar / "alat.js").write_text('const {chromium} = require("playwright-extra"); const fs = require("fs");' + kode)
            gambar = akar / "tweets-data" / "Error.png"
            env = {**os.environ, "FILE_SCREENSHOT": str(gambar), "FILE_HASIL": str(akar / "hasil.csv"),
                   "WAKTU_SCREENSHOT_MS": str(batas_ms),
                   "FILE_RESPONS": str(akar / "respons.json"), "AWALAN_MENTAH": str(akar / "mentah")}
            hasil = subprocess.run(["node", "--require", str(crawling.PENYIMPAN_SCREENSHOT), "alat.js"], cwd=akar, env=env,
                                   capture_output=True, text=True, encoding="utf-8", timeout=30)
            return hasil.returncode, hasil.stdout + hasil.stderr, gambar.exists()

    def test_galat_yang_lolos_dari_catch(self):
        # Persis kegagalan 14 Januari: janji tanpa await, lalu ditolak
        kode, teks, ada = self.jalankan("""(async () => { await chromium.launch();
            (async () => { throw new Error("allOfTheseWords Timeout"); })(); setInterval(() => {}, 1000); })()""")
        self.assertTrue(ada)
        self.assertEqual(kode, 1)
        self.assertIn("allOfTheseWords Timeout", teks)   # pesan asli tetap tampil
        self.assertIn("Halaman terakhir: https://x.com/i/flow/login\n", teks)
        self.assertNotIn("rahasia", teks)
        self.assertIn("browser ditutup", teks)

    def test_browser_ditutup_tanpa_hasil(self):
        self.assertTrue(self.jalankan("(async () => { await (await chromium.launch()).close(); })()")[2])

    def test_berhasil_tidak_menyimpan_screenshot(self):
        kode, _, ada = self.jalankan("""(async () => { const b = await chromium.launch();
            fs.writeFileSync("hasil.csv", "ada"); await b.close(); })()""")
        self.assertEqual((kode, ada), (0, False))

    def test_bentuk_respons_dicatat_tanpa_isi(self):
        tiruan = """
        const jawaban = {data: {timeline: {__typename: "Baru", entries: [{teks: "ISI RAHASIA"}, {teks: "ISI RAHASIA"}]}},
                         errors: [{message: "ada masalah", code: 7}]};
        const variabel = encodeURIComponent(JSON.stringify({rawQuery: "rupiah dolar", product: "Top"}));
        const respons = {url: () => "https://x.com/i/api/graphql/abc/SearchTimeline?variables=" + variabel,
                         status: () => 200, headers: () => ({"content-type": "application/json"}), json: async () => jawaban,
                         request: () => ({method: () => "GET", resourceType: () => "fetch", postData: () => null})};
        exports.chromium = {launch: async () => ({contexts: () => [], close: async () => {},
            newContext: async () => ({on: (nama, panggil) => nama === "response" && panggil(respons)})})};
        """
        with mock.patch.object(type(self), "PLAYWRIGHT_TIRUAN", tiruan):
            kode, teks, _ = self.jalankan("""(async () => { const b = await chromium.launch(); await b.newContext();
                setTimeout(() => console.log(fs.readFileSync("respons.json", "utf8")), 300); })()""")
        self.assertEqual(kode, 0)
        self.assertIn("Tab pencarian: Top", teks)
        for isi in ['"query": "rupiah dolar"', '"product": "Top"', '"__typename": "Baru"', "2 item", "ada masalah"]:
            self.assertIn(isi, teks)
        self.assertNotIn("ISI RAHASIA", teks)

    def test_alat_macet_difoto_sebelum_batas_waktu(self):
        self.assertTrue(self.jalankan("""(async () => { await chromium.launch();
            setTimeout(() => process.exit(0), 1500); })()""", batas_ms=200)[2])


if __name__ == "__main__":
    unittest.main()
