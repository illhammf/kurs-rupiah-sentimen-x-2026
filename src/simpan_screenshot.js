// Menyimpan screenshot halaman terakhir saat Tweet Harvest gagal, dan mencatat bentuk
// respons pencarian X (nama kolom dan tipenya saja, bukan isi tweet).
//
// Alasan: Tweet Harvest 2.7.1 memanggil inputKeywords() tanpa "await". Jika formulir
// pencarian tidak muncul, galatnya lolos dari blok catch yang seharusnya menyimpan
// screenshot, lalu Node langsung berhenti. File ini dimuat lewat NODE_OPTIONS oleh
// 01_crawling.py, jadi kode Tweet Harvest sendiri tidak diubah.
const fs = require("fs");
const Module = require("module");
const path = require("path");

const { FILE_SCREENSHOT, FILE_RESPONS, FILE_HASIL, WAKTU_SCREENSHOT_MS } = process.env;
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

// Ringkas struktur data: nama kolom dan tipe, tanpa isinya
function bentuk(nilai, sisa = 16) {
  if (Array.isArray(nilai)) {
    const contoh = [...new Set(nilai.slice(0, 50).map((n) => JSON.stringify(bentuk(n, sisa - 1))))];
    return [`${nilai.length} item`, ...contoh.slice(0, 3).map((c) => JSON.parse(c))];
  }
  if (nilai === null || typeof nilai !== "object") return nilai === null ? "null" : typeof nilai;
  if (sisa <= 0) return "objek";
  return Object.fromEntries(Object.entries(nilai).map(([kunci, isi]) => [
    kunci, ["__typename", "type", "entryType"].includes(kunci) && typeof isi === "string" ? isi : bentuk(isi, sisa - 1),
  ]));
}

const catatan = { permintaan: [], pencarian: [] };

function bacaVariabel(respons) {
  try {
    const kiriman = respons.request().postData();
    const variabel = kiriman ? JSON.parse(kiriman).variables
      : JSON.parse(new URL(respons.url()).searchParams.get("variables"));
    return variabel ?? {};
  } catch {
    return {};
  }
}

async function catatRespons(respons) {
  if (!["fetch", "xhr", "document"].includes(respons.request().resourceType())) return;
  const alamat = new URL(respons.url());
  if (!/(^|\.)(x|twitter)\.com$/.test(alamat.hostname) || catatan.permintaan.length >= 300) return;
  const isian = {
    alamat: alamat.hostname + alamat.pathname, metode: respons.request().method(), status: respons.status(),
    jenis: respons.headers()["content-type"] ?? "",
  };
  catatan.permintaan.push(isian);
  if (/search/i.test(alamat.pathname) && respons.request().resourceType() !== "document") {
    const { rawQuery, product } = bacaVariabel(respons);
    if (product) console.log(`Tab pencarian: ${product}`);
    const rincian = { ...isian, query: rawQuery, product };
    catatan.pencarian.push(rincian);
    try {
      const data = await respons.json();
      rincian.bentuk = bentuk(data);
      if (data.errors) rincian.pesan_error = data.errors.map(({ message, code }) => ({ message, code }));
    } catch (galat) {
      rincian.bentuk = `bukan JSON: ${galat.name}`;
    }
  }
  // Ditulis setiap kali, supaya catatan tetap ada jika proses dihentikan
  fs.mkdirSync(path.dirname(FILE_RESPONS), { recursive: true });
  fs.writeFileSync(FILE_RESPONS, JSON.stringify(catatan, null, 2));
}

const muatAsli = Module._load;
Module._load = function (nama, ...sisa) {
  const modul = muatAsli.call(this, nama, ...sisa);
  if (nama !== "playwright-extra" || modul.sudahDipasang) return modul;
  modul.sudahDipasang = true;

  const launchAsli = modul.chromium.launch;
  modul.chromium.launch = async function (...argumen) {
    browser = await launchAsli.apply(this, argumen);
    const konteksAsli = browser.newContext?.bind(browser);
    if (konteksAsli) {
      browser.newContext = async (...arg) => {
        const konteks = await konteksAsli(...arg);
        konteks.on("response", (respons) => catatRespons(respons).catch(() => {}));
        return konteks;
      };
    }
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
