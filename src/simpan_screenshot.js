// Menyimpan screenshot halaman terakhir saat Tweet Harvest gagal.
//
// Alasan: Tweet Harvest 2.7.1 memanggil inputKeywords() tanpa "await". Jika formulir
// pencarian tidak muncul, galatnya lolos dari blok catch yang seharusnya menyimpan
// screenshot, lalu Node langsung berhenti. File ini dimuat lewat NODE_OPTIONS oleh
// 01_crawling.py, jadi kode Tweet Harvest sendiri tidak diubah.
const fs = require("fs");
const Module = require("module");
const path = require("path");

const { FILE_SCREENSHOT, FILE_HASIL, WAKTU_SCREENSHOT_MS } = process.env;
const mulai = Date.now();
let browser = null;
let penyimpanan = null;

function adaHasilBaru() {
  return fs.existsSync(FILE_HASIL) && fs.statSync(FILE_HASIL).mtimeMs >= mulai;
}

function simpanScreenshot() {
  // Cukup sekali per percobaan
  penyimpanan ??= (async () => {
    const halaman = browser?.contexts().flatMap((konteks) => konteks.pages()).pop();
    if (!halaman) return console.log("Screenshot tidak disimpan: halaman belum terbuka");
    // Bagian setelah "?" dibuang karena bisa memuat data pribadi
    console.log(`Halaman terakhir: ${halaman.url().split(/[?#]/)[0]}`);
    fs.mkdirSync(path.dirname(FILE_SCREENSHOT), { recursive: true });
    await halaman.screenshot({ path: FILE_SCREENSHOT, timeout: 15000 });
    console.log(`Screenshot disimpan: ${FILE_SCREENSHOT}`);
  })().catch((galat) => console.log(`Screenshot gagal disimpan: ${galat.message}`));
  return penyimpanan;
}

const muatAsli = Module._load;
Module._load = function (nama, ...sisa) {
  const modul = muatAsli.call(this, nama, ...sisa);
  if (nama !== "playwright-extra" || modul.sudahDipasang) return modul;
  modul.sudahDipasang = true;

  const launchAsli = modul.chromium.launch;
  modul.chromium.launch = async function (...argumen) {
    browser = await launchAsli.apply(this, argumen);
    const tutupAsli = browser.close.bind(browser);
    browser.close = async (...arg) => {
      if (!adaHasilBaru()) await simpanScreenshot();
      return tutupAsli(...arg);
    };
    // Jika macet, ambil gambar sebelum 01_crawling.py menghentikan proses ini
    setTimeout(() => adaHasilBaru() || simpanScreenshot(), Number(WAKTU_SCREENSHOT_MS)).unref();
    return browser;
  };

  process.on("unhandledRejection", async (galat) => {
    console.error(galat);
    await simpanScreenshot();
    await browser?.close().catch(() => {});
    process.exit(1);
  });
  return modul;
};
