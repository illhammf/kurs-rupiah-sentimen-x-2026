"""Tahap 1 dan 3: mengambil tweet tentang kurs rupiah memakai Tweet Harvest.

Cara pakai (PowerShell, dari folder proyek):
  .\\.venv\\Scripts\\python.exe src\\01_crawling.py --cek        lihat query saja, X tidak dibuka
  .\\.venv\\Scripts\\python.exe src\\01_crawling.py --minggu 2026-01-12     satu minggu, mulai Senin
  .\\.venv\\Scripts\\python.exe src\\01_crawling.py --tanggal 2026-01-14    satu hari
  .\\.venv\\Scripts\\python.exe src\\01_crawling.py --ringkas    ringkas hasil uji coba

Alur untuk setiap minggu atau hari:
  susun query -> jalankan Tweet Harvest -> tentukan status -> pindahkan file -> catat log
"""
import argparse
import os
import random
import shutil
import subprocess
import sys
import threading
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import psutil
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
FOLDER_MENTAH = ROOT / "data" / "mentah"
FOLDER_BERSIH = ROOT / "data" / "bersih"
FOLDER_TABEL = ROOT / "hasil" / "tabel"
PENYESUAIAN_HARVEST = Path(__file__).resolve().with_name("sesuaikan_tweet_harvest.js")
PENYIMPAN_SCREENSHOT = Path(__file__).resolve().with_name("simpan_screenshot.js")

# Harus sama untuk semua tanggal. "-filter:links" mengurangi akun media, karena tweet berita
# sering memuat tautan. Tweet pengguna yang bertautan ikut hilang, tetapi tweet bergambar tetap muncul.
KATA_KUNCI = "(rupiah OR kurs) (dolar OR dollar OR usd) -filter:links"
WIB = timezone(timedelta(hours=7))
MINGGU_UJI = [date(2026, 1, 12), date(2026, 9, 7)]   # tanggal Senin
LIMIT = {1: 40, 7: 100}          # jumlah tweet per pencarian: satu hari dan satu minggu
NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
VERSI_HARVEST = "2.7.1"          # dikunci supaya hasil bisa diulang
BATAS_DETIK = 300                # 5 menit per pencarian
MAKS_TANGGAL = 25                # per sesi

# Batch hanya lanjut pada status ini. Status lain (rate_limit, login_gagal,
# timeout, gagal) mengakhiri batch supaya akun tidak terus membebani X.
STATUS_AMAN = {"berhasil", "kosong", "pindah_top"}

# Perkiraan kasar dari username. Keputusan akhir tetap ditinjau manual.
POLA_MEDIA = r"news|berita|media|radio|tv|com$|_co|detik|kompas|tempo|cnn|cnbc|antara|tribun|kumparan|kontan|bisnis"


# Di semua fungsi berikut, "hari" adalah lama pencarian: 1 = satu hari, 7 = satu minggu

def rentang_waktu(tanggal, hari=1):
    """Dari 00.00 WIB sampai sebelum 00.00 WIB setelah hari terakhir."""
    awal = datetime(tanggal.year, tanggal.month, tanggal.day, tzinfo=WIB)
    return awal, awal + timedelta(days=hari)


def buat_nama(tanggal, hari=1):
    return f"minggu_{tanggal}" if hari == 7 else str(tanggal)


def buat_query(tanggal, hari=1):
    # Detik Unix dipakai karena since:/until: terbukti meloloskan tweet dari hari lain
    awal, akhir = rentang_waktu(tanggal, hari)
    return f"{KATA_KUNCI} since_time:{int(awal.timestamp())} until_time:{int(akhir.timestamp())}"


def saring_tanggal(df, tanggal, hari=1):
    """Buang tweet di luar rentang WIB yang diminta. File di data/mentah/ tetap utuh."""
    awal, akhir = rentang_waktu(tanggal, hari)
    waktu = pd.to_datetime(df["created_at"], utc=True)
    return df[(waktu >= awal) & (waktu < akhir)]


def sensor(teks, token):
    return teks.replace(token, "<token disensor>") if token else teks


