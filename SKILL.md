---
name: lpj-bantuan-pendidikan
description: Menyusun, memeriksa, dan memperbaiki proposal pengajuan dan LPJ dana bantuan pendidikan atau hibah (BPPDGS, BOSDA Madin, BOP TPQ/Madin/Ponpes, dan sejenisnya) agar tidak dikembalikan penilik, lengkap dengan skrip cek hitungan, tanggal, terbilang, BKU/BKP, dan kepatuhan juknis.
---

# Proposal dan LPJ Bantuan Pendidikan (Anti-Tolak)

Skill ini menangani satu siklus dana hibah daerah untuk lembaga pendidikan keagamaan dan swasta: madrasah diniyah takmiliyah (Ula/Awwaliyah, Wustho), TPQ/TPA, pondok pesantren, dan guru swasta SD/MI/SMP/MTs.

Tujuannya satu: berkas diterima penilik/dinas tanpa dikembalikan. Penyebab berkas dikembalikan hampir selalu sama: angka tidak cocok antarhalaman, LPJ berbeda dengan RAB proposal, tanggal tidak logis, sisa salin-tempel tahun lalu, penerima tidak memenuhi syarat, dan belanja yang dilarang juknis. Semua itu bisa dicek dengan mesin sebelum berkas dicetak.

Skill ini tidak menyimpan data lembaga mana pun. Semua nama, NIK, nomor, dan angka datang dari pengguna pada setiap permintaan.

## Isi folder

| Berkas | Kapan dipakai |
|---|---|
| `scripts/buat_template_input.py` | Membuat workbook input kosong (sudah tersedia di `templates/input-data.xlsx`) |
| `scripts/periksa_lpj.py` | Gerbang anti-tolak: cek hitungan, tanggal, penerima, kepatuhan, terbilang |
| `scripts/buat_bku.py` | Menyusun BKU dan BKP per bulan dengan rumus, saldo pindah, rekap saldo nol |
| `scripts/terbilang.py` | Angka ke terbilang rupiah dan cek terbilang yang sudah ditulis |
| `references/alasan-penolakan.md` | Katalog alasan berkas dikembalikan, dengan kode (A1, B3, dst.) |
| `references/simulasi-penilik.md` | Pemeriksaan akhir dari sudut pandang penilik |
| `references/kalimat-baku.md` | Kalimat surat bila tidak ada contoh dari dinas |
| `templates/kerangka-proposal.md`, `templates/kerangka-lpj.md` | Urutan halaman dan isi |
| `templates/*.csv` | Bentuk tabel RAB, Format 2/3, BKU, BKP, daftar bukti |
| `templates/daftar-periksa.md` | Daftar periksa manual untuk hal yang tidak bisa dicek skrip |

Skrip butuh Python 3 dan `openpyxl`. Pasang dengan `pip install openpyxl` bila belum ada.

## 0. Integritas

Skill ini membuat laporan lolos dengan cara membuatnya benar, bukan dengan memoles data.

- Jangan mengarang tanggal nota, nama toko, harga, nama guru, nomor surat, atau tanda tangan. Tanggal dan nominal belanja diambil dari nota asli.
- Jangan membuat isi nota atau kuitansi atas nama toko. Skill hanya membuat daftar bukti untuk dicocokkan.
- Kalau data asli tidak memenuhi syarat (guru di bawah kualifikasi, santri lewat batas usia, belanja dilarang, tanggal lunas sebelum dana cair), laporkan dan tawarkan perbaikan yang jujur: ganti penerima, keluarkan pos, atau minta nota pengganti dari toko. Jangan mengubah ijazah, usia, tanggal, atau jenis belanja agar lolos.
- Jangan memecah satu transaksi menjadi beberapa nota untuk menghindari materai atau pajak.
- NIK dan nomor rekening hanya dimasukkan bila pengguna memberikannya untuk itu.

## 1. Tentukan mode

Tanyakan atau simpulkan dari permintaan:

