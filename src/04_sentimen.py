"""Tahap 5: memilih model sentimen dari label manual, lalu melabeli semua judul.

Cara pakai (PowerShell, dari folder proyek), berurutan:
  .\\.venv\\Scripts\\python.exe src\\04_sentimen.py --unduh-model  sekali saja, mengunduh model siap pakai (sekitar 500 MB)
  .\\.venv\\Scripts\\python.exe src\\04_sentimen.py --kappa        kesepakatan Ilham dan pelabel kedua
  .\\.venv\\Scripts\\python.exe src\\04_sentimen.py --bandingkan   memilih model dengan data pengembangan
  .\\.venv\\Scripts\\python.exe src\\04_sentimen.py --uji          SEKALI SAJA: menguji model terpilih
  .\\.venv\\Scripts\\python.exe src\\04_sentimen.py --cek-pelabel2 mencocokkan model yang sudah diuji dengan label manusia
  .\\.venv\\Scripts\\python.exe src\\04_sentimen.py --labeli       melabeli semua judul

Keluaran:
  hasil/tabel/kappa.csv                Cohen's kappa
  hasil/tabel/label_manual.csv         jumlah tiap label, termasuk yang dibuang
  data/bersih/pembagian_label.csv      judul mana yang masuk data pengembangan dan data uji
  hasil/tabel/model_pengembangan.csv   perbandingan model
  hasil/tabel/model_uji.csv            kinerja akhir model terpilih
  hasil/tabel/confusion_matrix.csv     baris: label manual, kolom: tebakan model
  hasil/tabel/model_vs_pelabel2.csv    kecocokan model dengan label pelabel kedua (manusia)
  data/bersih/judul_sentimen.csv       semua judul beserta sentimennya
"""
import argparse
import functools
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, cohen_kappa_score, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parents[1]
FOLDER_BERSIH = ROOT / "data" / "bersih"
FOLDER_TABEL = ROOT / "hasil" / "tabel"
FILE_KAMUS = ROOT / "data" / "kamus" / "kamus_sentimen.csv"

LABEL = ["positif", "netral", "negatif"]
SIAP_PAKAI = "IndoRoBERTa siap pakai"
MODEL = ["Naive Bayes", "SVM", "Kamus", SIAP_PAKAI]
PATOKAN = "Selalu kelas terbanyak"     # model yang berguna harus lebih baik daripada ini
BAGIAN_UJI = 150 / 400                 # 250 pengembangan dan 150 uji jika ke-400 judul terpakai
BATAS_F1 = 0.60                        # batas kerja proyek ini, bukan standar baku
MIN_PER_KELAS = 4                      # di bawah ini, satu kelas tidak bisa dibagi ke pengembangan dan uji
SEDIKIT = 20
LABEL_TAMBAHAN = "label_tambahan_ai.xlsx"

# Model siap pakai: https://huggingface.co/w11wo/indonesian-roberta-base-sentiment-classifier (lisensi MIT).
# Revisinya dipatok supaya hasilnya tetap sama walaupun pembuatnya memperbarui model.
MODEL_SIAP_PAKAI = "w11wo/indonesian-roberta-base-sentiment-classifier"
REVISI_SIAP_PAKAI = "ac452dcb0f4966130bba44f4ee0013bb5d52c282"
FILE_SIAP_PAKAI = ["config.json", "model.safetensors", "tokenizer.json", "tokenizer_config.json",
                   "special_tokens_map.json", "vocab.json", "merges.txt"]
PETA_SIAP_PAKAI = {"positive": "positif", "neutral": "netral", "negative": "negatif"}


class Berhenti(Exception):
    """Keadaan yang harus dibereskan Ilham dulu. Pesannya dicetak tanpa rincian error Python."""


def baca_csv(file, **pilihan):
    return pd.read_csv(file, encoding="utf-8-sig", **pilihan)


def tulis_csv(df, file):
    file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(file, index=False, encoding="utf-8-sig")


# ---------- Label manual ----------

