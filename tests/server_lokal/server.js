// Tiruan x.com dan api.x.com versi Desember 2026: formulir tanpa name, data diambil dari
// api.x.com (wajib cookie auth_token), dan nama responsnya SearchByRawQuery.
// Pakai: node server.js <folder sertifikat> <skenario>
//   enter        formulir terkirim dengan Enter
//   tombol       Enter tidak berfungsi, hanya tombol Cari
//   tab_top      hasil pencarian terbuka di tab Top
//   bentuk_2026  struktur asli X per 20 Desember 2026, hanya 2 halaman dan datang berdekatan
//   sedikit      7 tweet di halaman pertama, halaman berikutnya kosong
//   kosong       dijawab 200, tetapi tidak ada tweet sama sekali
//   minggu_sepi  47 tweet unik dalam satu minggu, lalu halaman yang sama terkirim berulang
//   minggu_ramai setiap halaman berisi 20 tweet baru, jadi limit 100 tercapai
//   putar_ulang  memutar ulang file Mentah-*.json (awalan file di argumen ketiga)
//   bentuk_geser tweet sama, tetapi letaknya di respons berpindah
//   bentuk_asing isi tweet memakai nama kolom yang tidak dikenal
//   ditolak      selalu 401, walaupun cookie ada
//   dibatasi     429 (rate limit)
//   tolak_awal   403 sekali, lalu berhasil (seperti pemeriksaan csrf)
const fs = require("fs");
const https = require("https");
const [folder, skenario, awalanMentah] = process.argv.slice(2);
let permintaan = 0;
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
  fetch("https://api.x.com/graphql/abc123/SearchByRawQuery?variables=" + encodeURIComponent(JSON.stringify(variabel)),
        {credentials: "include"}).then((r) => { if (r.status === 403) setTimeout(() => { halamanKe--; ambil(q); }, 1000); });
}
function cari() {
  const q = isian.value.trim(); if (!q) return;
  history.pushState({}, "", "/search?q=" + encodeURIComponent(q) + "&f=live"); modal.remove();
  ambil(q);
  if (["bentuk_2026", "putar_ulang"].includes(skenario)) setTimeout(() => ambil(q), 600);
  else if (!["ditolak", "dibatasi"].includes(skenario)) { const t = setInterval(() => halamanKe < (skenario.startsWith("minggu") ? 8 : 4) ? ambil(q) : clearInterval(t), 2500); }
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
    legacy: { id_str: id, created_at: "Wed Jan 14 10:00:00 +0000 2026", full_text: `Contoh rupiah dolar ${i}`, lang: "in",
      user_id_str: "1", conversation_id_str: id, favorite_count: 0, retweet_count: 0, reply_count: 0, quote_count: 0,
      entities: {} } } } } } };
}
// Nama kolom disalin dari respons asli, isinya buatan
function tweet2026(i) {
  const id = String(2011234567890123000n + BigInt(i));
  const panjang = { note_tweet_results: { result: { text: "Teks panjang lengkap tentang rupiah dan dolar" } } };
  return { entry_id: `tweet-${id}`, content: { __typename: "TimelineTimelineItem", itemContent: { __typename: "TimelineTweet",
    tweet_results: { rest_id: id, result: { __typename: "Tweet", rest_id: id,
      core: { user_results: { result: { rest_id: "77", core: { screen_name: `akun${i}`, name: "Nama" }, location: { location: "Bandung" } } } },
      counts: { favorite_count: 5, quote_count: 1, reply_count: 2, retweet_count: 3 },
      details: { created_at_ms: skenario.startsWith("minggu") ? Date.UTC(2026, 0, 18, 10) - i * 3600e3 : Date.UTC(2026, 0, 14, 10), full_text: i === 1 ? "Teks panjang leng…" : `Contoh rupiah dolar ${i}` },
      legacy: { conversation_id_str: id, lang: "in", entities: {} },
      media_entities2: i === 2 ? [{ media_url_https: "https://pbs.twimg.com/a.jpg" }] : [],
      ...(i === 1 && { note_tweet: panjang }),
      ...(i === 3 && { reply_to_user_results: { result: { core: { screen_name: "tujuan" } } } }),
      ...(i === 4 && { quoted_tweet_results: { result: tweet2026(900).content.itemContent.tweet_results.result } }),
    } } } } };
}
function jawaban(ke) {
  if (skenario === "putar_ulang") return JSON.parse(fs.readFileSync(`${awalanMentah}_${ke + 1}.json`, "utf8")).data;
  if (skenario === "minggu_sepi") ke %= 4;   // X asli juga mengulang halaman pertama saat digulir lagi
  const jumlah = { bentuk_2026: 20, sedikit: ke === 0 ? 7 : 0, kosong: 0, minggu_sepi: [20, 20, 7, 0][ke], minggu_ramai: 20 }[skenario];
  if (jumlah !== undefined) return { data: { search_by_raw_query: { search_timeline: { timeline: { instructions: [
    { __typename: "TimelineAddEntries", entries: [...Array.from({ length: jumlah }, (_, i) => tweet2026(ke * 20 + i)),
      { entry_id: "cursor-bottom", content: { __typename: "TimelineTimelineCursor", value: "x" } }] }] } } } } };
  const daftar = Array.from({ length: 20 }, (_, i) => tweet(ke * 20 + i));
  if (skenario === "bentuk_geser") return { data: { search: { timeline_v3: { __typename: "TimelineV3", items: [
    ...daftar, { entryId: "promoted-tweet-9", content: { itemContent: { promotedMetadata: {}, ...tweet(999).content.itemContent } } }] } } } };
  if (skenario === "bentuk_asing") return { data: { cari: { kiriman: daftar.map((t) => ({ entryId: t.entryId, isi: "teks" })) } } };
  return { data: { search_by_raw_query: { search_timeline: { timeline: { instructions: [{ type: "TimelineAddEntries", entries: daftar }] } } } } };
}

https.createServer({ key: fs.readFileSync(`${folder}/kunci.pem`), cert: fs.readFileSync(`${folder}/sertifikat.pem`) }, (minta, jawab) => {
  const alamat = new URL(minta.url, "https://x.com");
  if (minta.headers.host === "api.x.com") {
    const variabel = JSON.parse(alamat.searchParams.get("variables"));
    console.log("QUERY " + JSON.stringify(variabel.rawQuery));
    const token = /auth_token=([^;]+)/.exec(minta.headers.cookie || "")?.[1];
    let status = 200;
    if (!token || skenario === "ditolak") status = 401;
    if (skenario === "dibatasi") status = 429;
    if (skenario === "tolak_awal" && ++permintaan === 1) status = 403;
    jawab.writeHead(status, { "content-type": "application/json", "access-control-allow-origin": "https://x.com",
      "access-control-allow-credentials": "true" });
    if (status !== 200) return jawab.end(JSON.stringify({ errors: [{ message: "Could not authenticate you", code: 32 }] }));
    // Token sengaja digemakan, untuk menguji bahwa file respons mentah menyensornya
    return jawab.end(JSON.stringify({ ...jawaban(variabel.halaman), gema: token }));
  }
  jawab.setHeader("content-type", "text/html; charset=utf-8");
  jawab.end(halaman());
}).listen(0, "127.0.0.1", function () { console.log("PORT " + this.address().port); });
