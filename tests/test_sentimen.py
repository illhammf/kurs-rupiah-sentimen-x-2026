"""Tes src/04_sentimen.py dengan judul dan label buatan di folder sementara. Data asli tidak dibaca.

Jalankan: .\\.venv\\Scripts\\python.exe -m unittest discover tests -v
"""
import contextlib
import importlib.util
import io
import random
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

spek = importlib.util.spec_from_file_location("sentimen", Path(__file__).resolve().parents[1] / "src" / "04_sentimen.py")
sentimen = importlib.util.module_from_spec(spek)
spek.loader.exec_module(sentimen)

KATA = {"positif": ["perkasa", "tangguh", "kokoh", "bangkit"], "netral": ["melemah", "menguat", "naik", "turun"],
        "negatif": ["ambruk", "anjlok", "rontok", "hancur"], "buang": ["liburan", "kuliner"]}
UMUM = {"positif": 70, "netral": 230, "negatif": 100}
KAMUS = [("perkasa", "positif", 1), ("buruk", "negatif", -1), ("ambruk", "negatif", -2), ("dolar ambruk", "netral", 0),
         ("jangan panik", "netral", 0), ("panik", "negatif", -1), ("tidak", "negasi", 0), ("jangan", "negasi", 0), ("gila", "ambigu", 0), ("🔥", "positif", 1)]


def tiruan_siap_pakai(judul):
    """Pengganti model IndoRoBERTa di tes, supaya cepat dan tidak perlu torch. Sengaja menganggap "melemah" negatif."""
    return ["positive" if re.search("perkasa|tangguh|kokoh|bangkit", j, re.I)
            else "negative" if re.search("ambruk|anjlok|rontok|hancur|melemah|turun", j, re.I) else "neutral" for j in judul]


def buat_data(folder, komposisi, acak=0.1):
    """Menulis label_ilham.xlsx, kunci_label.csv, dan judul_bersih.csv. Sebagian label sengaja tidak cocok dengan katanya."""
    r = random.Random(1)
    label = [nama for nama, n in komposisi.items() for _ in range(n)]
    r.shuffle(label)
    judul = []
    for i, nama in enumerate(label):
        sumber = r.choice(list(KATA)) if nama != "buang" and r.random() < acak else nama
        judul.append(f"Rupiah {r.choice(KATA[sumber])} {r.choice(['pagi', 'sore', 'siang'])} ini ke Rp1{i % 9}.{100 + i}")
    no = range(1, len(label) + 1)
    pd.DataFrame({"no": no, "judul": judul, "label": label, "ragu": ""}).to_excel(folder / "label_ilham.xlsx", index=False)
    berita = [f"id{i}" for i in no]
    pd.DataFrame({"no": no, "id_berita": berita, "pelabel2": ""}).to_csv(folder / "kunci_label.csv", index=False)
    tambahan = pd.DataFrame({"id_berita": ["x1", "x2"], "judul": ["Rupiah ambruk lagi", "Rupiah naik lagi"]})
    pd.concat([pd.DataFrame({"id_berita": berita, "judul": judul}), tambahan]).assign(
        minggu=1, tanggal_terbit="2026-01-05 09:00:00").to_csv(folder / "judul_bersih.csv", index=False)


class Dasar(unittest.TestCase):
    def setUp(self):
        sementara = tempfile.TemporaryDirectory()
        self.addCleanup(sementara.cleanup)
        self.bersih, self.tabel = Path(sementara.name) / "bersih", Path(sementara.name) / "tabel"
        self.bersih.mkdir()
        self.dibaca_model = []          # semua judul yang pernah ditunjukkan ke model siap pakai

        def tiruan(judul):
            self.dibaca_model += list(judul)
            return tiruan_siap_pakai(judul)
        for nama, nilai in [("FOLDER_BERSIH", self.bersih), ("FOLDER_TABEL", self.tabel), ("label_asli_siap_pakai", tiruan)]:
            tambalan = mock.patch.object(sentimen, nama, nilai)
            tambalan.start()
            self.addCleanup(tambalan.stop)

    def jalankan(self, *argumen):
        with contextlib.redirect_stdout(io.StringIO()) as layar:
            kode = sentimen.main(list(argumen))
        self.layar = layar.getvalue()
        return kode

    def baca(self, nama):
        return pd.read_csv(self.tabel / nama, encoding="utf-8-sig")

    def ubah_label(self, ubah):
        df = pd.read_excel(self.bersih / "label_ilham.xlsx", dtype=str, keep_default_na=False)
        ubah(df)
        df.to_excel(self.bersih / "label_ilham.xlsx", index=False)