def baca_lembar(nama):
    df = pd.read_excel(FOLDER_BERSIH / nama, dtype=str, keep_default_na=False)
    df["label"] = df["label"].str.strip().str.lower()
    kosong = df.loc[df["label"] == "", "no"].tolist()
    if kosong:
        raise Berhenti(f"{nama}: {len(kosong)} judul belum dilabeli, mulai dari nomor {', '.join(kosong[:10])}.")
    asing = sorted(set(df["label"]) - {*LABEL, "buang"})
    if asing:
        raise Berhenti(f"{nama}: ada label yang tidak dikenal: {', '.join(asing)}.")
    if df["no"].duplicated().any():
        raise Berhenti(f"{nama}: ada nomor ganda.")
    return df


def baca_label():
    """Label Ilham yang sudah dipasangkan dengan ID beritanya."""
    df = baca_lembar("label_ilham.xlsx")
    kunci = baca_csv(FOLDER_BERSIH / "kunci_label.csv", dtype=str)[["no", "id_berita"]]
    judul = baca_csv(FOLDER_BERSIH / "judul_bersih.csv", dtype=str)[["id_berita", "judul"]]
    cocok = df.merge(kunci, on="no", how="left").merge(judul, on="id_berita", how="left", suffixes=("", "_asli"))
    # Jika kolom judul di Excel pernah diurutkan sendiri, label bisa menempel ke judul yang salah
    beda = cocok.loc[cocok["judul"] != cocok["judul_asli"], "no"].tolist()
    if beda:
        raise Berhenti(f"label_ilham.xlsx: {len(beda)} judul tidak cocok dengan kunci_label.csv, mulai dari nomor {', '.join(beda[:10])}.")
    return cocok.drop(columns="judul_asli")


def tafsir_kappa(nilai):
    """Sebutan menurut Landis dan Koch (1977)."""
    if pd.isna(nilai):
        return "tidak bisa dihitung karena semua label sama"
    for batas, sebutan in [(0.80, "hampir sempurna"), (0.60, "kuat"), (0.40, "sedang"), (0.20, "cukup"), (0, "lemah")]:
        if nilai > batas:
            return sebutan
    return "tidak lebih baik dari kebetulan"


def hitung_kappa():
    a = baca_lembar("label_ilham.xlsx")
    sampel_400 = set(a["no"])
    # Pelabel kedua mengerjakan sebagian judul di luar 400 sampel. Label AI untuk judul itu ada di file tambahan
    # dan hanya dipakai untuk kappa. Pemilihan model tetap memakai label_ilham.xlsx saja (lihat baca_label).
    if (FOLDER_BERSIH / LABEL_TAMBAHAN).exists():
        a = pd.concat([a, baca_lembar(LABEL_TAMBAHAN)], ignore_index=True)
        if a["no"].duplicated().any():
            raise Berhenti(f"{LABEL_TAMBAHAN}: ada nomor yang sudah dipakai di label_ilham.xlsx.")
    b = baca_lembar("label_pelabel2.xlsx")
    dua = b.merge(a, on="no", how="left", suffixes=("_2", "_1"))
    if (dua["judul_1"] != dua["judul_2"]).any():
        raise Berhenti("label_pelabel2.xlsx: ada judul yang tidak sama dengan judul bernomor sama di lembar label AI.")
    baris = []
    tanpa_buang = dua[(dua["label_1"] != "buang") & (dua["label_2"] != "buang")]
    cakupan_kappa = [("semua judul, 4 label", dua), ("tanpa judul yang dibuang, 3 label", tanpa_buang)]
    di_sampel = dua[dua["no"].isin(sampel_400)]
    if len(di_sampel) < len(dua):      # pembanding: hanya label yang benar-benar dipakai untuk memilih model
        cakupan_kappa.append(("hanya judul dari sampel 400, 4 label", di_sampel))
    for cakupan, df in cakupan_kappa:
        sama = (df["label_1"] == df["label_2"]).sum()
        # Jika hanya ada satu label, kesepakatan karena kebetulan sudah 100%, jadi kappa tidak punya arti
        satu_label = len({*df["label_1"], *df["label_2"]}) < 2
        kappa = float("nan") if satu_label else cohen_kappa_score(df["label_1"], df["label_2"])
        baris.append({"cakupan": cakupan, "jumlah_judul": len(df), "jumlah_sama": sama,
                      "kesepakatan_persen": sama / len(df) * 100 if len(df) else float("nan"),
                      "kappa": kappa, "tafsir": tafsir_kappa(kappa)})
    tabel = pd.DataFrame(baris)
    tulis_csv(tabel, FOLDER_TABEL / "kappa.csv")
    print(tabel.round(3).to_string(index=False))


