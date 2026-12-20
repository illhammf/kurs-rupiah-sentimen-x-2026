// Menyesuaikan Tweet Harvest 2.7.1 dengan situs X versi Desember 2026, tanpa mengubah kode
// Tweet Harvest. Dimuat lewat NODE_OPTIONS oleh 01_crawling.py. Ada tiga penyesuaian:
//
// 1. Formulir: X menghapus name="allOfTheseWords" yang dicari Tweet Harvest.
// 2. Cookie:   token hanya dipasang untuk x.com, padahal data kini diambil dari api.x.com.
// 3. Respons:  nama dan susunan kolomnya berubah, jadi disusun ulang ke bentuk lama.
const Module = require("module");

// ---- 1. Formulir. Fungsi ini berjalan di dalam halaman X, bukan di Node ----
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

// ---- 2. Cookie ----
function perluasCookie(opsi = {}) {
  const cookies = opsi.storageState?.cookies;
  if (!Array.isArray(cookies)) return opsi;
  // Titik di depan membuat cookie juga terkirim ke subdomain seperti api.x.com
  const baru = cookies.map((c) => (c.domain === "x.com" ? { ...c, domain: ".x.com" } : c));
  return { ...opsi, storageState: { ...opsi.storageState, cookies: baru } };
}

// ---- 3. Respons ----
// Isi tweet kini tersebar di details, counts, dan media_entities2. Kembalikan ke kolom legacy.
function legacyDariBentukBaru(tweet, pengguna) {
  return {
    ...tweet.legacy,
    id_str: tweet.rest_id,
    // Tweet panjang dipotong di details, teks lengkapnya ada di note_tweet
    full_text: tweet.note_tweet?.note_tweet_results?.result?.text ?? tweet.details.full_text,
    created_at: new Date(tweet.details.created_at_ms).toISOString(),
    user_id_str: pengguna.rest_id,
    favorite_count: tweet.counts?.favorite_count,
    quote_count: tweet.counts?.quote_count,
    reply_count: tweet.counts?.reply_count,
    retweet_count: tweet.counts?.retweet_count,
    in_reply_to_screen_name: tweet.reply_to_user_results?.result?.core?.screen_name,
    entities: { ...tweet.legacy?.entities, media: tweet.media_entities2 },
  };
}

// Kumpulkan tweet di mana pun letaknya, lalu susun seperti bentuk lama yang dibaca Tweet Harvest.
// Hasil null berarti bentuknya tidak dikenal.
function keBentukLama(json) {
  const entries = [];
  let adaInstruksi = false;
  (function telusuri(nilai) {
    if (!nilai || typeof nilai !== "object") return;
    if (Array.isArray(nilai)) return nilai.forEach(telusuri);
    if (Object.keys(nilai).some((kunci) => /^promoted/i.test(kunci))) return;   // iklan
    const tweet = nilai.tweet ?? nilai;
    const pengguna = tweet.core?.user_results?.result;
    if (pengguna && (tweet.details?.full_text || tweet.legacy?.full_text)) {
      const legacy = tweet.details?.full_text ? legacyDariBentukBaru(tweet, pengguna) : tweet.legacy;
      const result = { legacy, core: { user_results: { result: {
        core: pengguna.core, legacy: { ...pengguna.legacy, location: pengguna.location?.location ?? pengguna.legacy?.location },
      } } } };
      entries.push({ entryId: `tweet-${legacy.id_str}`, content: { itemContent: { tweet_results: { result } } } });
      return;   // tweet yang dikutip di dalamnya tidak ikut dihitung
    }
    if (Array.isArray(nilai.instructions)) adaInstruksi = true;
    Object.values(nilai).forEach(telusuri);
  })(json?.data);
  // Halaman tanpa tweet tetap sah, asalkan memang tidak memuat entri tweet
  const kosongSah = adaInstruksi && !/"(entryId|entry_id)":"tweet-/.test(JSON.stringify(json));
  if (!entries.length && !kosongSah) return null;
  return { data: { search_by_raw_query: { search_timeline: { timeline: { instructions: [{ entries }] } } } } };
}