def baca_csv(path):
    # Semua kolom dibaca sebagai teks karena ID 19 digit bisa berubah jika dibaca sebagai angka
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def tentukan_status(output, jumlah_baris, lewat_waktu):
    # Tweet Harvest sering berakhir "sukses" walaupun gagal, jadi isi pesannya yang diperiksa
    teks = output.lower()
    if "rate limit" in teks:
        return "rate_limit"
    if "invalid twitter auth token" in teks or "pencarian ditolak x: http 401" in teks:
        return "login_gagal"
    if lewat_waktu:
        return "timeout"
    pindah_tab = 'trying "top" tab' in teks
    if jumlah_baris > 0 and "done scrolling" in teks:
        # "Tab pencarian" ditulis simpan_screenshot.js dari permintaan yang benar-benar dikirim ke X
        return "pindah_top" if pindah_tab or "tab pencarian: top" in teks else "berhasil"
    # "Dijawab X tanpa tweet" ditulis sesuaikan_tweet_harvest.js jika X menjawab dengan benar.
    # Tanpa tanda itu, hasil kosong bisa berarti halaman macet atau diblokir, bukan hari yang sepi.
    if jumlah_baris == 0 and (pindah_tab or "dijawab x tanpa tweet" in teks):
        return "kosong"
    return "gagal"


def hentikan_proses(pid):
    """Hentikan satu proses beserta turunannya (node dan Chromium), bukan proses lain."""
    try:
        induk = psutil.Process(pid)
        daftar = [induk, *induk.children(recursive=True)]
    except psutil.NoSuchProcess:
        return
    for proses in daftar:   # induk dulu, supaya tidak sempat membuka proses baru
        try:
            proses.kill()
        except psutil.NoSuchProcess:
            pass
    psutil.wait_procs(daftar, timeout=10)


def jalankan_harvest(tanggal, token, hari=1):
    """Jalankan Tweet Harvest untuk satu pencarian. Hasil: (output, lewat_waktu)."""
    nama = buat_nama(tanggal, hari)
    perintah = [
        shutil.which("npx"),     # di Windows menemukan npx.cmd
        "-y", f"tweet-harvest@{VERSI_HARVEST}",
        "-o", f"tweet_{nama}", "-s", buat_query(tanggal, hari),
        "--tab", "LATEST", "-l", str(LIMIT[hari]), "--token", token,
    ]
    waktu = datetime.now().strftime("%Y%m%d-%H%M%S")
    env = {
        **os.environ,
        # Dua file kecil dimuat bersama Tweet Harvest tanpa mengubah kodenya: yang pertama
        # menyesuaikannya dengan situs X terbaru, yang kedua menyimpan screenshot dan respons.
        # Hasilnya masuk tweets-data/ (diabaikan git).
        "NODE_OPTIONS": " ".join([
            os.environ.get("NODE_OPTIONS", ""),
            *(f'--require "{file.as_posix()}"' for file in (PENYESUAIAN_HARVEST, PENYIMPAN_SCREENSHOT)),
        ]).strip(),
        "FILE_SCREENSHOT": str(ROOT / "tweets-data" / f"Error-{nama}_{waktu}.png"),
        "FILE_RESPONS": str(ROOT / "tweets-data" / f"Respons-{nama}_{waktu}.json"),
        "AWALAN_MENTAH": str(ROOT / "tweets-data" / f"Mentah-{nama}_{waktu}"),
        "FILE_HASIL": str(ROOT / "tweets-data" / f"tweet_{nama}.csv"),
        "WAKTU_SCREENSHOT_MS": str(max(BATAS_DETIK - 20, 1) * 1000),
    }
    proses = subprocess.Popen(
        perintah, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
    )
    lewat_waktu = threading.Event()

    def waktu_habis():
        lewat_waktu.set()
        hentikan_proses(proses.pid)

    pengatur_waktu = threading.Timer(BATAS_DETIK, waktu_habis)
    pengatur_waktu.start()
    output = ""
    try:
        for baris in proses.stdout:
            output += sensor(baris, token)
            if "rate limit" in baris.lower():
                break            # alat ini akan mencoba lagi tanpa batas jika dibiarkan
        else:
            proses.wait()
    finally:                     # juga berjalan saat pengguna menekan Ctrl+C
        pengatur_waktu.cancel()
        if proses.poll() is None:
            hentikan_proses(proses.pid)
        proses.stdout.close()
        proses.wait()
    return output, lewat_waktu.is_set()


def sudah_ada(tanggal, hari=1):
    return any((FOLDER_MENTAH / f"tweet_{buat_nama(tanggal, hari)}{akhiran}.csv").exists() for akhiran in ["", "_TOP"])


