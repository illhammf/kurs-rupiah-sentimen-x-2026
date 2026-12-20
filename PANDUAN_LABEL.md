# PANDUAN PELABELAN SENTIMEN

Dipakai oleh Ilham dan pelabel kedua. Yang dinilai adalah **nada judul berita terhadap kondisi rupiah**, bukan dukungan terhadap tokoh, partai, atau media.

## Urutan menilai

Jawab berurutan, berhenti di jawaban "ya" pertama.

1. **Di luar topik?** Bukan tentang rupiah terhadap dolar AS, atau promosi. Beri `buang`.
2. **Ada sindiran atau sarkasme?** Nilai maksudnya, bukan kata-katanya. Biasanya `negatif`.
3. **Ada kata keras atau dramatis tentang rupiah, kekhawatiran, atau kritik?** Beri `negatif`.
4. **Ada kata yang mengapresiasi rupiah, atau optimisme?** Beri `positif`.
5. **Hanya informasi, pertanyaan, atau arah kurs dengan kata biasa?** Beri `netral`.

Jika positif dan negatif sama-sama ada, pilih yang menjadi pesan utama. Jika benar-benar seimbang, beri `netral`. Jika tetap ragu, isi kolom `ragu` dengan `ya`.

## Aturan terpenting: pilihan kata, bukan arah kurs

| Cara menyebut kurs | Label |
|---|---|
| Kata biasa: melemah, turun, menguat, naik, ditutup di | `netral` |
| Kata keras atau dramatis: ambruk, anjlok, hancur, rontok, terpuruk | `negatif` |
| Kata yang mengapresiasi: perkasa, tangguh, kokoh, bangkit | `positif` |

Alasannya: judul berita hampir tidak pernah memuat keluhan pribadi. Nadanya terlihat dari pilihan kata, karena redaksi bisa menulis kejadian yang sama sebagai "melemah" atau "ambruk".

Kata biasa tetap netral, karena variabel X penelitian ini adalah perubahan kurs. Jika "melemah" otomatis dihitung negatif, sentimen hanya mengulang data kurs, dan korelasinya menjadi tinggi secara semu.

Contoh di bawah ini dibuat untuk panduan, bukan diambil dari data.

| Judul | Label | Alasan |
|---|---|---|
| Rupiah melemah ke Rp16.880 per dolar AS | netral | Arah kurs dengan kata biasa |
| Rupiah ditutup menguat ke Rp17.900 | netral | Arah kurs dengan kata biasa |
| Rupiah ambruk | negatif | Kata dramatis |
| Rupiah makin perkasa di hadapan dolar AS | positif | Kata yang mengapresiasi |
| Rupiah melemah, pengusaha khawatir biaya impor naik | negatif | Ada kekhawatiran |

## Ciri tiap label

| Label | Ciri | Contoh istilah |
|---|---|---|
| Positif | Mengapresiasi, optimis, lega | perkasa, tangguh, kokoh, bangkit, optimis, membaik |
| Netral | Informasi, pertanyaan, arah kurs dengan kata biasa | kurs hari ini, ditutup, menurut, berapa, menguat, melemah |
| Negatif | Keras atau dramatis, khawatir, mengkritik | ambruk, anjlok, rontok, khawatir, gagal, krisis |

## Kasus sulit

Contoh berikut berasal dari rancangan awal yang memakai tweet, dan disimpan karena aturannya tetap sama.

| Teks | Label | Alasan |
|---|---|---|
| Mantap, dolar naik lagi | negatif | Sarkasme |
| Kayaknya lebih cepet dollar 19 ribu daripada 19 juta lapangan kerja tercapai | negatif | Sindiran tanpa kata negatif |
| Satu dollar udah mau mendekati 17 ribu rupiah | netral | Tidak ada penilaian |
| Pemerintah bilang jangan panik, padahal harga naik semua | negatif | "Jangan panik" hanya dikutip, lalu dibantah |
| Lumayan, gajiku dolar, jadi cuan | netral | Keuntungan pribadi, bukan sikap terhadap rupiah |
| Rupiah nggak buruk kok dibanding mata uang lain | positif | Negasi membalik makna |

Contoh "19 juta lapangan kerja" dan "mendekati 17 ribu rupiah" di tabel ini berasal dari data uji coba. Keduanya **tidak boleh masuk 400 sampel pelabelan**, karena jawabannya sudah tertulis di sini.

## Larangan saat melabeli

- Jangan melihat tanggal, kurs, prediksi model, atau skor kamus.
- Jangan berdiskusi dengan pelabel kedua sebelum keduanya selesai.
- Jangan menyamakan kritik kepada pemerintah dengan judul di luar topik. Jika kaitannya kondisi rupiah, tetap dilabeli.

## Cara memakai `kamus_sentimen.csv`

Kamus adalah **model pembanding dan alat penjelasan**, bukan pengganti label manusia.

- Cocokkan istilah terpanjang lebih dulu, supaya "ga becus" tidak terbaca sebagai "ga" saja.
- Kelas `negasi` membalik bobot jika muncul maksimal 2 kata sebelum istilah.
- Jumlah bobot di atas 0 berarti positif, di bawah 0 berarti negatif, dan 0 berarti netral.
- Kelas `penguat` ("banget", "makin", "sangat") tidak mengubah skor.
- Kategori "kejatuhan kurs bernada keras" ("anjlok", "ambruk", "rontok") berbobot -2. Jika yang jatuh adalah dolar ("dolar anjlok", "dolar as ambruk"), bobotnya tetap 0, karena itu bukan kabar buruk bagi rupiah.
- Istilah kelas `ambigu` tidak diberi bobot. Tandai judulnya untuk diperiksa.
- Kamus boleh ditambah hanya dari 250 data pengembangan, **tidak boleh** dari 150 data uji. Catat setiap perubahan di `PROGRES.md`.