# ---------- Model kamus ----------

def pecah_kata(teks):
    """Kata dan emoji saja. Tanda baca dilewati."""
    potongan = re.findall(r"\w+|[^\w\s]", teks.lower())
    return [p for p in potongan if p[0].isalnum() or unicodedata.category(p[0]) == "So"]


def muat_kamus():
    df = baca_csv(FILE_KAMUS, keep_default_na=False)
    return {tuple(pecah_kata(i)): (k, b) for i, k, b in zip(df["istilah"], df["kelas"], df["bobot"])}


def nilai_kamus(judul, kamus):
    """Cara hitung di PANDUAN_LABEL.md."""
    kata = pecah_kata(judul)
    terpanjang = max(map(len, kamus))
    skor, ambigu, negasi, i = 0, False, None, 0
    while i < len(kata):
        # Istilah terpanjang dicoba dulu, supaya "ga becus" tidak terbaca sebagai "ga" saja
        for n in range(min(terpanjang, len(kata) - i), 0, -1):
            if tuple(kata[i:i + n]) in kamus:
                break
        else:
            i += 1
            continue
        kelas, bobot = kamus[tuple(kata[i:i + n])]
        if kelas == "negasi":
            negasi = i
        elif kelas == "ambigu":
            ambigu = True
        elif negasi is not None and i - negasi <= 2:
            skor -= bobot
        else:
            skor += bobot
        i += n
    return {"label": "positif" if skor > 0 else "negatif" if skor < 0 else "netral", "ambigu": ambigu}


# ---------- Model yang belajar dari label ----------

def rapikan(judul):
    """Angka disamarkan, karena level kurs menunjukkan waktu. Kata "tidak" tetap ada, karena membalik makna."""
    return re.sub(r"(?:rp\.?\s*)?\d[\d.,]*", " angka ", judul.lower())


# ---------- Model siap pakai ----------

def unduh_siap_pakai():
    from huggingface_hub import snapshot_download
    folder = snapshot_download(MODEL_SIAP_PAKAI, revision=REVISI_SIAP_PAKAI, allow_patterns=FILE_SIAP_PAKAI)
    print(f"Model tersimpan di {folder}")


@functools.cache
def muat_siap_pakai():
    """Dimuat sekali saja, karena memuat model butuh beberapa detik. Hanya dari komputer ini, tanpa internet."""
    from transformers import AutoModelForSequenceClassification, AutoTokenizer   # berat, jadi baru dimuat saat dipakai
    pengaturan = {"revision": REVISI_SIAP_PAKAI, "local_files_only": True}
    tokenizer = AutoTokenizer.from_pretrained(MODEL_SIAP_PAKAI, **pengaturan)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_SIAP_PAKAI, use_safetensors=True, **pengaturan)
    return tokenizer, model.eval()


def label_asli_siap_pakai(judul):
    """Label bahasa Inggris dari model: judul dipecah menjadi token, model memberi skor tiap label, lalu diambil yang terbesar."""
    import torch
    tokenizer, model = muat_siap_pakai()
    judul, hasil = list(judul), []
    for awal in range(0, len(judul), 32):
        token = tokenizer(judul[awal:awal + 32], padding=True, truncation=True, return_tensors="pt")
        with torch.no_grad():
            nomor = model(**token).logits.argmax(dim=1).tolist()
        hasil += [model.config.id2label[n] for n in nomor]
    return hasil