class TesKamus(unittest.TestCase):
    def nilai(self, judul, kamus=None):
        kamus = kamus or {tuple(sentimen.pecah_kata(i)): (k, b) for i, k, b in KAMUS}
        return sentimen.nilai_kamus(judul, kamus)["label"]

    def test_cara_hitung_sesuai_panduan(self):
        for judul, harapan in [
            ("Rupiah Perkasa!", "positif"), ("Rupiah ditutup di Rp17.000", "netral"), ("Rupiah AMBRUK", "negatif"),
            ("Dolar ambruk", "netral"),                       # istilah terpanjang menang, jadi "ambruk" tidak dihitung
            ("Rupiah tidak buruk", "positif"),                # negasi membalik
            ("Rupiah tidak terlalu buruk", "positif"),        # negasi 2 kata sebelumnya masih berlaku
            ("Tidak ada yang bilang buruk", "negatif"),       # lebih dari 2 kata, tidak berlaku
            ("Jangan panik", "netral"),                       # satu frasa, bukan negasi lalu "panik"
            ("Rupiah perkasa, pasar buruk", "netral"), ("Rupiah 🔥", "positif"), ("Gila", "netral"),
            ("Rupiah-ambruk", "negatif"),
        ]:
            self.assertEqual(self.nilai(judul), harapan, judul)

    def test_istilah_ambigu_ditandai(self):
        kamus = {tuple(sentimen.pecah_kata(i)): (k, b) for i, k, b in KAMUS}
        self.assertTrue(sentimen.nilai_kamus("Rupiah gila", kamus)["ambigu"])
        self.assertFalse(sentimen.nilai_kamus("Rupiah ambruk", kamus)["ambigu"])

    def test_kamus_proyek_cocok_dengan_contoh_di_panduan(self):
        kamus = sentimen.muat_kamus()
        for judul, harapan in [("Rupiah melemah ke Rp16.880 per dolar AS", "netral"), ("Rupiah ditutup menguat ke Rp17.900", "netral"),
                               ("Rupiah ambruk", "negatif"), ("Rupiah makin perkasa di hadapan dolar AS", "positif"),
                               ("Rupiah melemah, pengusaha khawatir biaya impor naik", "negatif"), ("Dolar AS ambruk", "netral")]:
            self.assertEqual(self.nilai(judul, kamus), harapan, judul)


