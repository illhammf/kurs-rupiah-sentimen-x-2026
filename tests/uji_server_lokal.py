"""Uji Tweet Harvest ASLI melawan tiruan x.com di komputer ini. X tidak dibuka, token palsu.

Tidak ikut "unittest discover" karena butuh Chromium dan sekitar 3 menit.
Jalankan: .\\.venv\\Scripts\\python.exe tests\\uji_server_lokal.py            (semua)
          .\\.venv\\Scripts\\python.exe tests\\uji_server_lokal.py enter ditolak   (pilihan)
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

SINI = Path(__file__).resolve().parent
SERVER = SINI / "server_lokal"
QUERY = "(rupiah OR kurs) (dolar OR dollar OR usd) -filter:links since_time:1768323600 until_time:1768410000"
QUERY_MINGGU = "(rupiah OR kurs) (dolar OR dollar OR usd) -filter:links since_time:1768150800 until_time:1768755600"

# nama: (skenario server, memakai penyesuaian, status yang diharapkan)
KASUS = {
    "tanpa_perbaikan": ("enter", False, "gagal"),
    "enter": ("enter", True, "berhasil"),
    "tombol": ("tombol", True, "berhasil"),
    "tab_top": ("tab_top", True, "pindah_top"),
    "bentuk_2026": ("bentuk_2026", True, "berhasil"),
    "sedikit": ("sedikit", True, "berhasil"),
    "kosong": ("kosong", True, "kosong"),
    "minggu_sepi": ("minggu_sepi", True, "berhasil"),
    "minggu_ramai": ("minggu_ramai", True, "berhasil"),
    "bentuk_geser": ("bentuk_geser", True, "berhasil"),
    "bentuk_asing": ("bentuk_asing", True, "gagal"),
    "ditolak": ("ditolak", True, "login_gagal"),
    "dibatasi": ("dibatasi", True, "rate_limit"),
    "tolak_awal": ("tolak_awal", True, "berhasil"),
}
# Skenario yang jumlah tweetnya harus tepat, sekaligus harus selesai sebelum batas 5 menit
JUMLAH_TEPAT = {"sedikit": 7, "kosong": 0, "minggu_sepi": 47, "minggu_ramai": 100}


def jalankan(nama, sertifikat, akar):
    """Satu skenario, dijalankan di proses Python sendiri supaya pengaturannya tidak tercampur."""
    skenario, perbaikan, _ = KASUS[nama]
    spek = importlib.util.spec_from_file_location("crawling", SINI.parent / "src" / "01_crawling.py")
    crawling = importlib.util.module_from_spec(spek)
    spek.loader.exec_module(crawling)
    crawling.ROOT, crawling.FOLDER_MENTAH = akar, akar / "data" / "mentah"
    crawling.FOLDER_MENTAH.mkdir(parents=True)
    if not perbaikan:
        crawling.PENYESUAIAN_HARVEST = akar / "kosong.js"
        crawling.PENYESUAIAN_HARVEST.write_text("")

    server = subprocess.Popen(["node", str(SERVER / "server.js"), str(sertifikat), skenario],
                              stdout=subprocess.PIPE, text=True, encoding="utf-8")
    try:
        os.environ["PORT_LOKAL"] = server.stdout.readline().split()[1]
        os.environ["NODE_OPTIONS"] = f'--require "{(SERVER / "arahkan.js").as_posix()}"'
        modul = next(Path(os.environ["LOCALAPPDATA"]).glob("npm-cache/_npx/*/node_modules/tweet-harvest")).parent
        arah = subprocess.run(["node", str(SERVER / "cek_arah.js"), str(modul)], capture_output=True, text=True, timeout=60)
        if arah.stdout.strip() != "SERVER LOKAL":   # jangan lanjut jika browser bisa keluar ke internet
            raise SystemExit("Browser tidak terarah ke server lokal: " + arah.stdout + arah.stderr)
        token = "palsu" * 8
        mulai = time.time()
        status, jumlah, output = crawling.crawl_tanggal(
            *((date(2026, 1, 12), token, 7) if nama.startswith("minggu") else (date(2026, 1, 14), token)))
        durasi = round(time.time() - mulai)
    finally:
        server.kill()
    query = [json.loads(b[6:]) for b in server.stdout.read().splitlines() if b.startswith("QUERY ")]
    mentah = [f.read_text(encoding="utf-8") for f in sorted((akar / "tweets-data").glob("Mentah-*.json"))]
    semua_teks = output + "".join(f.read_text(encoding="utf-8") for f in (akar / "tweets-data").glob("*.json"))
    hasil = list(crawling.FOLDER_MENTAH.glob("tweet_*.csv"))
    tweet = crawling.baca_csv(hasil[0]).to_dict("records") if hasil else []
    print(json.dumps({"tweet": tweet, "status": status, "jumlah": jumlah, "durasi": durasi, "query": query, "output": output[-1500:],
                      "screenshot": len(list((akar / "tweets-data").glob("Error-*.png"))),
                      "mentah": len(mentah), "mentah_berisi_data": all("data" in json.loads(m) for m in mentah),
                      "token_bocor": token in semua_teks}))


def isi_2026_benar(tweet):
    """Semua kolom terbaca dari tempat barunya, dan kedua halaman tidak ada yang terlewat."""
    if len({t["id_str"] for t in tweet}) != 40:
        return False
    umum = {"created_at": "2026-01-14T10:00:00.000Z", "lang": "in", "username": "akun0", "user_id_str": "77",
            "favorite_count": "5", "retweet_count": "3", "reply_count": "2", "quote_count": "1", "location": "Bandung",
            "id_str": "2011234567890123000", "full_text": "Contoh rupiah dolar 0"}
    return (all(tweet[0][k] == v for k, v in umum.items())
            and tweet[1]["full_text"] == "Teks panjang lengkap tentang rupiah dan dolar"
            and tweet[2]["image_url"] == "https://pbs.twimg.com/a.jpg"
            and tweet[3]["in_reply_to_screen_name"] == "tujuan")


def buat_sertifikat(folder):
    git = Path(shutil.which("git") or "").parent.parent
    openssl = shutil.which("openssl") or str(next(git.rglob("openssl.exe"), ""))
    subprocess.run([openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=x.com",
                    "-keyout", str(folder / "kunci.pem"), "-out", str(folder / "sertifikat.pem")],
                   check=True, capture_output=True, env={**os.environ, "MSYS_NO_PATHCONV": "1"})


def main(pilihan):
    with tempfile.TemporaryDirectory() as sementara:
        folder = Path(sementara)
        buat_sertifikat(folder)

        def mulai(nama):
            akar = folder / nama
            akar.mkdir()
            hasil = subprocess.run([sys.executable, __file__, "--satu", nama, str(folder), str(akar)], capture_output=True,
                                   text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            return json.loads(hasil.stdout.splitlines()[-1]) if hasil.returncode == 0 else hasil.stdout + hasil.stderr

        with ThreadPoolExecutor(5) as kumpulan:
            semua = dict(zip(pilihan, kumpulan.map(mulai, pilihan)))

    gagal = 0
    for nama in pilihan:
        _, perbaikan, harapan = KASUS[nama]
        hasil = semua[nama]
        if isinstance(hasil, str):
            print(f"ERROR {nama}: {hasil[-1500:]}")
            gagal += 1
            continue
        # Dengan perbaikan, setiap query yang diterima server harus utuh
        query_benar = set(hasil["query"]) == {QUERY_MINGGU if nama.startswith("minggu") else QUERY} if perbaikan else hasil["query"] == []
        # Setiap pencarian yang dijawab harus punya salinan mentah, tanpa token
        mentah_benar = hasil["mentah"] >= 1 and hasil["mentah_berisi_data"] if perbaikan else hasil["mentah"] == 0
        lulus = hasil["status"] == harapan and query_benar and mentah_benar and not hasil["token_bocor"]
        if nama == "bentuk_2026":
            lulus = lulus and isi_2026_benar(hasil["tweet"])
        if nama in JUMLAH_TEPAT:
            unik = len({t["id_str"] for t in hasil["tweet"]})
            lulus = lulus and hasil["jumlah"] == unik == JUMLAH_TEPAT[nama] and hasil["durasi"] < 240
        gagal += not lulus
        print(f"{'LULUS' if lulus else 'GAGAL'}  {nama}: status={hasil['status']}, tweet={hasil['jumlah']}, {hasil['durasi']} detik, "
              f"query diterima server={sorted(set(hasil['query'])) or 'tidak ada'}, file mentah={hasil['mentah']}, screenshot={hasil['screenshot']}, token bocor={hasil['token_bocor']}")
        if not lulus:
            print(hasil["output"])
    return 1 if gagal else 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["--satu"]:
        jalankan(sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
    else:
        sys.exit(main(sys.argv[1:] or list(KASUS)))