def tebak(nama, latih, judul):
    """Melatih model dengan data `latih`, lalu menebak sentimen `judul`. Kamus dan model siap pakai tidak dilatih."""
    if nama == "Kamus":
        kamus = muat_kamus()
        return [nilai_kamus(j, kamus)["label"] for j in judul]
    if nama == SIAP_PAKAI:
        # Judul tidak disamarkan angkanya, karena model ini tidak belajar dari data kita
        try:
            asli = label_asli_siap_pakai(judul)
        except OSError:
            raise Berhenti("model siap pakai belum diunduh. Jalankan --unduh-model dulu.") from None
        asing = sorted(set(asli) - set(PETA_SIAP_PAKAI))
        if asing:
            raise Berhenti(f"model siap pakai memberi label yang tidak dikenal: {', '.join(asing)}.")
        return [PETA_SIAP_PAKAI[a] for a in asli]
    penebak = {"Naive Bayes": MultinomialNB(),
               # "balanced" memberi bobot lebih besar ke kelas yang judulnya sedikit
               "SVM": LinearSVC(class_weight="balanced", max_iter=10_000, random_state=42),
               PATOKAN: DummyClassifier(strategy="most_frequent")}[nama]
    # TF-IDF ikut dilatih di sini, jadi kosakata data yang ditebak tidak bocor ke model
    model = make_pipeline(TfidfVectorizer(preprocessor=rapikan, ngram_range=(1, 2)), penebak)
    return list(model.fit(latih["judul"], latih["label"]).predict(judul))


def nilai_model(asli, tebakan):
    f1 = f1_score(asli, tebakan, labels=LABEL, average=None, zero_division=0)
    return {"akurasi": accuracy_score(asli, tebakan), "macro_f1": f1.mean(),
            **{f"f1_{nama}": nilai for nama, nilai in zip(LABEL, f1)}}


def bagi_data(label):
    """250 pengembangan dan 150 uji, dengan perbandingan label yang sama di keduanya."""
    file = FOLDER_BERSIH / "pembagian_label.csv"
    if file.exists():
        # Pembagian lama dipertahankan. Jika dibagi ulang, judul uji bisa pindah ke data pengembangan
        lama = baca_csv(file, dtype=str).set_index("no")["bagian"]
        return label.assign(bagian=label["no"].map(lama).fillna("pengembangan"))
    _, uji = train_test_split(label["no"], test_size=round(len(label) * BAGIAN_UJI), stratify=label["label"], random_state=42)
    return label.assign(bagian=label["no"].isin(uji).map({True: "uji", False: "pengembangan"}))


def pastikan_belum_diuji():
    if (FOLDER_TABEL / "model_uji.csv").exists():
        raise Berhenti("data uji sudah dipakai (hasil/tabel/model_uji.csv sudah ada). Data uji hanya boleh dipakai sekali.")