| Mode | Masukan | Keluaran |
|---|---|---|
| Proposal | Data lembaga, kuota, satuan, rencana belanja | Proposal lengkap + RAB + Format 2/3 |
| LPJ | RAB proposal, nota, honor guru, tanggal cair | LPJ lengkap + BKU/BKP + daftar bukti |
| Audit | Berkas proposal/LPJ yang sudah jadi (docx, doc, xlsx, pdf) | Laporan temuan berkode + berkas perbaikan |

Mode audit dipakai saat pengguna bilang "cek", "periksa", "kenapa ditolak", atau mengirim berkas jadi. Ekstrak semua angka, tanggal, nama, dan pos dari berkas ke `input-data.xlsx`, jalankan gerbang, lalu laporkan temuan sebelum menawarkan perbaikan.

## 2. Kenali jenis bantuannya

Minta juknis atau contoh format terbaru dari dinas. Satuan biaya, sumber dana per tahap, dan aturan berubah tiap tahun. Juknis pengguna selalu menang atas isi skill ini.

Pola yang umum (contoh, wajib dikonfirmasi):

| | BPPDGS / BOSDA Madin | BOP TPQ/TPA/Madin/Ponpes |
|---|---|---|
| Pencairan | 2 tahap, masing-masing 6 bulan (Tahap I Januari sampai Juni, Tahap II Juli sampai Desember) | 1 kali per tahun |
| Sumber dana | Satu tahap APBD provinsi, satu tahap APBD kabupaten (urutannya bisa bertukar) | APBD kabupaten |
| Rumus | santri x satuan x 6 bulan + guru x satuan x 6 bulan | santri x satuan per tahun |
| Contoh satuan yang pernah berlaku | Ula Rp15.000, Wustho Rp25.000 per santri per bulan; guru Rp300.000 per bulan | per santri per tahun dari dinas |
| Pembagian | Operasional = dana santri; bantuan guru = dana guru, tidak boleh dipindah | Honor pendidik paling banyak 80%, operasional paling sedikit 20% |
| Syarat santri | Batas usia, contoh Ula maksimal 15 tahun, Wustho maksimal 19 tahun | sesuai juknis |
| Syarat guru | Tidak menerima honor rutin pemerintah; mengajar minimal 18 JP per minggu; guru swasta formal minimal D2 | sesuai juknis |
| Ambang (contoh) | Materai untuk kuitansi di atas Rp5.000.000; pajak untuk belanja di atas Rp2.000.000 | sama, cek juknis |

Kalau tidak ada juknis, pakai angka contoh dan sebutkan bahwa angkanya perlu dicek.

## 3. Kumpulkan data ke workbook input

Salin `templates/input-data.xlsx` ke folder kerja dan isi dari data pengguna. Workbook ini menjadi satu sumber angka untuk semua halaman, sehingga angka tidak mungkin berbeda antarhalaman.

| Sheet | Isi |
|---|---|
| INFO | jenis bantuan, mode, lembaga, tahun, tahap, periode, tanggal cair, tanggal surat, kuota, satuan, pagu, ambang, batas usia |
| RAB | tahap, komponen, huruf, uraian, volume, satuan, harga, jumlah, jenis (OPERASIONAL/GURU/HONOR) |
| BUKTI | satu baris per nota: komponen, uraian, toko, tanggal nota, kuitansi, lunas, volume, harga, jumlah |
| HONOR | satu baris per guru per bulan: jumlah, tanggal tanda terima, tanggal lunas, ttd |
| GURU | nama, L/P, tanggal lahir, ijazah, jam per minggu, mengajar |
| SANTRI | nama, L/P, tanggal lahir, nomor induk, kelas |
| ANGKA_DOKUMEN | total dan terbilang yang tertulis di tiap halaman (mode audit) |

Minta data yang belum ada dalam satu pesan berbentuk daftar. Data santri dan guru biasanya sudah ada di Excel pengguna; baca dan salin, jangan minta diketik ulang. Yang tetap kosong ditulis `[ISI: ...]` di dokumen.

