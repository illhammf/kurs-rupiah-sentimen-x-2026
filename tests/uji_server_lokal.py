"""Uji Tweet Harvest ASLI melawan tiruan x.com di komputer ini. X tidak dibuka, token palsu.

Tidak ikut "unittest discover" karena butuh Chromium dan sekitar 75 detik.
Jalankan: .\\.venv\\Scripts\\python.exe tests\\uji_server_lokal.py
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

SINI = Path(__file__).resolve().parent
SERVER = SINI / "server_lokal"
QUERY = "rupiah dolar since:2026-01-14 until:2026-01-15"

# skenario: (memakai perbaikan formulir, status yang diharapkan)
KASUS = {
    "tanpa_perbaikan": ("enter", False, "gagal"),
    "enter": ("enter", True, "berhasil"),
    "tombol": ("tombol", True, "berhasil"),
    "tab_top": ("tab_top", True, "pindah_top"),
    "bentuk_baru": ("bentuk_baru", True, "gagal"),
}


def jalankan(nama, sertifikat, akar):
    """Satu skenario, dijalankan di proses Python sendiri supaya pengaturannya tidak tercampur."""
    skenario, perbaikan, _ = KASUS[nama]
    spek = importlib.util.spec_from_file_location("crawling", SINI.parent / "src" / "01_crawling.py")
    crawling = importlib.util.module_from_spec(spek)
    spek.loader.exec_module(crawling)
    crawling.ROOT, crawling.FOLDER_MENTAH = akar, akar / "data" / "mentah"
    crawling.FOLDER_MENTAH.mkdir(parents=True)
    if not perbaikan:
        crawling.PERBAIKAN_FORMULIR = akar / "kosong.js"
        crawling.PERBAIKAN_FORMULIR.write_text("")

    server = subprocess.Popen(["node", str(SERVER / "server.js"), str(sertifikat), skenario],
                              stdout=subprocess.PIPE, text=True, encoding="utf-8")
    try:
        os.environ["PORT_LOKAL"] = server.stdout.readline().split()[1]
        os.environ["NODE_OPTIONS"] = f'--require "{(SERVER / "arahkan.js").as_posix()}"'
        modul = next(Path(os.environ["LOCALAPPDATA"]).glob("npm-cache/_npx/*/node_modules/tweet-harvest")).parent
        arah = subprocess.run(["node", str(SERVER / "cek_arah.js"), str(modul)], capture_output=True, text=True, timeout=60)
        if arah.stdout.strip() != "SERVER LOKAL":   # jangan lanjut jika browser bisa keluar ke internet
            raise SystemExit("Browser tidak terarah ke server lokal: " + arah.stdout + arah.stderr)
        status, jumlah, output = crawling.crawl_tanggal(date(2026, 1, 14), "palsu" * 8)
    finally:
        server.kill()
    query = [json.loads(b[6:]) for b in server.stdout.read().splitlines() if b.startswith("QUERY ")]
    respons = [json.loads(f.read_text(encoding="utf-8")) for f in (akar / "tweets-data").glob("Respons-*.json")]
    print(json.dumps({"status": status, "jumlah": jumlah, "query": query, "output": output[-1500:],
                      "screenshot": len(list((akar / "tweets-data").glob("Error-*.png"))),
                      "bentuk": respons[0]["pencarian"][0]["bentuk"] if respons and respons[0]["pencarian"] else None}))


def buat_sertifikat(folder):
    git = Path(shutil.which("git") or "").parent.parent
    openssl = shutil.which("openssl") or str(next(git.rglob("openssl.exe"), ""))
    subprocess.run([openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-subj", "/CN=x.com",
                    "-keyout", str(folder / "kunci.pem"), "-out", str(folder / "sertifikat.pem")],
                   check=True, capture_output=True, env={**os.environ, "MSYS_NO_PATHCONV": "1"})


def main():
    with tempfile.TemporaryDirectory() as sementara:
        folder = Path(sementara)
        buat_sertifikat(folder)

        def mulai(nama):
            akar = folder / nama
            akar.mkdir()
            hasil = subprocess.run([sys.executable, __file__, nama, str(folder), str(akar)], capture_output=True,
                                   text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            return json.loads(hasil.stdout.splitlines()[-1]) if hasil.returncode == 0 else hasil.stdout + hasil.stderr

        with ThreadPoolExecutor(5) as kumpulan:
            semua = dict(zip(KASUS, kumpulan.map(mulai, KASUS)))

    gagal = 0
    for nama, (_, perbaikan, harapan) in KASUS.items():
        hasil = semua[nama]
        if isinstance(hasil, str):
            print(f"ERROR {nama}: {hasil[-1500:]}")
            gagal += 1
            continue
        # Dengan perbaikan, setiap query yang diterima server harus utuh
        query_benar = set(hasil["query"]) == {QUERY} if perbaikan else hasil["query"] == []
        lulus = hasil["status"] == harapan and query_benar
        gagal += not lulus
        print(f"{'LULUS' if lulus else 'GAGAL'}  {nama}: status={hasil['status']}, tweet={hasil['jumlah']}, "
              f"query diterima server={sorted(set(hasil['query'])) or 'tidak ada'}, screenshot={hasil['screenshot']}")
        if nama == "bentuk_baru":
            print("       bentuk respons tercatat:", json.dumps(hasil["bentuk"])[:160], "...")
        if not lulus:
            print(hasil["output"])
    return 1 if gagal else 0


if __name__ == "__main__":
    if len(sys.argv) == 4:
        jalankan(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        sys.exit(main())
