---
name: lpj-bantuan-pendidikan
description: Menyusun proposal pengajuan dan LPJ dana bantuan pendidikan atau hibah (BPPDGS, BOSDA Madin, BOP TPQ/Madin/Ponpes, dan sejenisnya) dari data mentah, lengkap dengan cek hitungan, tanggal, dan kepatuhan juknis.
---

# Proposal dan LPJ Bantuan Pendidikan

Skill ini menangani satu siklus dana hibah daerah untuk lembaga pendidikan keagamaan dan swasta: madrasah diniyah takmiliyah (Ula/Awwaliyah, Wustho), TPQ/TPA, pondok pesantren, dan guru swasta SD/MI/SMP/MTs.

Dua dokumen utama:

- Proposal (permohonan dana hibah), diajukan sebelum tahun anggaran.
- LPJ/SPJ (laporan pertanggungjawaban), setelah dana cair dan dipakai.

Tanyakan dulu dokumen mana yang diminta. Kalau pengguna membuat LPJ dan proposal tahun itu ada, RAB proposal adalah acuan wajib. Kalau pengguna membuat proposal dan LPJ tahun lalu ada, pakai data guru, santri, dan pola belanjanya sebagai titik awal, lalu minta pengguna memperbarui.

Skill ini tidak menyimpan data lembaga mana pun. Semua nama, NIK, nomor, dan angka datang dari pengguna pada setiap permintaan.

Tujuan utamanya: berkas diterima penilai (penilik/dinas) tanpa dikembalikan. Penyebab berkas dikembalikan hampir selalu sama: angka tidak cocok antarhalaman, LPJ tidak sama dengan RAB proposal, tanggal tidak logis, sisa salin-tempel dari tahun lalu, dan belanja yang dilarang juknis.

Kerangka dan format tabel ada di folder `templates/`. Baca berkas yang relevan sebelum menyusun dokumen.

## 0. Integritas

- Jangan mengarang tanggal nota, nama toko, harga, nama guru, nomor surat, atau tanda tangan. Tanggal dan nominal belanja diambil dari nota asli yang dimiliki pengguna.
- Jangan membuat isi nota atau kuitansi atas nama toko. Nota dan kuitansi ditulis oleh penjual. Skill hanya membuat daftar bukti untuk dicocokkan dan contoh format kosong bila diminta.
- Kalau data asli tidak memenuhi syarat (guru di bawah kualifikasi, santri lewat batas usia, belanja dilarang), laporkan kepada pengguna. Jangan mengubah ijazah, usia, atau jenis belanja agar terlihat lolos.
- NIK dan nomor rekening hanya dimasukkan ke dokumen bila pengguna memberikannya untuk itu. Untuk lampiran fotokopi rekening, cukup halaman pemisah.

## 1. Kenali jenis bantuannya

Tanyakan jenis bantuan, jenjang, tahun anggaran, dan tahap. Lalu minta juknis atau contoh format terbaru dari dinas, karena satuan biaya, sumber dana per tahap, dan aturan berubah tiap tahun. Juknis pengguna selalu menang atas isi skill ini.

Pola yang umum dipakai (contoh, wajib dikonfirmasi):

| | BPPDGS / BOSDA Madin | BOP TPQ/TPA/Madin/Ponpes |
|---|---|---|
| Pencairan | 2 tahap, masing-masing 6 bulan (Tahap I Januari sampai Juni, Tahap II Juli sampai Desember) | 1 kali per tahun |
| Sumber dana | Satu tahap APBD provinsi, satu tahap APBD kabupaten (urutannya bisa bertukar antartahun) | APBD kabupaten |
| Rumus | santri x satuan x 6 bulan, ditambah guru x satuan x 6 bulan | santri x satuan per tahun |
| Contoh satuan yang pernah berlaku | Ula Rp15.000, Wustho Rp25.000 per santri per bulan; guru Rp300.000 per bulan | ditetapkan per santri per tahun oleh dinas |
| Pembagian | Operasional = dana santri; bantuan guru = dana guru (terpisah, tidak boleh dipindah) | Honor pendidik paling banyak 80%, operasional paling sedikit 20% |
| Syarat santri | Batas usia, contoh: Ula maksimal 15 tahun, Wustho maksimal 19 tahun | sesuai juknis |
| Syarat guru | Tidak menerima honor rutin dari pemerintah (atau di atas UMR, sesuai juknis); mengajar minimal 18 JP per minggu; guru swasta formal minimal D2 | sesuai juknis |

Angka ambang (materai, pajak, batas usia, porsi honor) bisa berubah tiap tahun dan tiap daerah. Kalau tidak ada juknis, sebutkan bahwa angkanya perlu dicek.