const MAKS_TIDAK_DIKENAL = 2;   // sekitar 40 tweet, supaya tidak mengambil lebih dari limit
let tidakDikenal = 0;

async function bacaPencarian(respons) {
  // Penolakan dan rate limit ditangani simpan_screenshot.js
  if (!/SearchByRawQuery|SearchTimeline/.test(respons.url()) || respons.status() !== 200) return null;
  const lama = keBentukLama(await respons.json().catch(() => null));
  if (!lama && ++tidakDikenal >= MAKS_TIDAK_DIKENAL) {
    // Sengaja tidak ditangkap: simpan_screenshot.js akan menyimpan gambar lalu berhenti
    Promise.reject(new Error("Bentuk respons pencarian tidak dikenal. Lihat file Mentah-*.json"));
  }
  return lama;
}

function sesuaikanHalaman(halaman) {
  // Halaman hasil bisa datang saat Tweet Harvest sedang jeda. Semuanya diantrekan sesuai
  // urutan datang, supaya tidak ada tweet yang terlewat.
  const antrean = [];
  const terlihat = new Set();
  let giliran = Promise.resolve();
  halaman.on("response", (respons) => {
    giliran = giliran.then(async () => {
      const lama = await bacaPencarian(respons);
      if (!lama) return;
      // Di akhir hasil, X mengirim ulang halaman yang sama. Tweet yang sudah ada dibuang, supaya
      // limit dihitung dari tweet unik. Respons lengkapnya tetap ada di Mentah-*.json.
      const isi = lama.data.search_by_raw_query.search_timeline.timeline.instructions[0];
      isi.entries = isi.entries.filter(({ entryId }) => !terlihat.has(entryId) && terlihat.add(entryId));
      // Halaman kosong tidak diteruskan, karena Tweet Harvest akan menulis baris kosong ke CSV.
      // Tandanya dipakai 01_crawling.py untuk membedakan pencarian tanpa hasil dari kegagalan.
      if (!isi.entries.length) {
        if (!terlihat.size && !tidakDikenal) console.log("Pencarian dijawab X tanpa tweet");
        return;
      }
      antrean.push({ url: () => respons.url(), json: async () => lama, text: async () => JSON.stringify(lama) });
    });
  });
  // Tweet Harvest menunggu 1,5 detik, lalu memanggil fungsi ini lagi. Panggilan lama harus
  // berhenti mengambil antrean sebelum itu, supaya isinya tidak hilang.
  halaman.waitForResponse = () => new Promise((selesai) => {
    const mulai = Date.now();
    const jam = setInterval(() => {
      if (!antrean.length && Date.now() - mulai <= 1300) return;
      clearInterval(jam);
      if (antrean.length && Date.now() - mulai <= 1400) selesai(antrean.shift());
    }, 50);
  });
  return halaman;
}

const muatAsli = Module._load;
Module._load = function (nama, ...sisa) {
  const modul = muatAsli.call(this, nama, ...sisa);
  if (nama !== "playwright-extra" || modul.sudahDisesuaikan) return modul;
  modul.sudahDisesuaikan = true;

  const launchAsli = modul.chromium.launch;
  modul.chromium.launch = async function (...argumen) {
    const browser = await launchAsli.apply(this, argumen);
    const konteksAsli = browser.newContext?.bind(browser);
    if (konteksAsli) {
      browser.newContext = async (opsi) => {
        const konteks = await konteksAsli(perluasCookie(opsi));
        await konteks.addInitScript(perbaikiFormulir);
        const halamanAsli = konteks.newPage.bind(konteks);
        konteks.newPage = async () => sesuaikanHalaman(await halamanAsli());
        return konteks;
      };
    }
    return browser;
  };
  return modul;
};