def bandingkan():
    pastikan_belum_diuji()
    semua = baca_label()
    label = semua[semua["label"] != "buang"]
    jumlah = label["label"].value_counts().reindex(LABEL, fill_value=0)
    print(f"{len(semua)} judul dilabeli. {len(semua) - len(label)} judul berlabel buang dikeluarkan, {len(label)} dipakai.")
    for nama, n in jumlah.items():
        if n < MIN_PER_KELAS:
            raise Berhenti(f"kelas {nama} hanya {n} judul. Minimal {MIN_PER_KELAS} supaya bisa dibagi. Diskusikan dulu cara menanganinya.")
        if n < SEDIKIT:
            print(f"Perhatian: {nama} hanya {n} judul, jadi F1 kelas ini mudah berubah dan tidak bisa diandalkan.")

    label = bagi_data(label)
    latih = label[label["bagian"] == "pengembangan"].reset_index(drop=True)
    terkecil = latih["label"].value_counts().reindex(LABEL, fill_value=0).min()
    if terkecil < 2:
        raise Berhenti("ada kelas dengan kurang dari 2 judul di data pengembangan, jadi model tidak bisa dibandingkan.")
    # Cross-validation: data pengembangan dibagi 5, dan setiap bagian ditebak oleh model yang belum pernah melihatnya
    lipatan = list(StratifiedKFold(min(5, terkecil), shuffle=True, random_state=42).split(latih, latih["label"]))
    baris = []
    for nama in [*MODEL, PATOKAN]:
        tebakan = pd.Series(index=latih.index, dtype=object)
        for belajar, tes in lipatan:
            tebakan.iloc[tes] = tebak(nama, latih.iloc[belajar], latih["judul"].iloc[tes])
        baris.append({"model": nama, "jumlah_judul": len(latih), **nilai_model(latih["label"], tebakan)})
    tabel = pd.DataFrame(baris)
    terpilih = tabel.loc[tabel["model"].isin(MODEL), "macro_f1"].idxmax()
    tabel["peran"] = ["terpilih" if i == terpilih else "patokan" if m == PATOKAN else "pembanding" for i, m in tabel["model"].items()]

    ringkas = pd.DataFrame({"label": [*LABEL, "buang"]})
    for nama, df in [("jumlah", semua), ("pengembangan", latih), ("uji", label[label["bagian"] == "uji"]),
                     ("ragu", semua[semua["ragu"].str.strip().str.lower() == "ya"])]:
        ringkas[nama] = ringkas["label"].map(df["label"].value_counts()).fillna(0).astype(int)
    tulis_csv(ringkas, FOLDER_TABEL / "label_manual.csv")
    tulis_csv(label[["no", "id_berita", "judul", "label", "bagian"]], FOLDER_BERSIH / "pembagian_label.csv")
    tulis_csv(tabel, FOLDER_TABEL / "model_pengembangan.csv")
    print(f"\n{ringkas.to_string(index=False)}\n\n{tabel.round(3).to_string(index=False)}")
    kamus = muat_kamus()
    print(f"\n{sum(nilai_kamus(j, kamus)['ambigu'] for j in latih['judul'])} judul pengembangan memuat istilah ambigu menurut kamus.")
    print(f"Model terpilih: {tabel.loc[terpilih, 'model']}. Data uji belum dipakai.")


def model_terpilih():
    file = FOLDER_TABEL / "model_pengembangan.csv"
    if not file.exists():
        raise Berhenti("model belum dipilih. Jalankan --bandingkan dulu.")
    tabel = baca_csv(file)
    return tabel.loc[tabel["peran"] == "terpilih", "model"].iloc[0]


def uji():
    pastikan_belum_diuji()
    nama = model_terpilih()
    bagian = baca_csv(FOLDER_BERSIH / "pembagian_label.csv", dtype=str)
    kini = baca_label().query("label != 'buang'")
    if dict(zip(kini["no"], kini["label"])) != dict(zip(bagian["no"], bagian["label"])):
        raise Berhenti("label berubah sejak model dipilih. Jalankan --bandingkan lagi, baru --uji.")
    latih, tes = (bagian[bagian["bagian"] == b] for b in ("pengembangan", "uji"))
    tebakan = tebak(nama, latih, tes["judul"])
    nilai = nilai_model(tes["label"], tebakan)
    lolos = nilai["macro_f1"] >= BATAS_F1
    matriks = pd.DataFrame(confusion_matrix(tes["label"], tebakan, labels=LABEL), columns=LABEL)
    matriks.insert(0, "label_manual", LABEL)
    tabel = pd.DataFrame({"model": nama, "jumlah_judul_pengembangan": len(latih), "jumlah_judul_uji": len(tes), **nilai,
                          "memenuhi_batas_0.60": "ya" if lolos else "tidak"}.items(), columns=["ukuran", "nilai"])
    tulis_csv(matriks, FOLDER_TABEL / "confusion_matrix.csv")
    tulis_csv(tabel, FOLDER_TABEL / "model_uji.csv")
    print(f"{tabel.to_string(index=False)}\n\nBaris: label manual, kolom: tebakan model\n{matriks.to_string(index=False)}")
    if not lolos:
        print("\nMacro-F1 di bawah 0,60. Berhenti di sini dan diskusikan dulu. Model ini belum boleh dipakai.")


def baca_hasil_uji():
    file = FOLDER_TABEL / "model_uji.csv"
    if not file.exists():
        raise Berhenti("model belum diuji. Jalankan --uji dulu.")
    return baca_csv(file, dtype=str).set_index("ukuran")["nilai"]