class TesKappa(Dasar):
    def tulis_pelabel2(self, label):
        ilham = pd.read_excel(self.bersih / "label_ilham.xlsx", dtype=str, keep_default_na=False)
        ilham.head(len(label)).assign(label=label).to_excel(self.bersih / "label_pelabel2.xlsx", index=False)
        return ilham["label"].head(len(label)).tolist()

    def test_sama_dengan_hitungan_tangan(self):
        buat_data(self.bersih, {"positif": 10, "netral": 60, "negatif": 25, "buang": 5})
        a = pd.read_excel(self.bersih / "label_ilham.xlsx", dtype=str, keep_default_na=False)["label"].tolist()
        b = ["netral" if i % 4 == 0 else x for i, x in enumerate(a)]
        self.tulis_pelabel2(b)
        self.assertEqual(self.jalankan("--kappa"), 0)
        po = sum(x == y for x, y in zip(a, b)) / len(a)                                    # kesepakatan nyata
        pe = sum(a.count(k) * b.count(k) for k in set(a + b)) / len(a) ** 2                # kesepakatan karena kebetulan
        tabel = self.baca("kappa.csv").set_index("cakupan")
        self.assertAlmostEqual(tabel["kappa"].iloc[0], (po - pe) / (1 - pe), places=6)
        self.assertEqual(tabel["jumlah_judul"].iloc[0], 100)
        self.assertLess(tabel["jumlah_judul"].iloc[1], 100)   # baris kedua tanpa judul yang dibuang

    def test_semua_label_sama_tidak_membuat_error(self):
        buat_data(self.bersih, {"netral": 20})
        self.tulis_pelabel2(["netral"] * 20)
        self.assertEqual(self.jalankan("--kappa"), 0)
        self.assertIn("tidak bisa dihitung", self.layar)

    def test_label_tambahan_ikut_kappa_dan_sampel_400_dilaporkan_terpisah(self):
        # Pelabel kedua mengerjakan 20 judul sampel dan 10 judul di luar sampel, yang label AI-nya ada di file tambahan
        buat_data(self.bersih, {"positif": 10, "netral": 60, "negatif": 25, "buang": 5})
        a = self.tulis_pelabel2(["netral"] * 20)
        tambahan = pd.DataFrame({"no": [str(n) for n in range(401, 411)], "judul": [f"Judul tambahan {n}" for n in range(10)],
                                 "label": ["negatif"] * 5 + ["netral"] * 5, "ragu": ""})
        tambahan.to_excel(self.bersih / "label_tambahan_ai.xlsx", index=False)
        dua = pd.read_excel(self.bersih / "label_pelabel2.xlsx", dtype=str, keep_default_na=False)
        pd.concat([dua, tambahan.assign(label="negatif")]).to_excel(self.bersih / "label_pelabel2.xlsx", index=False)
        self.assertEqual(self.jalankan("--kappa"), 0)
        tabel = self.baca("kappa.csv")
        self.assertEqual(tabel["jumlah_judul"].iloc[0], 30)
        self.assertEqual(tabel["jumlah_sama"].iloc[0], a.count("netral") + 5)
        sampel = tabel[tabel["cakupan"].str.contains("sampel 400")]
        self.assertEqual(sampel["jumlah_judul"].iloc[0], 20)
        self.assertEqual(sampel["jumlah_sama"].iloc[0], a.count("netral"))

    def test_judul_pelabel2_tanpa_label_ai_ditolak(self):
        buat_data(self.bersih, {"netral": 20, "negatif": 10})
        df = pd.read_excel(self.bersih / "label_ilham.xlsx", dtype=str, keep_default_na=False).head(3)
        df.assign(no=["901", "902", "903"]).to_excel(self.bersih / "label_pelabel2.xlsx", index=False)
        self.assertEqual(self.jalankan("--kappa"), 1)

    def test_baris_yang_tergeser_ketahuan(self):
        buat_data(self.bersih, {"netral": 20, "negatif": 10})
        df = pd.read_excel(self.bersih / "label_ilham.xlsx", dtype=str, keep_default_na=False).head(10)
        df.assign(judul=df["judul"].tolist()[::-1]).to_excel(self.bersih / "label_pelabel2.xlsx", index=False)
        self.assertEqual(self.jalankan("--kappa"), 1)
        self.assertIn("judul", self.layar)


