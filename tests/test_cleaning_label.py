"""Tes src/02_cleaning.py dan src/03_lembar_label.py dengan data buatan.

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
from openpyxl import load_workbook


def muat(nama):
    file = Path(__file__).resolve().parents[1] / "src" / f"{nama}.py"
    spek = importlib.util.spec_from_file_location(nama, file)   # nama file diawali angka
    modul = importlib.util.module_from_spec(spek)
    spek.loader.exec_module(modul)
    return modul


cleaning, lembar = muat("02_cleaning"), muat("03_lembar_label")


def berita(judul, waktu="2026-01-05 09:00:00", nomor=None):
    return {"halaman": "1", "id_berita": nomor or judul, "judul": judul, "tanggal_terbit": waktu,
            "kategori": "Market", "url": f"https://contoh/{nomor or judul}"}


class TesTopik(unittest.TestCase):
    def test_sesuai_topik(self):
        for judul in ["Rupiah Melemah ke Rp18.395", "IHSG & Rupiah Kompak Menguat", "Dolar AS Tembus Rp17.000",
                      "Dolar Dibuka Naik ke Rp16.575", "USD Nyaris Rp 18.000", "Nilai Tukar RI Tertekan Dolar AS",
                      "Dolar Bisa Tembus Rp21.000", "Dolar Cuma Rp6.550 di Era Lama"]:
            self.assertEqual(cleaning.alasan_dibuang(judul), "", judul)

    def test_di_luar_topik(self):
        for judul in ["IHSG Bangkit & Melesat Lebih Dari 2%", "Harga Emas Naik Saat Dolar AS Melemah",
                      "Trump Ngamuk! Ada Soal BBM?", "Won dan Yen Ambruk di Hadapan Dolar AS",
                      "Laba Bank Tembus Rp17 Triliun", "Dolar Naik, Emas Jadi Rp2.500.000", "Dolar Naik, Utang Rp1.200 Triliun"]:
            self.assertNotEqual(cleaning.alasan_dibuang(judul), "", judul)

    def test_rupiah_terhadap_mata_uang_lain_dibuang(self):
        for judul in ["Rupiah Menguat terhadap Ringgit", "Rupiah Keok Lawan Dolar Singapura", "Ringgit Tembus Rp4.300, Rekor Lawan Rupiah",
                      "1 SGD Setara Rp 14.240", "Dolar Singapura Tembus Rp14.000", "Dolar Australia Naik ke Rp11.500", "Kurs Yen ke Rupiah Hari Ini"]:
            self.assertEqual(cleaning.alasan_dibuang(judul), "hanya rupiah terhadap mata uang lain", judul)

    def test_kondisi_rupiah_secara_umum_tetap_dipakai(self):
        for judul in ["Rupiah, Yen, dan Ringgit Melemah", "Mata Uang Asia Hari Ini: Won Naik, Rupiah Turun", "Asia Tertekan: Ringgit-Rupiah Turun",
                      "Rupiah Turun ke Rp17.500/US$, Naik Lawan Ringgit", "Bukan Cuma Lawan Dolar, Rupiah Turun terhadap Yen",
                      "Pemerintah Pakai Yuan untuk Impor, Rupiah Tertekan", "Yen dan Won Turun, Rupiah ke Rp17.900",
                      "Perjanjian Dagang Ditandatangani, Rupiah Naik", "Menteri Tanda Tangan Perjanjian, Rupiah Naik", "Rekor Baru Dicetak, Rupiah Turun"]:
            self.assertEqual(cleaning.alasan_dibuang(judul), "", judul)

    def test_uang_fisik_dibuang(self):
        for judul in ["Rupiah Bertanda Tangan Menteri Baru Tetap Sah", "Rupiah Baru Dicetak, Kolektor Mau?", "Polisi Sita Rupiah Palsu"]:
            self.assertEqual(cleaning.alasan_dibuang(judul), "tentang uang fisik, bukan kurs", judul)

    def test_keputusan_manual_dicatat_dengan_alasannya(self):
        nomor = next(iter(cleaning.KEPUTUSAN_MANUAL))
        bersih, dibuang, _ = cleaning.bersihkan(pd.DataFrame([berita("Rupiah A", nomor=nomor), berita("Rupiah B", nomor="1")]))
        self.assertEqual((list(bersih["id_berita"]), list(dibuang["alasan"])), (["1"], [cleaning.KEPUTUSAN_MANUAL[nomor]]))

    def test_judul_yang_dikembalikan_saat_peninjauan_tetap_dipakai(self):
        # Judul buatan yang mirip aslinya: pola otomatis membuangnya, peninjauan 29 Desember memakainya
        contoh = {"749158": "AS Serang Iran, Segini Harga Dolar AS di Money Changer",
                  "732803": "Beli Dolar AS Mau Dibatasi, Segini Harga di Money Changer",
                  "738935": "Dolar AS-Singapura & Ringgit Makin Mahal, Segini di Money Changer",
                  "739785": "Warga RI Ngirit Beli Buah, Biang Keroknya Dolar Mahal",
                  "728770": "Asia Campur Aduk, Rupiah Beda Arah vs Won Cs"}
        self.assertTrue(all(cleaning.alasan_dibuang(j) for j in contoh.values()))
        mentah = pd.DataFrame([berita(j, nomor=n) for n, j in contoh.items()] + [berita("Dolar Ngamuk", nomor="1")])
        bersih, dibuang, _ = cleaning.bersihkan(mentah)
        self.assertEqual((sorted(bersih["id_berita"]), list(dibuang["id_berita"])), (sorted(contoh), ["1"]))

    def test_awalan_video(self):
        for judul in ["Video:Rupiah Naik", "Video: Rupiah Naik", "Video; Rupiah  Naik", "VIDEO : Rupiah Naik"]:
            self.assertEqual(cleaning.tanpa_awalan(judul), "Rupiah Naik", judul)
        self.assertEqual(cleaning.tanpa_awalan("Video Call Bikin Rupiah Hemat"), "Video Call Bikin Rupiah Hemat")


class TesCleaning(unittest.TestCase):
    def test_jumlah_tiap_langkah(self):
        mentah = pd.DataFrame([
            berita("Rupiah A", nomor="1"), berita("Rupiah A", nomor="1"),            # URL ganda
            berita("Rupiah Lama", "2026-01-04 23:59:59"), berita("Rupiah Baru", "2026-12-21 00:00:00"),
            berita("Video:Rupiah B"), berita("Video: Rupiah  B", nomor="b2"),        # ganda setelah awalan dihapus
            berita("IHSG Naik"), berita("Rupiah C", "2026-12-20 23:59:59"),
        ])
        bersih, dibuang, alur = cleaning.bersihkan(mentah)
        self.assertEqual(list(alur["sisa"]), [8, 7, 5, 5, 4, 3])
        self.assertEqual(int(alur["diubah"].sum()), 2)
        self.assertEqual(sorted(bersih["judul"]), ["Rupiah A", "Rupiah B", "Rupiah C"])
        self.assertEqual(list(bersih.sort_values("judul")["minggu"]), [1, 1, 50])
        self.assertEqual(len(dibuang), 5)
        self.assertTrue((dibuang["alasan"] != "").all())

    def test_judul_ganda_hanya_jika_sama_persis_di_hari_yang_sama(self):
        mentah = pd.DataFrame([
            berita("Rupiah A", "2026-03-02 15:00:00", nomor="1"), berita("Rupiah A", "2026-03-02 08:00:00", nomor="2"),
            berita("Rupiah A", "2026-03-03 08:00:00", nomor="3"),     # hari berikutnya: berita lain dengan judul berulang
            berita("Rupiah A", "2026-09-29 08:00:00", nomor="4"),     # berbulan-bulan kemudian
            berita("rupiah a", "2026-03-02 09:00:00", nomor="5"),     # huruf berbeda, jadi tidak sama persis
        ])
        bersih, dibuang, alur = cleaning.bersihkan(mentah)
        self.assertEqual(sorted(bersih["id_berita"]), ["2", "3", "4", "5"])       # yang terbit lebih dulu dipertahankan
        self.assertEqual((list(dibuang["id_berita"]), list(dibuang["alasan"])), (["1"], ["judul ganda"]))
        self.assertEqual(alur.set_index("langkah").loc["Buang judul ganda", "dibuang"], 1)

    def test_minggu_tanpa_judul_tetap_muncul(self):
        bersih, _, _ = cleaning.bersihkan(pd.DataFrame([berita("Rupiah A")]))
        tabel = cleaning.hitung_mingguan(bersih)
        self.assertEqual((len(tabel), tabel["jumlah_judul"].sum(), tabel["jumlah_judul"].iloc[49]), (50, 1, 0))
        self.assertEqual((tabel["mulai"].iloc[0], tabel["mulai"].iloc[49]), ("2026-01-05", "2026-12-14"))


class TesLembarLabel(unittest.TestCase):
    def setUp(self):
        # Minggu 1 hanya punya 3 judul, minggu lain 30
        self.bersih = pd.DataFrame([{"id_berita": f"{m}-{i}", "minggu": m, "judul": f"Rupiah {m} {i}", "tanggal_terbit": "x"}
                                    for m in range(1, 51) for i in range(3 if m == 1 else 30)])

    def test_sampel_tersebar_dan_bisa_diulang(self):
        sampel = lembar.pilih_sampel(self.bersih)
        self.assertEqual((len(sampel), sampel["id_berita"].nunique()), (400, 400))
        per_minggu = sampel["minggu"].value_counts()
        self.assertEqual((per_minggu[1], per_minggu.drop(1).min(), per_minggu.drop(1).max()), (3, 8, 9))
        self.assertEqual(list(sampel["no"]), list(range(1, 401)))
        self.assertFalse(sampel["minggu"].is_monotonic_increasing)   # urutannya tidak membocorkan waktu
        pd.testing.assert_frame_equal(sampel, lembar.pilih_sampel(self.bersih))
        kedua = sampel[sampel["pelabel2"] == "ya"]
        self.assertEqual((len(kedua), kedua["minggu"].nunique(), kedua["minggu"].value_counts().max()), (100, 50, 2))

    def test_judul_yang_sudah_dibahas_tidak_ikut(self):
        self.bersih.loc[:2, "id_berita"] = [*lembar.SUDAH_DIBAHAS, "lain"][:3]
        self.assertFalse(lembar.pilih_sampel(self.bersih)["id_berita"].isin(lembar.SUDAH_DIBAHAS).any())

    def test_isi_excel_dan_tidak_ditimpa(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(lembar, "FOLDER", Path(folder)), \
                contextlib.redirect_stdout(io.StringIO()) as layar:
            self.bersih.to_csv(Path(folder) / "judul_bersih.csv", index=False)
            self.assertEqual(lembar.main(), 0)
            for nama, jumlah in [("label_ilham.xlsx", 400), ("label_pelabel2.xlsx", 100)]:
                ws = load_workbook(Path(folder) / nama).active
                baris = list(ws.iter_rows(values_only=True))
                self.assertEqual(baris[0], ("no", "judul", "label", "ragu"))
                self.assertEqual(len(baris) - 1, jumlah)
                self.assertTrue(all(b[2] is None and b[3] is None for b in baris[1:]))
                pilihan = {str(v.sqref): v.formula1 for v in ws.data_validations.dataValidation}
                self.assertEqual(pilihan, {f"C2:C{jumlah + 1}": '"positif,netral,negatif,buang"', f"D2:D{jumlah + 1}": '"ya"'})
            isi = (Path(folder) / "label_ilham.xlsx").read_bytes()
            self.assertEqual(lembar.main(), 1)
            self.assertIn("tidak ditimpa", layar.getvalue())
            self.assertEqual((Path(folder) / "label_ilham.xlsx").read_bytes(), isi)


if __name__ == "__main__":
    unittest.main()
