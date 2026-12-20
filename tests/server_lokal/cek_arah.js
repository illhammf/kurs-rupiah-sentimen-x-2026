// Bukti pengarahan bekerja, memakai domain .invalid yang tidak pernah ada di internet
const { chromium } = require(process.argv[2] + "/playwright-extra");
(async () => {
  const browser = await chromium.launch();
  const halaman = await browser.newPage();
  await halaman.goto("https://contoh.invalid/");
  console.log(await halaman.textContent("#penanda"));
  await browser.close();
})().catch((galat) => { console.log(galat.message); process.exit(1); });
