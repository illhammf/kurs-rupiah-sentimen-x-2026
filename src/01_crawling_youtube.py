"""Usulan sumber baru: komentar YouTube lewat YouTube Data API v3 (menunggu izin dosen).

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\01_crawling_youtube.py --cek      lihat rencana saja, tanpa internet
  .\\.venv\\Scripts\\python.exe src\\01_crawling_youtube.py --minggu 2026-01-12    satu minggu, mulai Senin
  .\\.venv\\Scripts\\python.exe src\\01_crawling_youtube.py --ringkas  ringkas hasil uji coba

Alur untuk setiap minggu:
  cari video -> baca komentarnya -> simpan yang TANGGAL KOMENTARNYA di minggu itu
  -> ambil acak maksimal 30 per video dan 100 per minggu -> catat log
"""
import argparse
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode

import pandas as pd
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
FOLDER_MENTAH = ROOT / "data" / "mentah"
FOLDER_TABEL = ROOT / "hasil" / "tabel"
ALAMAT_API = "https://www.googleapis.com/youtube/v3/"

KATA_KUNCI = "rupiah dolar"      # netral, dan harus sama untuk semua minggu
WIB = timezone(timedelta(hours=7))
MINGGU_UJI = [date(2026, 1, 12), date(2026, 6, 1), date(2026, 9, 7)]   # tanggal Senin
MINGGU_PERTAMA, MINGGU_TERAKHIR = date(2026, 1, 5), date(2026, 12, 14)
NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]

MAKS_PER_VIDEO = 30              # supaya satu video ramai tidak menguasai satu minggu
MAKS_PER_MINGGU = 100
# Video dari 7 hari sebelumnya ikut dicari, karena masih dikomentari pada minggu ini.
# Tanpa itu, hari Senin hanya berisi komentar dari video yang baru terbit hari itu.
HARI_MUNDUR = 7
MAKS_VIDEO = 25                  # per minggu
MAKS_HALAMAN = 30                # per video, 100 komentar per halaman, 1 unit kuota per halaman
MAKS_MINGGU = 10                 # per sesi: paling banyak 10 x 25 x 30 = 7.500 dari 10.000 unit per hari

ALASAN_LEWATI = {"commentsDisabled", "videoNotFound"}            # masalah satu video saja
ALASAN_KUOTA = {"quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded"}


class GalatApi(Exception):
    def __init__(self, kode, alasan, pesan):
        super().__init__(f"HTTP {kode} ({alasan}): {pesan}")
        self.alasan = alasan


def awal_hari(tanggal):
    return datetime(tanggal.year, tanggal.month, tanggal.day, tzinfo=WIB)


def minggu_dari(waktu_api):
    """Tanggal Senin dari minggu tempat komentar ditulis, menurut jam WIB."""
    # API memakai UTC. Komentar Minggu pukul 17.00 UTC sudah masuk Senin di Indonesia.
    tanggal = datetime.fromisoformat(waktu_api).astimezone(WIB).date()
    return tanggal - timedelta(days=tanggal.weekday())


def sensor(teks, key):
    return teks.replace(key, "<key disensor>") if key else teks


def baca_csv(path):
    # Semua kolom dibaca sebagai teks supaya ID tidak berubah menjadi angka
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def file_minggu(senin):
    return FOLDER_MENTAH / f"youtube_minggu_{senin}.csv"


def baca_key():
    """Ambil key dari .env. Jika bermasalah, tampilkan pesan tanpa isinya dan kembalikan None."""
    key = (dotenv_values(ROOT / ".env", encoding="utf-8-sig").get("YOUTUBE_API_KEY") or "").strip()
    if not key:
        print("Berhenti: YOUTUBE_API_KEY di file .env masih kosong. Isi langsung di file .env, lalu simpan.")
        return None
    if not re.fullmatch(r"[A-Za-z0-9_-]+", key):
        print("Berhenti: format YOUTUBE_API_KEY tidak wajar. Isinya seharusnya hanya huruf, angka, - dan _.")
        return None
    return key


def panggil_api(metode, key, **parameter):
    """Satu permintaan ke YouTube. Key dikirim lewat header supaya tidak pernah ada di alamat URL."""
    permintaan = urllib.request.Request(f"{ALAMAT_API}{metode}?{urlencode(parameter)}",
                                        headers={"X-Goog-Api-Key": key})
    try:
        with urllib.request.urlopen(permintaan, timeout=30) as jawaban:
            return json.load(jawaban)
    except urllib.error.HTTPError as galat:
        try:
            isi = json.load(galat)["error"]
            alasan, pesan = isi["errors"][0]["reason"], isi["message"]
        except (ValueError, KeyError, IndexError, TypeError):   # jawaban galat bukan JSON yang dikenal
            alasan, pesan = "tidak diketahui", ""
        raise GalatApi(galat.code, alasan, pesan) from None