class TesLabel(Dasar):
    def test_label_yang_belum_siap_ditolak(self):
        def isi(baris, nilai):
            return lambda df: df.__setitem__("label", [nilai if i == baris else x for i, x in enumerate(df["label"])])
        for ubah, pesan in [(isi(3, ""), "belum dilabeli"), (isi(3, "negativ"), "negativ"),
                            (lambda df: df.__setitem__("no", ["1"] * len(df)), "ganda"),
                            (lambda df: df.__setitem__("judul", df["judul"].tolist()[::-1]), "judul")]:
            buat_data(self.bersih, UMUM)
            self.ubah_label(ubah)
            self.assertEqual(self.jalankan("--bandingkan"), 1)
            self.assertIn(pesan, self.layar)
            self.assertFalse(self.tabel.exists())

    def test_huruf_besar_dan_spasi_dimaafkan(self):
        buat_data(self.bersih, UMUM)
        self.ubah_label(lambda df: df.__setitem__("label", [f" {x.upper()} " for x in df["label"]]))
        self.assertEqual(self.jalankan("--bandingkan"), 0)


class TesModel(Dasar):
    def bagian(self):
        return pd.read_csv(self.bersih / "pembagian_label.csv", encoding="utf-8-sig")

    def test_pembagian_250_dan_150(self):
        buat_data(self.bersih, UMUM)
        self.assertEqual(self.jalankan("--bandingkan"), 0)
        tabel = pd.crosstab(self.bagian()["label"], self.bagian()["bagian"])
        self.assertEqual(tabel.sum().to_dict(), {"pengembangan": 250, "uji": 150})
        # Perbandingan label di kedua bagian hampir sama
        selisih = (tabel["uji"] / 150 - tabel["pengembangan"] / 250).abs()
        self.assertLess(selisih.max(), 0.01)

    def test_judul_buang_dikeluarkan_dan_dilaporkan(self):
        buat_data(self.bersih, {"positif": 60, "netral": 210, "negatif": 90, "buang": 40})
        self.assertEqual(self.jalankan("--bandingkan"), 0)
        self.assertIn("40 judul berlabel buang", self.layar)
        self.assertEqual(self.baca("label_manual.csv").set_index("label").loc["buang", ["jumlah", "pengembangan", "uji"]].tolist(), [40, 0, 0])
        self.assertEqual(self.bagian()["bagian"].value_counts().to_dict(), {"pengembangan": 225, "uji": 135})   # tetap 250 : 150
        self.assertNotIn("buang", set(self.bagian()["label"]))

    def test_model_yang_belajar_mengalahkan_tebakan(self):
        buat_data(self.bersih, UMUM)
        self.jalankan("--bandingkan")
        tabel = self.baca("model_pengembangan.csv").set_index("model")
        self.assertEqual(set(tabel.index), {"Kamus", "Naive Bayes", "SVM", sentimen.SIAP_PAKAI, "Selalu kelas terbanyak"})
        # Tiruan model siap pakai menganggap "melemah" negatif, padahal menurut panduan netral, jadi nilainya lebih rendah
        self.assertLess(tabel.loc[sentimen.SIAP_PAKAI, "macro_f1"], tabel["macro_f1"].max())
        self.assertEqual((tabel["peran"] == "terpilih").sum(), 1)
        terpilih = tabel[tabel["peran"] == "terpilih"].iloc[0]
        self.assertEqual(terpilih["macro_f1"], tabel.drop("Selalu kelas terbanyak")["macro_f1"].max())
        self.assertGreater(terpilih["macro_f1"], 0.75)
        self.assertLess(tabel.loc["Selalu kelas terbanyak", "macro_f1"], 0.35)

    def test_data_uji_tidak_memengaruhi_pemilihan_model(self):
        buat_data(self.bersih, UMUM)
        self.jalankan("--bandingkan")
        sebelum = self.baca("model_pengembangan.csv")
        uji = set(self.bagian().query("bagian == 'uji'")["no"].astype(str))
        # Semua label data uji dirusak. Jika model sempat melihatnya, angkanya pasti berubah
        self.ubah_label(lambda df: df.__setitem__("label", ["positif" if n in uji else x for n, x in zip(df["no"], df["label"])]))
        self.assertEqual(self.jalankan("--bandingkan"), 0)
        pd.testing.assert_frame_equal(sebelum, self.baca("model_pengembangan.csv"))

    def test_data_uji_hanya_bisa_dipakai_sekali(self):
        buat_data(self.bersih, UMUM)
        self.assertEqual(self.jalankan("--uji"), 1)                # belum ada model terpilih
        self.jalankan("--bandingkan")
        self.assertNotIn("data uji:", self.layar.lower())
        self.assertEqual(self.jalankan("--uji"), 0)
        isi = (self.tabel / "model_uji.csv").read_bytes()
        hasil = self.baca("model_uji.csv").set_index("ukuran")["nilai"]
        terpilih = self.baca("model_pengembangan.csv").query("peran == 'terpilih'")["model"].iloc[0]
        self.assertEqual((hasil["model"], int(hasil["jumlah_judul_uji"])), (terpilih, 150))
        matriks = self.baca("confusion_matrix.csv").set_index("label_manual")
        self.assertEqual(int(matriks.to_numpy().sum()), 150)
        # Dihitung ulang di luar skrip: dilatih hanya dengan data pengembangan, baris matriks = label manual
        bagian = self.bagian()
        latih, tes = (bagian[bagian["bagian"] == b] for b in ("pengembangan", "uji"))
        tebakan = sentimen.tebak(terpilih, latih, tes["judul"])
        for manual in sentimen.LABEL:
            for tebak in sentimen.LABEL:
                self.assertEqual(matriks.loc[manual, tebak], sum(a == manual and t == tebak for a, t in zip(tes["label"], tebakan)))
        self.assertAlmostEqual(float(hasil["akurasi"]), sum(a == t for a, t in zip(tes["label"], tebakan)) / 150, places=6)
        for perintah in ["--uji", "--bandingkan"]:                 # memilih model lagi setelah melihat hasil uji juga dilarang
            self.assertEqual(self.jalankan(perintah), 1)
            self.assertIn("sudah dipakai", self.layar)
        self.assertEqual((self.tabel / "model_uji.csv").read_bytes(), isi)

    def test_label_berubah_setelah_memilih_model(self):
        buat_data(self.bersih, UMUM)
        self.jalankan("--bandingkan")
        awal = self.bagian().set_index("no")["bagian"]
        self.ubah_label(lambda df: df.__setitem__("label", ["buang", *df["label"][1:]]))
        self.assertEqual(self.jalankan("--uji"), 1)
        self.assertIn("--bandingkan", self.layar)
        self.assertFalse((self.tabel / "model_uji.csv").exists())
        self.assertEqual(self.jalankan("--bandingkan"), 0)
        kini = self.bagian().set_index("no")["bagian"]
        self.assertEqual(len(kini), 399)
        self.assertTrue((kini == awal.loc[kini.index]).all())      # tidak ada judul yang pindah bagian

    def test_kelas_sangat_sedikit(self):
        buat_data(self.bersih, {"positif": 6, "netral": 300, "negatif": 94})
        self.assertEqual(self.jalankan("--bandingkan"), 0)
        self.assertIn("positif hanya 6 judul", self.layar)
        self.assertEqual(self.jalankan("--uji"), 0)
        self.assertEqual(self.baca("confusion_matrix.csv").shape, (3, 4))

    def test_kelas_hampir_kosong_berhenti_dengan_pesan(self):
        for komposisi in [{"positif": 2, "netral": 300, "negatif": 98}, {"netral": 300, "negatif": 100}]:
            buat_data(self.bersih, komposisi)
            self.assertEqual(self.jalankan("--bandingkan"), 1)
            self.assertIn("positif", self.layar)
            self.assertFalse((self.tabel / "model_pengembangan.csv").exists())


