// Tiruan x.com dengan formulir pencarian lanjutan versi Desember 2026.
// Pakai: node server.js <folder sertifikat> <skenario>
//   enter        formulir terkirim dengan Enter
//   tombol       Enter tidak berfungsi, hanya tombol Cari
//   tab_top      hasil pencarian terbuka di tab Top
//   bentuk_baru  struktur respons berubah, jadi Tweet Harvest tidak bisa membacanya
const fs = require("fs");
const https = require("https");
const [folder, skenario] = process.argv.slice(2);
const acak = () => `_R_${Math.random().toString(36).slice(2, 14)}_`;

const kolom = (label) => { const id = acak(); return `<div><label for="${id}">${label}</label>
  <input data-slot="xds-input" id="${id}" type="text" value=""></div>`; };
const halaman = () => `<!doctype html><html lang="id"><body><div id="penanda">SERVER LOKAL</div>
<input data-slot="xds-input" id="${acak()}" placeholder="Cari">
<div data-slot="xds-modal-scroller" role="dialog">
  <div data-slot="xds-modal-header"><h2>Pencarian lanjutan</h2><button>x</button></div>
  <div data-slot="xds-modal-body">${["Semua kata-kata ini", "Frasa persis ini", "Hashtag ini"].map(kolom).join("")}</div>
  <div data-slot="xds-modal-footer"><button disabled>Cari</button></div>
</div>
<script>
const skenario = ${JSON.stringify(skenario)};
const modal = document.querySelector("[role=dialog]"), isian = modal.querySelector("input");
const tombol = modal.querySelector("[data-slot=xds-modal-footer] button");
let halamanKe = 0;
function ambil(q) {
  const variabel = {rawQuery: q, count: 20, product: skenario === "tab_top" ? "Top" : "Latest", halaman: halamanKe++};
  fetch("/i/api/graphql/abc123/SearchTimeline?variables=" + encodeURIComponent(JSON.stringify(variabel)));
}
function cari() {
  const q = isian.value.trim(); if (!q) return;
  history.pushState({}, "", "/search?q=" + encodeURIComponent(q) + "&f=live"); modal.remove();
  ambil(q); const t = setInterval(() => halamanKe < 4 ? ambil(q) : clearInterval(t), 2500);
}
// Meniru React: sebelum aktif, isian tidak tersimpan dan tidak ada tombol yang bekerja
setTimeout(() => {
  isian.value = ""; isian["__reactProps$tiruan"] = {};
  isian.addEventListener("input", () => tombol.disabled = !isian.value);
  if (skenario !== "tombol") isian.addEventListener("keydown", (e) => e.key === "Enter" && cari());
  tombol.addEventListener("click", cari);
}, 2500);
</script></body></html>`;

function tweet(i) {
  const id = String(2011234567890123000n + BigInt(i));
  return { entryId: `tweet-${id}`, content: { itemContent: { tweet_results: { result: { __typename: "Tweet",
    core: { user_results: { result: { core: { screen_name: `akun${i}`, name: "Nama" }, legacy: { location: "" } } } },
    legacy: { id_str: id, created_at: "Wed Jan 14 20:00:00 +0000 2026", full_text: `Contoh rupiah dolar ${i}`, lang: "in",
      user_id_str: "1", conversation_id_str: id, favorite_count: 0, retweet_count: 0, reply_count: 0, quote_count: 0,
      entities: {} } } } } } };
}
function jawaban(ke) {
  const daftar = Array.from({ length: 20 }, (_, i) => tweet(ke * 20 + i));
  if (skenario === "bentuk_baru") return { data: { search: { timeline_v3: { __typename: "TimelineV3", items: daftar } } } };
  return { data: { search_by_raw_query: { search_timeline: { timeline: { instructions: [{ type: "TimelineAddEntries", entries: daftar }] } } } } };
}

https.createServer({ key: fs.readFileSync(`${folder}/kunci.pem`), cert: fs.readFileSync(`${folder}/sertifikat.pem`) }, (minta, jawab) => {
  const alamat = new URL(minta.url, "https://x.com");
  if (alamat.pathname.endsWith("/SearchTimeline")) {
    const variabel = JSON.parse(alamat.searchParams.get("variables"));
    console.log("QUERY " + JSON.stringify(variabel.rawQuery));
    jawab.setHeader("content-type", "application/json");
    return jawab.end(JSON.stringify(jawaban(variabel.halaman)));
  }
  jawab.setHeader("content-type", "text/html; charset=utf-8");
  jawab.end(halaman());
}).listen(0, "127.0.0.1", function () { console.log("PORT " + this.address().port); });
