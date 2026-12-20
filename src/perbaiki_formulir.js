// Menyesuaikan Tweet Harvest 2.7.1 dengan formulir pencarian lanjutan X yang baru.
//
// Tweet Harvest mencari input[name="allOfTheseWords"], tetapi X menghapus atribut name itu
// (dicek Ilham lewat Inspect, 20 Desember 2026). File ini memasang kembali name tersebut di
// halaman yang dibuka, tanpa mengubah kode Tweet Harvest. Dimuat lewat NODE_OPTIONS oleh
// 01_crawling.py.
const Module = require("module");

// Fungsi ini berjalan di dalam halaman X, bukan di Node
function perbaikiFormulir() {
  const NAMA = "allOfTheseWords";
  const FORMULIR = ':is([data-slot^="xds-modal"], [role="dialog"])';
  const diFormulir = () => location.pathname.startsWith("/search-advanced");
  let pertamaTerlihat = null;

  setInterval(() => {
    if (!diFormulir() || document.querySelector(`input[name="${NAMA}"]`)) return;
    // Dibatasi ke dalam formulir, supaya kotak "Cari" di atas halaman tidak ikut terpilih.
    // Id tidak dipakai karena selalu berubah.
    const kolom = document.querySelector(`${FORMULIR} input[data-slot="xds-input"]`);
    if (!kolom) return;
    // Formulir dikirim jadi dari server, lalu diaktifkan React. Jika diisi sebelum aktif,
    // isinya bisa hilang. Tunggu tanda React, paling lama 10 detik.
    pertamaTerlihat ??= Date.now();
    const aktif = Object.keys(kolom).some((kunci) => kunci.startsWith("__reactProps"));
    if (aktif || Date.now() - pertamaTerlihat > 10000) kolom.setAttribute("name", NAMA);
  }, 100);

  // Tweet Harvest mengirim formulir dengan Enter. Jika setelah 2 detik halaman tidak
  // berpindah, tombol Cari di formulir yang sama ditekan.
  document.addEventListener("keydown", (kejadian) => {
    if (kejadian.key !== "Enter" || kejadian.target.name !== NAMA) return;
    setTimeout(() => {
      if (!diFormulir()) return;
      const tombol = [...document.querySelectorAll(`${FORMULIR} button`)]
        .find((t) => /^(cari|search)$/i.test(t.textContent.trim()));
      tombol?.click();
    }, 2000);
  }, true);
}

const muatAsli = Module._load;
Module._load = function (nama, ...sisa) {
  const modul = muatAsli.call(this, nama, ...sisa);
  if (nama !== "playwright-extra" || modul.formulirDiperbaiki) return modul;
  modul.formulirDiperbaiki = true;

  const launchAsli = modul.chromium.launch;
  modul.chromium.launch = async function (...argumen) {
    const browser = await launchAsli.apply(this, argumen);
    const konteksAsli = browser.newContext?.bind(browser);
    if (konteksAsli) {
      browser.newContext = async (...arg) => {
        const konteks = await konteksAsli(...arg);
        await konteks.addInitScript?.(perbaikiFormulir);
        return konteks;
      };
    }
    return browser;
  };
  return modul;
};