def cari_video(senin, key):
    jawaban = panggil_api(
        "search", key, part="snippet", q=KATA_KUNCI, type="video", order="relevance",
        relevanceLanguage="id", regionCode="ID", maxResults=MAKS_VIDEO,
        publishedAfter=awal_hari(senin - timedelta(days=HARI_MUNDUR)).isoformat(),
        publishedBefore=awal_hari(senin + timedelta(days=7)).isoformat(),
    )
    return {video["id"]["videoId"]: video["snippet"] for video in jawaban.get("items", [])}


def buat_baris(id_video, video, utas, senin):
    """Satu komentar menjadi satu baris CSV. Nama penulis sengaja tidak disimpan."""
    komentar = utas["snippet"]["topLevelComment"]
    isi = komentar["snippet"]
    penulis = isi.get("authorChannelId", {}).get("value", "")
    return {
        "id_komentar": komentar["id"], "minggu": str(senin),
        "waktu_wib": datetime.fromisoformat(isi["publishedAt"]).astimezone(WIB).strftime("%Y-%m-%d %H:%M:%S"),
        "published_at": isi["publishedAt"],
        "updated_at": isi["updatedAt"],   # berbeda dari published_at jika komentarnya pernah diedit
        "teks": isi["textDisplay"], "jumlah_suka": isi.get("likeCount", 0),
        "jumlah_balasan": utas["snippet"].get("totalReplyCount", 0),
        # Kode samaran: penulis yang sama tetap dikenali saat mencari spam, tanpa menyimpan identitasnya
        "penulis": hashlib.sha256(penulis.encode()).hexdigest()[:12] if penulis else "",
        "pemilik_channel": "ya" if penulis and penulis == video["channelId"] else "",
        "id_video": id_video,
        "judul_video": html.unescape(video["title"]),   # API mengirim judul dengan tanda seperti &amp;
        "nama_channel": html.unescape(video["channelTitle"]), "video_terbit": video["publishedAt"],
    }


def ambil_komentar(id_video, video, senin, key, catatan):
    """Semua komentar utama satu video yang ditulis pada minggu itu. Balasan komentar tidak diambil."""
    hasil, halaman = [], {}
    for _ in range(MAKS_HALAMAN):
        catatan["unit_kuota"] += 1
        # API tidak bisa menyaring tanggal komentar, jadi dibaca dari yang terbaru lalu disaring di sini
        jawaban = panggil_api("commentThreads", key, part="snippet", videoId=id_video, order="time",
                              textFormat="plainText", maxResults=100, **halaman)
        utas = jawaban.get("items", [])
        minggu = [minggu_dari(u["snippet"]["topLevelComment"]["snippet"]["publishedAt"]) for u in utas]
        hasil += [buat_baris(id_video, video, u, senin) for u, m in zip(utas, minggu) if m == senin]
        # Jika yang terbaru di halaman ini pun sudah lebih lama, halaman berikutnya pasti juga
        if "nextPageToken" not in jawaban or (minggu and max(minggu) < senin):
            return hasil
        halaman = {"pageToken": jawaban["nextPageToken"]}
    catatan["video_terpotong"] += 1   # komentar minggu itu mungkin belum semuanya terbaca
    return hasil


def pilih_sampel(baris):
    """Ambil acak, bukan yang terbaru, supaya komentar tidak menumpuk di akhir minggu."""
    df = pd.DataFrame(baris).drop_duplicates("id_komentar").sort_values("id_komentar")
    acak = df.sample(frac=1, random_state=42)
    return acak.groupby("id_video").head(MAKS_PER_VIDEO).head(MAKS_PER_MINGGU).sort_values("published_at")


def crawl_minggu(senin, key, catatan):
    """Ambil satu minggu. File baru ditulis jika semua video selesai dibaca tanpa galat."""
    baris = []
    video_ditemukan = cari_video(senin, key)
    catatan["video_ditemukan"] = len(video_ditemukan)
    for id_video, video in video_ditemukan.items():
        try:
            baris += ambil_komentar(id_video, video, senin, key, catatan)
        except GalatApi as galat:
            if galat.alasan not in ALASAN_LEWATI:
                raise
            catatan["video_dilewati"] += 1
    if not baris:
        return "kosong"
    df = pilih_sampel(baris)
    catatan["komentar_di_minggu"] = len({b["id_komentar"] for b in baris})
    catatan["komentar_disimpan"], catatan["file"] = len(df), file_minggu(senin).name
    df.to_csv(file_minggu(senin), index=False, encoding="utf-8-sig")
    return "berhasil"


def catat_log(catatan):
    file_log = FOLDER_MENTAH / "log_crawling_youtube.csv"
    baru = not file_log.exists()
    pd.DataFrame([catatan]).to_csv(file_log, mode="a", index=False, header=baru, encoding="utf-8-sig" if baru else "utf-8")


