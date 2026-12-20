# PANDUAN PELABELAN SENTIMEN

Dipakai oleh Ilham dan pelabel kedua. Yang dinilai adalah **sikap penulis terhadap kondisi rupiah dan dampaknya**, bukan dukungan terhadap tokoh atau partai.

## Urutan menilai

Jawab berurutan, berhenti di jawaban "ya" pertama.

1. **Di luar topik?** Bukan tentang rupiah terhadap dolar AS, atau promosi. Beri `buang`.
2. **Ada sindiran atau sarkasme?** Nilai maksudnya, bukan kata-katanya. Biasanya `negatif`.
3. **Ada keluhan, kekhawatiran, kemarahan, atau kritik?** Beri `negatif`.
4. **Ada optimisme, rasa syukur, atau apresiasi?** Beri `positif`.
5. **Hanya informasi, pertanyaan, atau arah kurs?** Beri `netral`.

Jika positif dan negatif sama-sama ada, pilih yang menjadi pesan utama. Jika benar-benar seimbang, beri `netral`. Jika tetap ragu, isi kolom `ragu` dengan `ya`.

## Aturan terpenting: arah kurs bukan sentimen

"Rupiah melemah" dan "dolar naik" adalah **fakta**, jadi labelnya `netral` jika tidak disertai penilaian.

Alasannya: variabel X penelitian ini adalah perubahan kurs. Jika "melemah" otomatis dihitung negatif, sentimen hanya mengulang data kurs, dan korelasinya menjadi tinggi secara semu.

| Tweet | Label | Alasan |
|---|---|---|
| Rupiah melemah ke 16.880 hari ini | netral | Hanya fakta |
| Rupiah ambruk | netral | Kata keras, tetapi tetap hanya arah kurs |
| Rupiah melemah lagi, makin susah hidup | negatif | Ada keluhan |
| Rupiah menguat ke 17.900 | netral | Hanya fakta |
| Alhamdulillah rupiah menguat, semoga terus membaik | positif | Ada rasa syukur |

## Ciri tiap label

| Label | Ciri | Contoh istilah |
|---|---|---|
| Positif | Optimis, lega, bangga, mengapresiasi | optimis, alhamdulillah, lega, bangga, membaik, jangan panik |
| Netral | Informasi, pertanyaan, transaksi, arah kurs | kurs hari ini, ditutup, menurut, berapa, tukar dolar, menguat, melemah |
| Negatif | Khawatir, mengeluh, marah, mengkritik | khawatir, makin susah, serba mahal, muak, gagal, krisis |

## Kasus sulit

| Tweet | Label | Alasan |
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
- Jangan menyamakan kritik kepada pemerintah dengan tweet di luar topik. Jika kaitannya kondisi rupiah, tetap dilabeli.

## Cara memakai `kamus_sentimen.csv`

Kamus adalah **model pembanding dan alat penjelasan**, bukan pengganti label manusia.

- Cocokkan istilah terpanjang lebih dulu, supaya "ga becus" tidak terbaca sebagai "ga" saja.
- Kelas `negasi` membalik bobot jika muncul maksimal 2 kata sebelum istilah.
- Jumlah bobot di atas 0 berarti positif, di bawah 0 berarti negatif, dan 0 berarti netral.
- Kelas `penguat` ("banget", "makin", "sangat") tidak mengubah skor.
- Kategori "kejatuhan kurs bernada keras" ("anjlok", "ambruk", "rontok") berbobot 0, karena kata itu terutama menyatakan arah kurs. Penilaian penulis dibaca dari istilah lain di kalimat yang sama.
- Istilah kelas `ambigu` tidak diberi bobot. Tandai tweetnya untuk diperiksa.
- Kamus boleh ditambah hanya dari 250 data pengembangan, **tidak boleh** dari 150 data uji. Catat setiap perubahan di `PROGRES.md`.