def catat_log(tanggal, hari, status, jumlah=0, nama_file="", durasi=0.0):
    file_log = FOLDER_MENTAH / "log_crawling.csv"
    baru = not file_log.exists()
    pd.DataFrame([{
        "waktu_jalan": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "tanggal": buat_nama(tanggal, hari),
        "query": buat_query(tanggal, hari), "limit": LIMIT[hari], "status": status,
        "tab": "TOP" if status == "pindah_top" else "LATEST",
        "jumlah_tweet": jumlah, "file": nama_file, "durasi_detik": round(durasi, 1),
    }]).to_csv(file_log, mode="a", index=False, header=baru, encoding="utf-8-sig" if baru else "utf-8")


def crawl_tanggal(tanggal, token, hari=1):
    """Ambil satu hari atau satu minggu, simpan hasilnya, dan catat log. Hasil: (status, jumlah, output)."""
    mulai = time.time()
    output, lewat_waktu = jalankan_harvest(tanggal, token, hari)

    nama = buat_nama(tanggal, hari)
    hasil = ROOT / "tweets-data" / f"tweet_{nama}.csv"
    # File sisa percobaan lama tidak boleh dihitung sebagai hasil percobaan ini
    file_baru = hasil.exists() and hasil.stat().st_mtime >= mulai - 1
    jumlah = len(baca_csv(hasil)) if file_baru else 0
    status = tentukan_status(output, jumlah, lewat_waktu)

    nama_file = ""
    if status in {"berhasil", "pindah_top"}:   # data setengah jadi tidak ikut dipindah
        nama_file = f"tweet_{nama}{'_TOP' if status == 'pindah_top' else ''}.csv"
        shutil.move(hasil, FOLDER_MENTAH / nama_file)
    catat_log(tanggal, hari, status, jumlah, nama_file, time.time() - mulai)
    return status, jumlah, output


def baca_token():
    """Ambil token dari .env. Jika bermasalah, tampilkan pesan dan kembalikan None."""
    token = (dotenv_values(ROOT / ".env", encoding="utf-8-sig").get("X_AUTH_TOKEN") or "").strip()
    if not token:
        print("Berhenti: X_AUTH_TOKEN di file .env masih kosong. Isi langsung di file .env, lalu simpan.")
        return None
    if not (token.isascii() and token.isalnum()):
        print("Berhenti: format X_AUTH_TOKEN tidak wajar. Isinya seharusnya hanya huruf dan angka.")
        return None
    return token


def crawl_semua(daftar_tanggal, hari=1):
    """Jalankan satu batch. Hasil True jika semua pencarian selesai dengan status aman."""
    token = baca_token()
    if token is None:
        return False
    if shutil.which("npx") is None:
        print("Berhenti: npx tidak ditemukan. Pasang Node.js, lalu buka ulang terminal.")
        return False

    antrean = [t for t in daftar_tanggal if not sudah_ada(t, hari)]
    print(f"{len(daftar_tanggal) - len(antrean)} {'minggu' if hari == 7 else 'tanggal'} dilewati karena sudah ada, {len(antrean)} akan diambil.")
    if len(antrean) > MAKS_TANGGAL:
        print(f"Berhenti: maksimal {MAKS_TANGGAL} tanggal per sesi.")
        return False

    FOLDER_MENTAH.mkdir(parents=True, exist_ok=True)
    for i, tanggal in enumerate(antrean):
        if i > 0:
            time.sleep(random.uniform(30, 60))   # jeda acak supaya tidak membebani X
        try:
            status, jumlah, output = crawl_tanggal(tanggal, token, hari)
        except Exception as galat:
            # Pesan error Python bisa memuat seluruh perintah, termasuk token
            status, jumlah, output = "gagal", 0, sensor(f"{type(galat).__name__}: {galat}", token)
            catat_log(tanggal, hari, status)
        print(f"{buat_nama(tanggal, hari)}: {status}, {jumlah} tweet")
        if status not in STATUS_AMAN:
            print(f"Batch diakhiri karena {status}. Pesan terakhir:\n{output[-800:]}")
            return False
    return True