class TesSiapPakai(Dasar):
    def test_label_inggris_dipetakan(self):
        with mock.patch.object(sentimen, "label_asli_siap_pakai", lambda j: ["positive", "neutral", "negative"]):
            self.assertEqual(sentimen.tebak(sentimen.SIAP_PAKAI, None, ["a", "b", "c"]), ["positif", "netral", "negatif"])
        with mock.patch.object(sentimen, "label_asli_siap_pakai", lambda j: ["LABEL_0"] * len(j)):
            with self.assertRaisesRegex(sentimen.Berhenti, "LABEL_0"):
                sentimen.tebak(sentimen.SIAP_PAKAI, None, ["a"])

    def test_tidak_belajar_dari_label_kita(self):
        latih = pd.DataFrame({"judul": ["Rupiah melemah"] * 4, "label": ["positif"] * 4})
        self.assertEqual(sentimen.tebak(sentimen.SIAP_PAKAI, latih, ["Rupiah melemah"]), ["negatif"])

    def test_data_uji_tidak_pernah_dibaca_saat_memilih(self):
        buat_data(self.bersih, UMUM)
        self.assertEqual(self.jalankan("--bandingkan"), 0)
        bagian = pd.read_csv(self.bersih / "pembagian_label.csv", encoding="utf-8-sig")
        self.assertEqual(sorted(self.dibaca_model), sorted(bagian.query("bagian == 'pengembangan'")["judul"]))

    def test_terpilih_lalu_dipakai_untuk_uji_dan_semua_judul(self):
        buat_data(self.bersih, UMUM)
        label = pd.read_excel(self.bersih / "label_ilham.xlsx", dtype=str).set_index("judul")["label"]
        inggris = {"positif": "positive", "netral": "neutral", "negatif": "negative"}
        sempurna = lambda judul: [inggris[label.get(j, "netral")] for j in judul]   # tiruan yang selalu benar
        with mock.patch.object(sentimen, "label_asli_siap_pakai", sempurna):
            self.jalankan("--bandingkan")
            tabel = pd.read_csv(self.tabel / "model_pengembangan.csv", encoding="utf-8-sig").set_index("model")
            self.assertEqual(tabel.loc[sentimen.SIAP_PAKAI, "peran"], "terpilih")
            self.assertEqual(self.jalankan("--uji"), 0)
            self.assertEqual(pd.read_csv(self.tabel / "model_uji.csv", encoding="utf-8-sig").set_index("ukuran").loc["macro_f1", "nilai"], "1.0")
            self.assertEqual(self.jalankan("--labeli"), 0)
        self.assertIn(f"dilabeli oleh {sentimen.SIAP_PAKAI}", self.layar)

    def test_model_belum_diunduh(self):
        buat_data(self.bersih, UMUM)

        def belum_ada(judul):
            raise OSError("tidak ada di cache")
        with mock.patch.object(sentimen, "label_asli_siap_pakai", belum_ada):
            self.assertEqual(self.jalankan("--bandingkan"), 1)
        self.assertIn("--unduh-model", self.layar)
        self.assertFalse((self.tabel / "model_pengembangan.csv").exists())


