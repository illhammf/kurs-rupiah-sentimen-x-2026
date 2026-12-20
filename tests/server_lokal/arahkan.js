// Khusus uji: semua alamat internet di Chromium diarahkan ke server lokal,
// jadi X yang asli tidak mungkin terbuka.
const Module = require("module");
const muatAsli = Module._load;
Module._load = function (nama, ...sisa) {
  const modul = muatAsli.call(this, nama, ...sisa);
  if (!/playwright-extra$/.test(nama) || modul.diarahkan) return modul;
  modul.diarahkan = true;
  const launchAsli = modul.chromium.launch;
  modul.chromium.launch = function (opsi = {}) {
    return launchAsli.call(this, { ...opsi, args: [...(opsi.args || []),
      `--host-resolver-rules=MAP * 127.0.0.1:${process.env.PORT_LOKAL}`, "--ignore-certificate-errors"] });
  };
  return modul;
};