def crawl_semua(daftar_minggu):
    """Jalankan satu batch. Hasil True jika semua minggu selesai. Galat tidak pernah dicoba ulang."""
    key = baca_key()
    if key is None:
        return False
    antrean = [senin for senin in daftar_minggu if not file_minggu(senin).exists()]
    print(f"{len(daftar_minggu) - len(antrean)} minggu dilewati karena sudah ada, {len(antrean)} akan diambil.")

    FOLDER_MENTAH.mkdir(parents=True, exist_ok=True)
    for senin in antrean:
        mulai, pesan = time.time(), ""
        catatan = {
            "waktu_jalan": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "minggu": str(senin),
            "kata_kunci": KATA_KUNCI, "status": "", "video_ditemukan": 0, "video_dilewati": 0,
            "video_terpotong": 0, "komentar_di_minggu": 0, "komentar_disimpan": 0,
            "unit_kuota": 0,     # tanpa pencarian video, karena jatahnya terpisah (100 per hari)
            "file": "", "durasi_detik": 0,
        }
        try:
            catatan["status"] = crawl_minggu(senin, key, catatan)
        except Exception as galat:
            catatan["status"] = "kuota_habis" if getattr(galat, "alasan", "") in ALASAN_KUOTA else "gagal"
            pesan = sensor(f"{type(galat).__name__}: {galat}", key)
        catatan["durasi_detik"] = round(time.time() - mulai, 1)
        catat_log(catatan)
        print(f"{senin}: {catatan['status']}, {catatan['komentar_disimpan']} komentar "
              f"dari {catatan['video_ditemukan']} video, {catatan['unit_kuota']} unit kuota")
        if pesan:
            print(f"Batch diakhiri, tidak dicoba ulang. Pesan: {pesan}")
            return False
    return True


def tulis_ringkasan():
    baris = []
    for senin in MINGGU_UJI:
        if not file_minggu(senin).exists():
            continue
        df = baca_csv(file_minggu(senin))
        waktu = pd.to_datetime(df["waktu_wib"])
        per_hari = waktu.dt.day_of_week.value_counts()
        baris.append({
            "minggu": str(senin), "komentar": len(df), "video": df["id_video"].nunique(),
            "channel": df["nama_channel"].nunique(), "penulis": df["penulis"].nunique(),
            "persen_video_terbanyak": round(df["id_video"].value_counts(normalize=True).max() * 100, 1),
            "pernah_diedit": int((df["published_at"] != df["updated_at"]).sum()),
            "paling_awal_wib": str(waktu.min()), "paling_akhir_wib": str(waktu.max()),
            **{nama: int(per_hari.get(i, 0)) for i, nama in enumerate(NAMA_HARI)},
        })
    if not baris:
        print("BELUM ADA hasil uji coba YouTube di data/mentah/.")
        return False
    FOLDER_TABEL.mkdir(parents=True, exist_ok=True)
    tabel = pd.DataFrame(baris)
    tabel.to_csv(FOLDER_TABEL / "uji_coba_youtube.csv", index=False, encoding="utf-8-sig")
    print(tabel.T.to_string(header=False))
    return True


def main(argumen=None):
    parser = argparse.ArgumentParser(description="Mengambil komentar YouTube tentang kurs rupiah.")
    parser.add_argument("--minggu", nargs="+", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="ambil minggu ini, isi dengan tanggal Senin")
    parser.add_argument("--cek", action="store_true", help="tampilkan rencana tanpa membuka internet")
    parser.add_argument("--ringkas", action="store_true", help="ringkas hasil uji coba")
    pilihan = parser.parse_args(argumen)

    if pilihan.ringkas:
        return 0 if tulis_ringkasan() else 1
    daftar = pilihan.minggu or []
    if any(t.weekday() != 0 or not MINGGU_PERTAMA <= t <= MINGGU_TERAKHIR for t in daftar):
        parser.error(f"--minggu harus diisi tanggal Senin antara {MINGGU_PERTAMA} dan {MINGGU_TERAKHIR}")
    if len(daftar) > MAKS_MINGGU:
        parser.error(f"maksimal {MAKS_MINGGU} minggu per sesi, supaya kuota harian tidak habis")
    if pilihan.cek:
        for senin in daftar or MINGGU_UJI:
            print(f"{senin} sampai {senin + timedelta(days=6)}  {'sudah ada' if file_minggu(senin).exists() else 'akan diambil'}  "
                  f"video terbit sejak {senin - timedelta(days=HARI_MUNDUR)}")
        print(f'Kata kunci "{KATA_KUNCI}", maksimal {MAKS_PER_VIDEO} komentar per video dan {MAKS_PER_MINGGU} per minggu.')
        print("Hanya pengecekan. YouTube tidak dihubungi.")
        return 0
    if not daftar:
        # Minggu harus disebut, supaya pengambilan data tidak berjalan karena salah ketik
        parser.error("sebutkan --minggu, atau pakai --cek / --ringkas")
    if any(awal_hari(t + timedelta(days=7)) > datetime.now(WIB) for t in daftar):
        # File yang sudah ada tidak pernah ditimpa, jadi minggu berjalan akan tersimpan setengah jadi
        parser.error("minggu itu belum selesai")
    return 0 if crawl_semua(daftar) else 1


if __name__ == "__main__":
    sys.exit(main())