def model_asli_tersedia():
    try:
        from huggingface_hub import try_to_load_from_cache
        return isinstance(try_to_load_from_cache(sentimen.MODEL_SIAP_PAKAI, "model.safetensors", revision=sentimen.REVISI_SIAP_PAKAI), str)
    except ImportError:
        return False


@unittest.skipUnless(model_asli_tersedia(), "model siap pakai belum diunduh")
class TesModelAsli(unittest.TestCase):
    def test_label_dan_hasil_yang_sama_jika_diulang(self):
        judul = ["Rupiah perkasa", "Rupiah ditutup di Rp17.000", "Rupiah ambruk"]
        pertama = sentimen.label_asli_siap_pakai(judul)
        self.assertEqual(pertama, sentimen.label_asli_siap_pakai(judul))
        self.assertTrue(set(pertama) <= set(sentimen.PETA_SIAP_PAKAI))
        self.assertEqual(set(sentimen.muat_siap_pakai()[1].config.id2label.values()), set(sentimen.PETA_SIAP_PAKAI))


class TesLabeliSemua(Dasar):
    def test_semua_judul_diberi_label_kecuali_yang_dibuang(self):
        buat_data(self.bersih, {**UMUM, "netral": 220, "buang": 10})
        self.assertEqual(self.jalankan("--labeli"), 1)             # model belum diuji
        self.jalankan("--bandingkan")
        self.jalankan("--uji")
        self.assertEqual(self.jalankan("--labeli"), 0)
        hasil = pd.read_csv(self.bersih / "judul_sentimen.csv", encoding="utf-8-sig").set_index("id_berita")
        self.assertEqual(len(hasil), 392)                          # 400 + 2 judul tanpa label - 10 yang dibuang
        self.assertEqual(hasil.loc[["x1", "x2"], "sentimen"].tolist(), ["negatif", "netral"])
        self.assertIn("tanggal_terbit", hasil)

    def test_berhenti_jika_kinerja_di_bawah_batas(self):
        buat_data(self.bersih, UMUM, acak=1.0)                     # label tidak ada hubungannya dengan judul
        self.jalankan("--bandingkan")
        self.assertEqual(self.jalankan("--uji"), 0)
        self.assertIn("di bawah 0,60", self.layar)
        self.assertEqual(self.jalankan("--labeli"), 1)
        self.assertFalse((self.bersih / "judul_sentimen.csv").exists())


