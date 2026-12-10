# Katalog Alasan Berkas Dikembalikan

Daftar ini disusun dari pola kesalahan yang berulang di proposal dan LPJ bantuan madrasah diniyah, TPQ, dan pondok pesantren. Setiap butir memuat gejala, cara menemukannya, dan perbaikannya. Kode di kolom kiri dipakai saat melapor ke pengguna.

## A. Angka

| Kode | Gejala | Cara menemukan | Perbaikan |
|---|---|---|---|
| A1 | Volume x harga tidak sama dengan jumlah | `periksa_lpj.py` baris RAB/BUKTI | Hitung ulang dari nota; jangan ubah nilai nota |
| A2 | Total RAB tidak sama dengan pagu | Total RAB vs `pagu_total` | Ubah volume atau harga sampai tepat sama |
| A3 | Total surat permohonan tidak sama dengan jumlah tahap | Rincian Tahap I + Tahap II | Hitung ulang di surat |
| A4 | Dana santri dipakai untuk honor, atau sebaliknya | Operasional vs santri x satuan x bulan | Pisahkan pos A dan B |
| A5 | Terbilang salah | `terbilang.py` | Ganti dengan hasil skrip |
| A6 | Angka berbeda antarhalaman (sampul, surat, laporan, BKU) | Sheet ANGKA_DOKUMEN | Samakan semuanya dengan pagu |
| A7 | Saldo akhir BKU tidak nol | Sheet REKAP dari `buat_bku.py` | Lengkapi bukti atau catat sisa dana sesuai juknis |
| A8 | Honor BOP lebih dari batas persen | Persentase honor di RAB BOP | Geser ke operasional |
| A9 | Galat rumus Excel (#REF!, #VALUE!) | Buka file, hitung ulang | Bangun ulang dengan rumus yang benar |

## B. Tanggal

| Kode | Gejala | Perbaikan |
|---|---|---|
| B1 | Tanggal yang tidak ada (31 September, 31 Juni, 31 November, 29 Februari bukan kabisat) | Ganti dengan tanggal nyata dari nota |
| B2 | Nota di luar periode tahap | Pindahkan ke LPJ tahap yang benar atau keluarkan |
| B3 | Lunas dibayar sebelum dana diambil di bank | Lunas paling cepat tanggal pengambilan dana |
| B4 | Lunas mendahului tanggal nota | Tidak mungkin terjadi; cek ulang nota |
| B5 | Surat pengantar LPJ bertanggal sebelum pembayaran terakhir | Tanggal surat sesudah pembayaran terakhir |
| B6 | Tanda terima honor tidak di akhir bulan | Pakai tanggal akhir bulan masing-masing |
| B7 | Surat dalam satu proposal bertanggal berbeda | Samakan dengan surat permohonan |
| B8 | Nomor surat memakai bulan romawi yang tidak sesuai tanggal | Sesuaikan romawi dengan bulan surat |

## C. Bukti belanja

| Kode | Gejala | Perbaikan |
|---|---|---|
| C1 | Nota tanpa nama toko atau stempel | Minta nota pengganti dari toko |
| C2 | Nota dibuat atas nama panitia, pengurus, atau lembaga sendiri | Nota harus dari penjual sungguhan |
| C3 | Semua nota dari satu toko dengan tulisan tangan sama | Belanja sesuai kenyataan; siapkan penjelasan |
| C4 | Nota dan kuitansi bertanggal berbeda | Samakan sesuai transaksi |
| C5 | Kuitansi di atas ambang tanpa materai | Tempel materai asli saat transaksi |
| C6 | Belanja di atas ambang pajak tanpa bukti pajak | Lampirkan bukti setor; jangan memecah nota buatan |
| C7 | Nota ganda (toko, tanggal, nilai sama) | Hapus duplikat |
| C8 | Foto dokumentasi tidak sesuai barang di nota | Foto barang yang dibeli, bukan stok foto |

## D. Kepatuhan juknis

| Kode | Gejala | Perbaikan |
|---|---|---|
| D1 | Seragam, pakaian, sepatu, atau barang pribadi | Hapus; ganti buku, ATK, alat peraga |
| D2 | Pembelian materai dimasukkan sebagai belanja | Keluarkan dari laporan |
| D3 | Rehab atau bangun gedung | Keluarkan |
| D4 | Perayaan hari besar di BPPDGS | Keluarkan; untuk BOP cek juknis |
| D5 | Honor panitia penerimaan santri | Keluarkan |
| D6 | Konsumsi tanpa undangan, daftar hadir, notulen, foto | Lengkapi atau ganti pos |
| D7 | Pos LPJ tidak ada di RAB proposal | Samakan dengan RAB atau beri penjelasan pergeseran |
| D8 | Barang modal (laptop, printer) tanpa izin juknis | Cek juknis; catat sebagai inventaris |

## E. Penerima

| Kode | Gejala | Perbaikan |
|---|---|---|
| E1 | Guru mengajar kurang dari jam minimal | Ganti guru yang memenuhi syarat |
| E2 | Kualifikasi guru di bawah syarat | Cek juknis; ganti bila perlu |
| E3 | Guru menerima honor rutin dari pemerintah | Keluarkan dari daftar penerima |
| E4 | Jumlah guru atau santri tidak sama dengan kuota | Samakan dengan kuota |
| E5 | Santri lewat batas usia | Ganti santri yang memenuhi syarat |
| E6 | Nama dobel | Hapus duplikat |
| E7 | Nama guru ditulis berbeda di halaman berbeda | Samakan ejaan dan gelar |
| E8 | Tanda tangan guru kosong di tanda terima | Minta tanda tangan sebelum diserahkan |

## F. Administrasi

| Kode | Gejala | Perbaikan |
|---|---|---|
| F1 | Sisa salin-tempel tahun atau tahap lalu | Cari tahun, tahap, dan sumber dana lama di seluruh dokumen |
| F2 | Sampul LPJ bertuliskan "Proposal" | Ganti judul sampul |
| F3 | Nama lembaga, NSDT, alamat berbeda antarhalaman | Samakan dengan izin operasional |
| F4 | Surat pernyataan tanpa materai asli | Tempel materai asli dan tanda tangan basah |
| F5 | Lampiran kurang (rekening, KTP, SK, izin, foto) | Cocokkan dengan daftar lampiran di surat |
| F6 | Izin operasional kedaluwarsa | Perpanjang sebelum mengajukan |
| F7 | Rekening bukan atas nama lembaga | Buka rekening atas nama lembaga |
| F8 | Jumlah rangkap kurang | Ikuti juknis |