Data lembaga yang dibutuhkan di dokumen tetapi tidak di workbook: nama lengkap dan singkatan, NSDT/NPSN/NIL, alamat lengkap, telepon, kop, kepala lembaga (nama dan gelar konsisten), NIK kepala, bendahara, tim pengelola, pejabat tujuan surat, pejabat "Mengetahui", nomor surat.

## 4. Komponen belanja yang diizinkan

Pakai daftar dari juknis pengguna. Kalau tidak ada, pakai acuan ini lalu minta pengguna memastikan.

BPPDGS/BOSDA Madin (operasional, dari dana santri), tujuh komponen:

1. Pembelian atau pengadaan buku teks pelajaran (inventaris lembaga, boleh dipinjamkan ke santri).
2. Penerimaan santri baru: administrasi pendaftaran, daftar ulang, penggandaan berkas. Tidak untuk honor panitia.
3. Kegiatan pembelajaran: bahan dan alat bantu ajar, alat peraga, praktik, olahraga, kesenian; pendaftaran dan transport lomba. Tidak untuk honor guru atau instruktur.
4. Penggandaan bahan pembelajaran, surat, soal ujian/ulangan, berkas.
5. Bahan habis pakai untuk administrasi dan pembelajaran.
6. Peningkatan mutu pendidik: pelatihan, KKG/MGMP, hanya transport dan konsumsi.
7. Operasional dan manajemen pengelolaan dana: ATK, penggandaan, surat-menyurat, transport bendahara menyampaikan laporan.

BOP (pos yang lazim): penilaian/ujian, peringatan hari besar keagamaan bila juknis BOP mengizinkan, buku teks, pengembangan profesi pendidik, pengelolaan lembaga (ATK, alat kebersihan, penggandaan dan penjilidan laporan), dan tambahan honor pendidik.

Larangan umum: disimpan atau dipinjamkan untuk bunga; seragam, pakaian, atau barang pribadi; rehab atau bangun gedung; studi tur, studi banding, bonus, hadiah; iuran; perayaan hari besar (BPPDGS); honor panitia penerimaan santri; pembelian materai.

Pos berisiko: konsumsi (pajak daerah, undangan, daftar hadir, notulen, foto), transport (daftar penerima, surat tugas), barang modal (izin juknis, catatan inventaris). `periksa_lpj.py` menandai kata-kata ini otomatis, tetapi tetap baca uraiannya karena pencocokan kata bisa keliru.

## 5. Menyusun proposal

Ikuti `templates/kerangka-proposal.md`. Kalimat surat dari contoh dinas; bila tidak ada, `references/kalimat-baku.md`.

- Tanggal: proposal tahun anggaran N lazim diajukan awal tahun N-1. Semua surat, RAB, dan data dalam satu proposal bertanggal sama dengan surat permohonan. Data santri memakai tahun pelajaran berjalan.
- RAB tepat sama dengan pagu, per tahap dan total. Pilih belanja yang nyata dibutuhkan dan mudah dibuktikan dengan nota: kitab/buku teks, ATK, papan tulis, penggandaan soal.
- Satuan jelas (buku, eksemplar, lusin, rim, buah), harga wajar di pasar setempat, huruf urut tanpa loncatan.
- Hindari pos larangan dan pos berisiko. Kalau pengguna tetap memasukkannya, tulis catatan risikonya.
- BOP: hitung dan tulis persentase honor dan operasional.
- Pikirkan LPJ sejak proposal: setiap pos RAB nanti harus punya nota. Pos yang sulit dibuktikan lebih baik tidak masuk.

## 6. Menyusun LPJ

Ikuti `templates/kerangka-lpj.md`.

Aturan tanggal (pola umum, konfirmasi ke juknis):

- Nota dan kuitansi bertanggal sama dan dalam periode tahap.
- Lunas dibayar tidak boleh sebelum dana diambil di bank dan tidak boleh sebelum tanggal nota. Belanja atau honor bulan sebelum dana cair dilunasi pada atau sesudah tanggal pengambilan. Bulan sesudah dana cair dilunasi di bulan itu.
- Tanda terima guru bertanggal akhir bulan masing-masing, tanda tangan tidak boleh kosong.
- Surat pengantar dan pernyataan LPJ bertanggal sesudah pembayaran terakhir.