class TesCekPelabel2(Dasar):
    def test_hanya_judul_yang_tidak_dipakai_menyusun_model(self):
        # Pelabel kedua: 60 judul sampel (sebagian pengembangan, sebagian uji) dan 10 judul di luar sampel, satu berlabel buang
        buat_data(self.bersih, UMUM)
        self.jalankan("--bandingkan")
        sampel = pd.read_excel(self.bersih / "label_ilham.xlsx", dtype=str, keep_default_na=False).head(60)
        luar = pd.DataFrame({"no": [str(n) for n in range(401, 411)], "judul": ["Rupiah ambruk"] * 5 + ["Rupiah naik"] * 5,
                             "label": ["negatif"] * 5 + ["netral"] * 4 + ["buang"], "ragu": ""})
        manusia = pd.concat([sampel.assign(label=["positif", "netral", "negatif"] * 20), luar], ignore_index=True)
        manusia.to_excel(self.bersih / "label_pelabel2.xlsx", index=False)
        self.assertEqual(self.jalankan("--cek-pelabel2"), 1)       # model belum diuji
        self.assertFalse((self.tabel / "model_vs_pelabel2.csv").exists())
        self.jalankan("--uji")
        self.assertEqual(self.jalankan("--cek-pelabel2"), 0)

        bagian = pd.read_csv(self.bersih / "pembagian_label.csv", dtype=str, encoding="utf-8-sig")
        latih = bagian[bagian["bagian"] == "pengembangan"]
        harapan = manusia[~manusia["no"].isin(latih["no"]) & (manusia["label"] != "buang")]
        self.assertTrue(9 < len(harapan) < 69)                     # memang ada judul pengembangan yang dibuang
        model = self.baca("model_uji.csv").set_index("ukuran")["nilai"]["model"]
        sama = sum(a == t for a, t in zip(harapan["label"], sentimen.tebak(model, latih, harapan["judul"])))
        hasil = self.baca("model_vs_pelabel2.csv").set_index("ukuran")["nilai"]
        self.assertEqual((hasil["model"], int(hasil["jumlah_judul"]), int(hasil["jumlah_sama"])), (model, len(harapan), sama))
        self.assertAlmostEqual(float(hasil["akurasi"]), sama / len(harapan), places=6)
        self.assertIn("kappa", hasil)


class TesTeks(unittest.TestCase):
    def test_angka_kurs_disamarkan(self):
        # Angka kurs menunjukkan waktu dan nilai X. Model tidak boleh menebak sentimen dari sana
        self.assertEqual(sentimen.rapikan("Rupiah ke Rp17.900"), sentimen.rapikan("Rupiah ke Rp 16.100"))
        self.assertIn("tidak", sentimen.rapikan("Rupiah TIDAK buruk"))


if __name__ == "__main__":
    unittest.main()