def ringkas(df, tanggal, hari=1):
    """Ukuran untuk menilai apakah hasil satu pencarian layak dipakai."""
    # X bisa mengirim halaman yang sama berkali-kali, jadi yang dihitung tweet unik, bukan baris
    baris, df = len(df), df.drop_duplicates("id_str")
    mentah, df = len(df), saring_tanggal(df, tanggal, hari)
    awal = {
        "baris_file": baris,
        "tweet_mentah": mentah,
        "limit_tercapai": "ya" if mentah >= LIMIT[hari] else "tidak",
        "di_luar_tanggal": mentah - len(df),
        "jumlah_tweet": len(df),     # ukuran di bawahnya dihitung dari tweet yang tanggalnya sesuai
    }
    if df.empty:
        return awal
    waktu = pd.to_datetime(df["created_at"], utc=True).dt.tz_convert("Asia/Jakarta")
    per_hari = waktu.dt.day_of_week.value_counts()
    return {
        **awal,
        "bahasa_indonesia": int(df["lang"].isin(["in", "id"]).sum()),
        "paling_awal_wib": waktu.min().strftime("%Y-%m-%d %H:%M"),
        "paling_akhir_wib": waktu.max().strftime("%Y-%m-%d %H:%M"),
        "rentang_jam": round((waktu.max() - waktu.min()).total_seconds() / 3600, 1),
        # Teks berakhiran "…" kemungkinan terpotong oleh X
        "teks_terpotong": int(df["full_text"].str.strip().str.endswith("…").sum()),
        "persen_dugaan_media": round(df["username"].str.contains(POLA_MEDIA, case=False).mean() * 100, 1),
        # Sebaran per hari menunjukkan apakah satu minggu terwakili atau hanya ujungnya
        **({nama: int(per_hari.get(i, 0)) for i, nama in enumerate(NAMA_HARI)} if hari == 7 else {}),
    }


def tulis_ringkasan():
    baris, semua = [], []
    for tanggal in MINGGU_UJI:
        for akhiran, tab in [("", "LATEST"), ("_TOP", "TOP")]:
            file = FOLDER_MENTAH / f"tweet_{buat_nama(tanggal, 7)}{akhiran}.csv"
            if file.exists():
                df = baca_csv(file)
                baris.append({"tanggal": buat_nama(tanggal, 7), "tab": tab, **ringkas(df, tanggal, 7)})
                semua.append(saring_tanggal(df.drop_duplicates("id_str"), tanggal, 7))
    if not baris:
        print("BELUM ADA hasil uji coba di data/mentah/.")
        return False

    FOLDER_TABEL.mkdir(parents=True, exist_ok=True)
    FOLDER_BERSIH.mkdir(parents=True, exist_ok=True)
    tabel = pd.DataFrame(baris)
    tabel.to_csv(FOLDER_TABEL / "uji_coba_mingguan.csv", index=False, encoding="utf-8-sig")
    print(tabel.T.to_string(header=False))

    file_akun = FOLDER_BERSIH / "uji_coba_akun.csv"
    if file_akun.exists():
        print("uji_coba_akun.csv sudah ada dan tidak ditimpa, supaya keputusanmu tidak hilang.")
    else:
        akun = pd.concat(semua)["username"].value_counts().rename_axis("username").reset_index(name="jumlah_tweet")
        akun["dugaan_media"] = akun["username"].str.contains(POLA_MEDIA, case=False).map({True: "ya", False: ""})
        akun["keputusan"] = ""   # diisi Ilham
        akun.to_csv(file_akun, index=False, encoding="utf-8-sig")
    return True


def main(argumen=None):
    parser = argparse.ArgumentParser(description="Crawling tweet tentang kurs rupiah.")
    parser.add_argument("--tanggal", nargs="+", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="ambil per hari")
    parser.add_argument("--minggu", nargs="+", type=date.fromisoformat, metavar="YYYY-MM-DD",
                        help="ambil per minggu, isi dengan tanggal Senin")
    parser.add_argument("--cek", action="store_true", help="tampilkan query tanpa membuka X")
    parser.add_argument("--ringkas", action="store_true", help="ringkas hasil uji coba")
    pilihan = parser.parse_args(argumen)

    if pilihan.ringkas:
        return 0 if tulis_ringkasan() else 1
    if pilihan.tanggal and pilihan.minggu:
        parser.error("pilih salah satu: --tanggal atau --minggu")
    if any(t.weekday() != 0 for t in pilihan.minggu or []):
        parser.error("--minggu harus diisi tanggal hari Senin")
    daftar, hari = (pilihan.tanggal, 1) if pilihan.tanggal else (pilihan.minggu, 7)
    if pilihan.cek:
        for tanggal in daftar or MINGGU_UJI:
            print(f"{buat_nama(tanggal, hari)}  {'sudah ada' if sudah_ada(tanggal, hari) else 'akan diambil'}  {buat_query(tanggal, hari)}")
        print("Hanya pengecekan. X tidak dibuka.")
        return 0
    if not daftar:
        # Tanggal harus disebut, supaya crawling tidak berjalan karena salah ketik
        parser.error("sebutkan --minggu atau --tanggal, atau pakai --cek / --ringkas")
    return 0 if crawl_semua(daftar, hari) else 1


if __name__ == "__main__":
    sys.exit(main())