Aturan nota: asli, ditulis penjual, berstempel toko sungguhan (bukan panitia atau pengurus), tidak semuanya dari satu toko, materai dan pajak sesuai ambang.

Laporan penggunaan dana mengikuti urutan dan nama pos RAB proposal. Pergeseran antarpos dalam satu komponen diberi penjelasan; pergeseran antara dana santri dan dana guru tidak boleh.

BKU dan BKP dibuat dengan `scripts/buat_bku.py input.xlsx bku.xlsx`. Hasilnya satu sheet per bulan, saldo dibawa ke bulan berikutnya, bulan kosong ditulis NIHIL, dan sheet REKAP menunjukkan status saldo nol. Isi `[ISI: ...]` untuk tempat dan nama penanda tangan.

## 7. Gerbang anti-tolak (wajib)

Jalankan sebelum dokumen apa pun dianggap selesai, dan jalankan lagi setiap kali ada perubahan angka:

```
python3 scripts/periksa_lpj.py input.xlsx --laporan hasil-periksa.md
```

Skrip memeriksa: volume x harga, total RAB vs pagu, dana santri vs dana guru, persen honor BOP, urutan huruf, kata larangan dan berisiko, tanggal yang tidak ada di kalender, nota di luar periode, lunas sebelum dana cair atau sebelum nota, surat LPJ sebelum pembayaran terakhir, toko fiktif atau milik lembaga, nota ganda, konsentrasi satu toko, ambang materai dan pajak, kelengkapan tanda terima per guru per bulan, tanda tangan kosong, jam mengajar dan ijazah guru, kuota guru dan santri, usia santri, nama dobel, angka antarhalaman, terbilang, dan saldo realisasi.

Aturan gerbang:

- KRITIS lebih dari nol: berkas belum boleh disebut siap. Perbaiki atau minta pengguna memutuskan, lalu jalankan ulang.
- PERINGATAN: sampaikan ke pengguna dengan saran; boleh lanjut bila pengguna sudah tahu risikonya.
- INFO: sebutkan singkat bila relevan.

Lalu jalankan `references/simulasi-penilik.md` pada dokumen final dan `templates/daftar-periksa.md` untuk hal yang tidak bisa dicek skrip (ejaan nama, sisa salin-tempel, kalimat baku, lampiran fisik). Rujuk temuan dengan kode dari `references/alasan-penolakan.md`.

Untuk setiap terbilang di dokumen, pakai hasil `scripts/terbilang.py`, jangan menulis terbilang sendiri.

## 8. Format keluaran

- Proposal dan LPJ: dokumen (tipe Docs) kecuali pengguna meminta Word (.docx). Kalau pengguna mengirim .docx/.doc lama dan ingin dilanjutkan, kerjakan dalam format itu.
- RAB, Format 2, Format 3, BKU, BKP, daftar bukti: spreadsheet (tipe Sheets) atau .xlsx bila diminta, dengan rumus, bukan angka ketik.
- Bahasa Indonesia baku. Rapikan bahasa surat dengan skill penulisan Bahasa Indonesia yang tersedia, tetapi jangan mengubah kalimat baku dari contoh dinas.
- Sediakan ruang kosong untuk tanda tangan, stempel, dan materai. Jangan menempel gambar tanda tangan.
- Halaman yang hanya berisi fotokopi (nota, rekening, KTP, SK, izin) dibuat sebagai halaman pemisah berjudul.

## 9. Penutup jawaban

Sampaikan singkat:

- dokumen yang dibuat
- status gerbang: jumlah KRITIS, PERINGATAN, INFO, dan temuan yang masih terbuka dengan kodenya
- daftar `[ISI: ...]` yang masih kosong
- berkas fisik yang disiapkan sendiri: nota dan kuitansi asli, materai, fotokopi rekening dan saldo, foto, KTP, SK, izin operasional, tanda tangan basah
- jumlah rangkap sesuai juknis

Ingatkan bahwa berkas akhir tetap harus dicocokkan dengan nota asli dan juknis resmi dinas setempat.
