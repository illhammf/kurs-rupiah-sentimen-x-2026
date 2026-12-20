"""Tes src/01_crawling_youtube.py tanpa internet.

Fungsi pembuka alamat diganti YouTube tiruan di memori, jadi YouTube tidak pernah
dihubungi dan API key asli tidak pernah dipakai.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
import urllib.error
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from unittest import mock
from urllib.parse import parse_qs, urlsplit

FILE_SKRIP = Path(__file__).resolve().parents[1] / "src" / "01_crawling_youtube.py"
# Nama file diawali angka, jadi tidak bisa memakai "import" biasa
spek = importlib.util.spec_from_file_location("crawling_youtube", FILE_SKRIP)
yt = importlib.util.module_from_spec(spek)
spek.loader.exec_module(yt)

KEY = "AIzaPALSU-" + "x_1" * 9   # key palsu
SENIN = date(2026, 1, 12)
AWAL = datetime(2026, 1, 11, 17, tzinfo=timezone.utc)   # Senin 12 Januari 00.00 WIB


def teks_waktu(waktu):
    return waktu.strftime("%Y-%m-%dT%H:%M:%SZ")


def komentar(id_komentar, waktu, teks="isi", channel="UCpenulis"):
    return {"snippet": {"totalReplyCount": 2, "topLevelComment": {"id": id_komentar, "snippet": {
        "textDisplay": teks, "publishedAt": waktu, "updatedAt": waktu, "likeCount": 3,
        "authorDisplayName": "@nama_asli", "authorChannelId": {"value": channel}}}}}


def galat(kode, alasan, pesan="ditolak"):
    isi = {"error": {"code": kode, "message": pesan, "errors": [{"reason": alasan}]}}
    return urllib.error.HTTPError("https://contoh", kode, "x", {}, io.BytesIO(json.dumps(isi).encode()))


class YouTubeTiruan:
    """Menjawab search dan commentThreads seperti API asli: komentar terbaru lebih dulu, 100 per halaman."""

    def __init__(self, komentar_per_video, terbit=teks_waktu(AWAL)):
        self.isi, self.terbit, self.permintaan = komentar_per_video, terbit, []

    def __call__(self, permintaan, timeout=None):
        bagian = urlsplit(permintaan.full_url)
        param = {nama: nilai[0] for nama, nilai in parse_qs(bagian.query).items()}
        metode = bagian.path.rsplit("/", 1)[-1]
        self.permintaan.append((metode, param, permintaan))
        if metode == "search":
            if isinstance(self.isi, Exception):
                raise self.isi
            jawaban = {"items": [{"id": {"videoId": v}, "snippet": {
                "title": "Rupiah &amp; dolar", "channelTitle": "Kanal", "channelId": "UCpemilik",
                "publishedAt": self.terbit}} for v in self.isi]}
        else:
            daftar = self.isi[param["videoId"]]
            if isinstance(daftar, Exception):
                raise daftar
            daftar = sorted(daftar, key=lambda k: k["snippet"]["topLevelComment"]["snippet"]["publishedAt"], reverse=True)
            mulai = int(param.get("pageToken", 0))
            jawaban = {"items": daftar[mulai:mulai + 100]}
            if mulai + 100 < len(daftar):
                jawaban["nextPageToken"] = str(mulai + 100)
        return io.BytesIO(json.dumps(jawaban).encode())


class TesYouTube(unittest.TestCase):
    def setUp(self):
        sementara = tempfile.TemporaryDirectory()
        self.addCleanup(sementara.cleanup)
        self.root = Path(sementara.name)
        for nama, nilai in {"ROOT": self.root, "FOLDER_MENTAH": self.root / "mentah",
                            "FOLDER_TABEL": self.root / "tabel"}.items():
            self.ganti(yt, nama, nilai)
        (self.root / ".env").write_text(f"YOUTUBE_API_KEY={KEY}\n", encoding="utf-8")
        # Bawaan: permintaan apa pun menggagalkan tes, supaya tidak ada tes yang diam-diam ke internet
        self.server = mock.Mock(side_effect=AssertionError("internet dibuka"))
        self.ganti(yt.urllib.request, "urlopen", lambda *a, **k: self.server(*a, **k))

    def ganti(self, objek, nama, nilai):
        tambalan = mock.patch.object(objek, nama, nilai)
        tambalan.start()
        self.addCleanup(tambalan.stop)

    def jalankan(self, *argumen):
        """Hasil: (kode keluar, semua teks yang tampil)."""
        layar = io.StringIO()
        with contextlib.redirect_stdout(layar), contextlib.redirect_stderr(layar):
            try:
                kode = yt.main(list(argumen))
            except SystemExit as berhenti:   # argparse keluar dengan cara ini
                kode = berhenti.code
        return kode, layar.getvalue()

    def hasil(self, senin=SENIN):
        return yt.baca_csv(self.root / "mentah" / f"youtube_minggu_{senin}.csv")

    def log(self):
        return yt.baca_csv(self.root / "mentah" / "log_crawling_youtube.csv")


class TesMinggu(TesYouTube):
    def test_minggu_mengikuti_tengah_malam_wib(self):
        for waktu, senin in [("2026-01-11T16:59:59Z", "2026-01-05"), ("2026-01-11T17:00:00Z", "2026-01-12"),
                             ("2026-01-18T16:59:59Z", "2026-01-12"), ("2026-01-18T17:00:00Z", "2026-01-19")]:
            self.assertEqual(str(yt.minggu_dari(waktu)), senin, waktu)

    def test_minggu_dari_tanggal_komentar_bukan_tanggal_video(self):
        # Videonya terbit 10 Januari, yaitu minggu sebelumnya
        self.server = YouTubeTiruan({"v1": [
            komentar("sebelum", "2026-01-11T16:59:59Z"), komentar("awal", "2026-01-11T17:00:00Z"),
            komentar("akhir", "2026-01-18T16:59:59Z"), komentar("sesudah", "2026-01-18T17:00:00Z"),
        ]}, terbit="2026-01-10T03:00:00Z")
        self.assertEqual(self.jalankan("--minggu", "2026-01-12")[0], 0)
        df = self.hasil()
        self.assertEqual(list(df["id_komentar"]), ["awal", "akhir"])
        self.assertEqual(set(df["minggu"]), {"2026-01-12"})
        self.assertEqual(df["waktu_wib"][0], "2026-01-12 00:00:00")
        self.assertEqual(df["video_terbit"][0], "2026-01-10T03:00:00Z")

    def test_pencarian_video_memakai_kata_kunci_netral_dan_mundur_tujuh_hari(self):
        self.server = YouTubeTiruan({"v1": [komentar("k", "2026-01-13T00:00:00Z")]})
        self.jalankan("--minggu", "2026-01-12")
        metode, param, _ = self.server.permintaan[0]
        self.assertEqual((metode, param["q"], param["type"]), ("search", "rupiah dolar", "video"))
        self.assertEqual(param["publishedAfter"], "2026-01-05T00:00:00+07:00")
        self.assertEqual(param["publishedBefore"], "2026-01-19T00:00:00+07:00")


class TesBatas(TesYouTube):
    def sebar(self, video, jumlah):
        """Komentar yang tersebar merata dari Senin sampai Minggu."""
        return [komentar(f"{video}-{i}", teks_waktu(AWAL + timedelta(days=7) * i / jumlah)) for i in range(jumlah)]

    def test_maksimal_30_per_video_dan_100_per_minggu(self):
        self.server = YouTubeTiruan({f"v{i}": self.sebar(f"v{i}", 120) for i in range(5)})
        self.jalankan("--minggu", "2026-01-12")
        df = self.hasil()
        self.assertEqual(len(df), 100)
        self.assertLessEqual(df["id_video"].value_counts().max(), 30)
        # Diambil acak, jadi semua hari terwakili, bukan hanya hari Minggu
        self.assertEqual(df["waktu_wib"].str[:10].nunique(), 7)
        catatan = self.log().iloc[0]
        self.assertEqual((catatan["komentar_di_minggu"], catatan["komentar_disimpan"]), ("600", "100"))

    def test_satu_video_hanya_menyumbang_30(self):
        self.server = YouTubeTiruan({"v1": self.sebar("v1", 80), "v2": self.sebar("v2", 5)})
        self.jalankan("--minggu", "2026-01-12")
        self.assertEqual(self.hasil()["id_video"].value_counts().to_dict(), {"v1": 30, "v2": 5})

    def test_sampel_sama_jika_diulang(self):
        self.server = YouTubeTiruan({"v1": self.sebar("v1", 80)})
        self.jalankan("--minggu", "2026-01-12")
        pertama = list(self.hasil()["id_komentar"])
        (self.root / "mentah" / "youtube_minggu_2026-01-12.csv").unlink()
        self.jalankan("--minggu", "2026-01-12")
        self.assertEqual(list(self.hasil()["id_komentar"]), pertama)

    def test_berhenti_membuka_halaman_setelah_melewati_awal_minggu(self):
        lama = [komentar(f"lama-{i}", "2026-01-08T00:00:00Z") for i in range(500)]
        self.server = YouTubeTiruan({"v1": self.sebar("v1", 50) + lama})
        self.jalankan("--minggu", "2026-01-12")
        # Halaman 1 memuat 50 komentar minggu ini, halaman 2 sudah lama semua, halaman 3 tidak dibuka
        self.assertEqual([p[0] for p in self.server.permintaan], ["search", "commentThreads", "commentThreads"])
        self.assertEqual(self.log()["unit_kuota"][0], "2")

    def test_video_yang_halamannya_habis_dicatat(self):
        self.ganti(yt, "MAKS_HALAMAN", 2)
        baru = [komentar(f"baru-{i}", "2026-03-01T00:00:00Z") for i in range(400)]
        self.server = YouTubeTiruan({"v1": self.sebar("v1", 5) + baru, "v2": self.sebar("v2", 5)})
        self.jalankan("--minggu", "2026-01-12")
        self.assertEqual(set(self.hasil()["id_video"]), {"v2"})
        self.assertEqual(self.log()["video_terpotong"][0], "1")


class TesGalat(TesYouTube):
    ISI = [komentar("k1", "2026-01-13T00:00:00Z")]

    def test_komentar_ditutup_dilewati(self):
        self.server = YouTubeTiruan({"v1": galat(403, "commentsDisabled"), "v2": galat(404, "videoNotFound"), "v3": self.ISI})
        self.assertEqual(self.jalankan("--minggu", "2026-01-12")[0], 0)
        self.assertEqual(list(self.hasil()["id_video"]), ["v3"])
        self.assertEqual((self.log()["status"][0], self.log()["video_dilewati"][0]), ("berhasil", "2"))

    def test_kuota_habis_mengakhiri_batch_tanpa_file(self):
        self.server = YouTubeTiruan({"v1": self.ISI, "v2": galat(403, "quotaExceeded")})
        kode, layar = self.jalankan("--minggu", "2026-01-12", "2026-06-01")
        self.assertEqual(kode, 1)
        self.assertIn("kuota_habis", layar)
        self.assertEqual(list(self.log()["minggu"]), ["2026-01-12"])   # minggu kedua tidak dicoba
        self.assertFalse((self.root / "mentah" / "youtube_minggu_2026-01-12.csv").exists())

    def test_internet_putus_mengakhiri_batch(self):
        self.server = YouTubeTiruan(urllib.error.URLError("tidak ada jaringan"))
        kode, _ = self.jalankan("--minggu", "2026-01-12", "2026-06-01")
        self.assertEqual((kode, list(self.log()["status"])), (1, ["gagal"]))

    def test_minggu_tanpa_komentar_tercatat_kosong(self):
        self.server = YouTubeTiruan({"v1": []})
        self.assertEqual(self.jalankan("--minggu", "2026-01-12")[0], 0)
        self.assertEqual(self.log()["status"][0], "kosong")
        self.assertFalse((self.root / "mentah" / "youtube_minggu_2026-01-12.csv").exists())

    def test_file_yang_ada_tidak_ditimpa(self):
        (self.root / "mentah").mkdir()
        file = self.root / "mentah" / "youtube_minggu_2026-01-12.csv"
        file.write_text("jangan ditimpa", encoding="utf-8")
        self.assertEqual(self.jalankan("--minggu", "2026-01-12")[0], 0)
        self.assertEqual(file.read_text(encoding="utf-8"), "jangan ditimpa")
        self.server.assert_not_called()


class TesKey(TesYouTube):
    def semua_teks(self, layar):
        file = [f for f in self.root.rglob("*") if f.is_file() and f.name != ".env"]
        return layar + "".join(f.read_text(encoding="utf-8") for f in file)

    def test_key_hanya_dikirim_lewat_header(self):
        self.server = YouTubeTiruan({"v1": TesGalat.ISI})
        _, layar = self.jalankan("--minggu", "2026-01-12")
        for _, _, permintaan in self.server.permintaan:
            self.assertNotIn(KEY, permintaan.full_url)
            self.assertEqual(permintaan.get_header("X-goog-api-key"), KEY)
        self.assertNotIn(KEY, self.semua_teks(layar))

    def test_key_disensor_walaupun_muncul_di_pesan_galat(self):
        for isi in [galat(400, "badRequest", f"API key {KEY} not valid"), ValueError(f"galat {KEY}")]:
            self.server = YouTubeTiruan(isi)
            kode, layar = self.jalankan("--minggu", "2026-01-12")
            self.assertEqual(kode, 1)
            self.assertIn("<key disensor>", layar)
            self.assertNotIn(KEY, self.semua_teks(layar))

    def test_key_kosong_atau_tidak_wajar_berhenti_sebelum_membuka_internet(self):
        for isi in ["", "YOUTUBE_API_KEY=\n", "YOUTUBE_API_KEY='rahasia dengan spasi'\n"]:
            (self.root / ".env").write_text(isi, encoding="utf-8")
            kode, layar = self.jalankan("--minggu", "2026-01-12")
            self.assertEqual(kode, 1)
            self.assertIn("YOUTUBE_API_KEY", layar)
            self.assertNotIn("rahasia", layar)
        self.server.assert_not_called()


class TesIsiFile(TesYouTube):
    def test_kolom_dan_penyamaran_penulis(self):
        self.server = YouTubeTiruan({"0123456789E": [
            komentar("Ugx1", "2026-01-13T00:00:00Z", "rupiah, \"dolar\"\nbaris dua", "UCa"),
            komentar("Ugx2", "2026-01-13T01:00:00Z", "lagi", "UCa"),
            komentar("Ugx3", "2026-01-13T02:00:00Z", "dari pemilik", "UCpemilik")]})
        self.jalankan("--minggu", "2026-01-12")
        df = self.hasil()
        self.assertEqual(df["id_video"][0], "0123456789E")       # tetap teks
        self.assertEqual(df["judul_video"][0], "Rupiah & dolar")  # tanda HTML dikembalikan
        self.assertEqual(df["teks"][0], "rupiah, \"dolar\"\nbaris dua")
        self.assertEqual(df["penulis"][0], df["penulis"][1])     # penulis sama tetap dikenali
        self.assertEqual(list(df["pemilik_channel"]), ["", "", "ya"])
        isi = (self.root / "mentah" / "youtube_minggu_2026-01-12.csv").read_text(encoding="utf-8-sig")
        self.assertNotIn("nama_asli", isi)
        self.assertNotIn("UCa", isi)

    def test_komentar_berulang_dihitung_sekali(self):
        self.server = YouTubeTiruan({"v1": TesGalat.ISI * 3})
        self.jalankan("--minggu", "2026-01-12")
        self.assertEqual(len(self.hasil()), 1)


class TesPerintah(TesYouTube):
    def test_cek_menampilkan_tiga_minggu_tanpa_internet(self):
        kode, layar = self.jalankan("--cek")
        self.assertEqual(kode, 0)
        for teks in ["2026-01-12 sampai 2026-01-18", "2026-06-01 sampai 2026-06-07", "2026-09-07 sampai 2026-09-13"]:
            self.assertIn(teks, layar)
        self.assertNotIn(KEY, layar)
        self.server.assert_not_called()

    def test_perintah_yang_salah_ditolak(self):
        for argumen in [[], ["--minggu", "2026-01-13"], ["--minggu", "2099-01-05"], ["--minggu", "2025-12-29"]]:
            self.assertEqual(self.jalankan(*argumen)[0], 2, argumen)
        self.server.assert_not_called()

    def test_ringkas_menghitung_sebaran_hari(self):
        self.assertEqual(self.jalankan("--ringkas")[0], 1)   # BELUM ADA
        self.server = YouTubeTiruan({"v1": [komentar("a", "2026-01-11T17:00:00Z"), komentar("b", "2026-01-18T16:00:00Z")],
                                     "v2": [komentar("c", "2026-01-18T16:30:00Z")]})
        self.jalankan("--minggu", "2026-01-12")
        self.assertEqual(self.jalankan("--ringkas")[0], 0)
        baris = yt.baca_csv(self.root / "tabel" / "uji_coba_youtube.csv").iloc[0]
        self.assertEqual((baris["komentar"], baris["video"], baris["Senin"], baris["Selasa"], baris["Minggu"]),
                         ("3", "2", "1", "0", "2"))


if __name__ == "__main__":
    unittest.main()