def cek_pelabel2():
    """Label acuan model dibuat AI. Di sini tebakan model dicocokkan dengan label manusia, hanya sebagai pemeriksaan:
    hasilnya dilaporkan dan tidak dipakai untuk memilih atau mengubah model."""
    nama = baca_hasil_uji()["model"]
    bagian = baca_csv(FOLDER_BERSIH / "pembagian_label.csv", dtype=str)
    latih = bagian[bagian["bagian"] == "pengembangan"]
    manusia = baca_lembar("label_pelabel2.xlsx")
    # Judul pengembangan dikeluarkan, karena model (termasuk istilah kamus) disusun dari judul itu
    manusia = manusia[~manusia["no"].isin(latih["no"]) & (manusia["label"] != "buang")]
    tebakan = tebak(nama, latih, manusia["judul"])
    kappa = cohen_kappa_score(manusia["label"], tebakan)
    tabel = pd.DataFrame({"model": nama, "jumlah_judul": len(manusia), "jumlah_sama": int((manusia["label"] == tebakan).sum()),
                          **nilai_model(manusia["label"], tebakan), "kappa": kappa, "tafsir": tafsir_kappa(kappa)}.items(),
                         columns=["ukuran", "nilai"])
    tulis_csv(tabel, FOLDER_TABEL / "model_vs_pelabel2.csv")
    print(tabel.to_string(index=False))


def labeli():
    hasil = baca_hasil_uji()
    if hasil["memenuhi_batas_0.60"] != "ya":
        raise Berhenti("macro-F1 data uji di bawah 0,60, jadi model ini belum boleh dipakai.")
    # Model dilatih dengan data yang sama seperti saat diuji, supaya kinerja yang dilaporkan memang milik model ini.
    # Judul yang sudah dilabeli manual juga memakai tebakan model, supaya semua judul diukur dengan cara yang sama.
    bagian = baca_csv(FOLDER_BERSIH / "pembagian_label.csv", dtype=str)
    semua = baca_csv(FOLDER_BERSIH / "judul_bersih.csv", dtype={"id_berita": str})
    manual = baca_label()
    buang = manual.loc[manual["label"] == "buang", "id_berita"]
    judul = semua[~semua["id_berita"].isin(buang)].copy()
    judul["sentimen"] = tebak(hasil["model"], bagian[bagian["bagian"] == "pengembangan"], judul["judul"])
    tulis_csv(judul, FOLDER_BERSIH / "judul_sentimen.csv")
    print(f"{len(semua)} judul, {len(buang)} dikeluarkan karena berlabel buang, {len(judul)} dilabeli oleh {hasil['model']}.")
    print(judul["sentimen"].value_counts().reindex(LABEL, fill_value=0).to_string())
    sisa = len(semua) - len(manual)
    if len(buang) and sisa:
        print(f"Dari {len(manual)} judul yang dibaca, {len(buang) / len(manual):.1%} di luar topik. Jadi di antara {sisa} judul lain "
              f"yang tidak dibaca, mungkin masih ada sekitar {round(sisa * len(buang) / len(manual))} judul di luar topik.")


def main(argumen=None):
    perintah = {"unduh-model": unduh_siap_pakai, "kappa": hitung_kappa, "bandingkan": bandingkan, "uji": uji,
                "cek-pelabel2": cek_pelabel2, "labeli": labeli}
    parser = argparse.ArgumentParser(description="Tahap 5: sentimen. Urutannya --kappa, --bandingkan, --uji, --cek-pelabel2, --labeli.")
    pilihan = parser.add_mutually_exclusive_group(required=True)
    for nama in perintah:
        pilihan.add_argument(f"--{nama}", action="store_const", const=nama, dest="dipilih")
    dipilih = parser.parse_args(argumen).dipilih
    try:
        perintah[dipilih]()
    except Berhenti as pesan:
        print(f"Berhenti: {pesan}")
        return 1
    except FileNotFoundError as e:
        print(f"Berhenti: {Path(e.filename).name} belum ada.")
        return 1
    except PermissionError as e:
        print(f"Berhenti: {Path(e.filename).name} sedang dibuka di program lain. Tutup dulu, lalu ulangi.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