## 2. Data yang diminta

Minta yang belum ada dalam satu pesan berbentuk daftar. Yang kosong ditulis `[ISI: ...]` di dokumen dan disebut di akhir jawaban.

Lembaga: nama lengkap dan singkatan, jenjang, NSDT/NPSN/NIL, alamat lengkap (jalan, RT/RW, desa, kecamatan, kabupaten), telepon, logo dan kop bila ada, kepala lembaga (nama dan gelar yang konsisten), NIK kepala, bendahara, anggota tim pengelola, pejabat penerima surat (misalnya Bupati cq. Kepala Dinas Pendidikan), pejabat "Mengetahui" bila diminta (misalnya Kasi PD Pontren Kemenag atau UPT/penilik).

Bantuan: jenis, tahun anggaran, tahap, sumber dana, periode bulan, kuota santri dan guru dari pagu, satuan biaya, tanggal pengambilan dana di bank (untuk LPJ), nomor dan tanggal surat.

Guru: nama, L/P, tempat dan tanggal lahir, ijazah terakhir, jam mengajar per minggu, tugas mengajar, alamat.

Santri: nama, tempat dan tanggal lahir, L/P, nomor induk, kelas, nama orang tua, alamat. Biasanya dari file Excel pengguna.

Proposal: rencana belanja per tahap (uraian, volume, perkiraan harga pasar), izin operasional, keberadaan rekening atas nama lembaga.

LPJ: RAB proposal tahun itu, dan untuk setiap nota asli: tanggal nota, nama toko, uraian barang, volume, satuan, harga, jumlah.

Kalau pengguna punya proposal, LPJ tahun lalu, atau contoh dari dinas, baca semuanya dulu dan ikuti format serta istilahnya. LPJ tahun lalu hanya titik awal: perbarui tahun, nama, dan angka di setiap halaman.

## 3. Komponen belanja yang diizinkan

Pakai daftar dari juknis pengguna. Kalau tidak ada, pakai ini sebagai acuan umum lalu minta pengguna memastikan.

BPPDGS/BOSDA Madin (operasional, dari dana santri), tujuh komponen:

1. Pembelian atau pengadaan buku teks pelajaran (menjadi inventaris lembaga, boleh dipinjamkan ke santri).
2. Penerimaan santri baru: administrasi pendaftaran, daftar ulang, penggandaan berkas. Tidak boleh untuk honor panitia.
3. Kegiatan pembelajaran: bahan dan alat bantu ajar, alat peraga, praktik, olahraga, kesenian; pendaftaran dan transport lomba. Tidak boleh untuk honor guru atau instruktur.
4. Penggandaan bahan pembelajaran, surat, soal ujian/ulangan, berkas.
5. Bahan habis pakai untuk administrasi dan pembelajaran.
6. Peningkatan mutu pendidik: pelatihan, KKG/MGMP, hanya transport dan konsumsi.
7. Operasional dan manajemen pengelolaan dana: ATK, penggandaan, surat-menyurat, transport bendahara untuk menyampaikan laporan.

BOP (contoh pos yang lazim): kegiatan penilaian ujian, peringatan hari besar keagamaan (bila juknis BOP mengizinkan), buku teks, pengembangan profesi pendidik, pengelolaan satuan pendidikan (ATK, alat kebersihan, penggandaan dan penjilidan laporan), dan tambahan honor pendidik.

Larangan yang umum: disimpan atau dipinjamkan untuk bunga; seragam, pakaian, atau barang pribadi yang bukan inventaris; rehab atau bangun gedung; studi tur, studi banding, bonus, hadiah; iuran kegiatan yang tidak diikuti; perayaan hari besar (untuk BPPDGS); honor panitia penerimaan santri; pembelian materai (tidak bisa di-SPJ-kan).

Pos berisiko: konsumsi. Biasanya kena pajak daerah dan wajib dilengkapi undangan, daftar hadir, notulen, dan foto. Sarankan tidak dimasukkan ke RAB kecuali pengguna siap dengan kelengkapannya.

## 4. Menyusun proposal

Ikuti `templates/kerangka-proposal.md` dan `templates/format-rab.csv`.

Tanggal proposal: ikuti jadwal pengajuan dari dinas. Proposal untuk tahun anggaran N lazim diajukan pada awal tahun N-1 (misalnya Januari sampai Maret), jadi tahun di tanggal surat bisa berbeda dengan tahun anggaran. Semua surat pernyataan, RAB, dan data dalam satu proposal memakai tanggal yang sama dengan surat permohonan. Data santri memakai tahun pelajaran yang sedang berjalan saat proposal dibuat.

Cara menyusun RAB agar LPJ nanti mudah:

- Pilih belanja yang nyata dibutuhkan dan mudah dibuktikan dengan nota: kitab/buku teks, alat tulis, papan tulis, penggandaan soal.
- Jumlah RAB harus tepat sama dengan pagu (tidak kurang, tidak lebih). Sesuaikan volume atau harga dalam batas wajar.
- Pakai satuan yang jelas (buku, eksemplar, lusin, rim, buah), harga satuan yang wajar di pasar setempat, dan huruf urut tanpa loncatan (a, b, c).
- Hindari pos larangan dan pos konsumsi (lihat bagian 3). Kalau pengguna tetap memasukkannya, beri catatan risikonya.
- Untuk BOP, hitung persentase honor dan operasional; tunjukkan hasilnya kepada pengguna.
- Simpan RAB dalam spreadsheet agar mudah dipakai ulang saat LPJ.

## 5. Menyusun LPJ

Ikuti `templates/kerangka-lpj.md`, `format-bku.csv`, `format-bkp.csv`, dan `daftar-bukti.csv`.

Aturan tanggal LPJ (pola umum, konfirmasi ke juknis):

- Tanggal nota dan kuitansi sama, dan berada dalam periode tahap (contoh: Tahap II Juli sampai Desember).
- "Lunas dibayar" untuk belanja atau honor bulan sebelum dana cair diberi tanggal pada atau sesudah pengambilan dana di bank. Untuk bulan sesudah dana cair, tanggal lunas berada di bulan itu sendiri.
- Tanda terima guru bertanggal akhir bulan masing-masing. Kolom tanda tangan guru tidak boleh kosong.
- Surat pengantar dan pernyataan LPJ bertanggal sesudah belanja dan pembayaran honor terakhir.

Aturan nota dan kuitansi (pola umum):

- Asli, ditulis tangan oleh penjual, berstempel toko. Toko harus toko sungguhan yang menjual barangnya, bukan pengurus atau forum lembaga.
- Belanja sebaiknya tidak semuanya di satu toko.
- Kuitansi dengan nilai di atas ambang tertentu (contoh: Rp5.000.000) diberi materai; belanja di atas ambang tertentu (contoh: Rp2.000.000) dikenai pajak. Ambang mengikuti juknis tahun berjalan.

BKU dan BKP:

- Satu sheet per bulan untuk seluruh periode yang diminta; bulan tanpa transaksi ditulis "NIHIL".
- Baris pertama bulan berikutnya adalah "Sisa saldo bulan sebelumnya". Saldo akhir periode nol.
- Uraian pengeluaran memakai nama komponen dan bulan yang benar (jangan menulis bulan dari tahap lain).
- Pakai rumus, bukan angka ketik, dan pastikan tidak ada galat rumus (#REF!, #VALUE!).

## 6. Pemeriksaan sebelum diserahkan

Hitung semua dengan kode (Python), lalu jalankan `templates/daftar-periksa.md` dan laporkan setiap temuan. Jangan diam-diam mengubah angka yang berasal dari nota.

## 7. Format keluaran

- Proposal dan LPJ: buat sebagai dokumen (tipe Docs) kecuali pengguna meminta Word (.docx). Kalau pengguna mengirim berkas .docx/.doc lama dan ingin dilanjutkan, kerjakan dalam format itu.
- RAB, Format 2, Format 3, BKU, BKP, daftar bukti: buat sebagai spreadsheet (tipe Sheets) atau .xlsx bila diminta, satu sheet per bulan untuk BKU/BKP, dengan rumus.
- Bahasa Indonesia baku. Rapikan bahasa surat dengan skill penulisan Bahasa Indonesia yang tersedia, tetapi jangan mengubah istilah dan kalimat baku dari contoh dinas (terutama isi surat pernyataan).
- Sediakan tempat kosong untuk tanda tangan, stempel, dan materai. Jangan menempel gambar tanda tangan.
- Halaman yang hanya berisi fotokopi (nota, rekening, KTP, SK, izin) dibuat sebagai halaman pemisah berjudul.

## 8. Penutup jawaban

Sampaikan singkat:

- dokumen yang dibuat
- daftar `[ISI: ...]` yang masih kosong
- hasil pemeriksaan: selisih angka, tanggal janggal, ketidakcocokan antarhalaman, dan pos yang berisiko melanggar juknis
- berkas fisik yang perlu disiapkan sendiri: nota dan kuitansi asli, materai, fotokopi rekening dan saldo, foto, KTP, SK, izin operasional
- jumlah rangkap sesuai juknis (contoh pola lama: satu bendel asli dan satu bendel fotokopi)

Ingatkan bahwa berkas akhir tetap harus dicocokkan dengan nota asli dan juknis resmi dari dinas setempat.
