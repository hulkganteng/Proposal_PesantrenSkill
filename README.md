# Skill Proposal dan LPJ Bantuan Pendidikan (Anti-Tolak)

Skill Claude untuk menyusun, memeriksa, dan memperbaiki proposal pengajuan dan laporan pertanggungjawaban (LPJ) dana hibah pendidikan daerah. Dipakai untuk madrasah diniyah takmiliyah (Ula/Awwaliyah dan Wustho), TPQ/TPA, pondok pesantren, dan guru swasta.

Jenis bantuan yang dicakup:

- BPPDGS (Bantuan Penyelenggaraan Pendidikan Diniyah dan Guru Swasta) atau BOSDA Madin, dua tahap per tahun
- BOP (Bantuan Operasional Penyelenggaraan) TPA/TPQ/Madin dan Pondok Pesantren, satu kali per tahun

Repo ini tidak berisi data lembaga mana pun. Nama, NIK, guru, santri, dan angka selalu diminta dari pengguna saat skill dipakai.

## Yang membuatnya anti-tolak

Sebelum berkas dicetak, skrip `periksa_lpj.py` memeriksa lebih dari 40 penyebab berkas dikembalikan, antara lain:

- hitungan volume x harga, total RAB vs pagu, dana santri vs dana guru, batas persen honor BOP
- tanggal yang tidak ada di kalender (31 September), nota di luar periode, lunas sebelum dana cair
- toko yang ternyata panitia sendiri, nota ganda, semua nota dari satu toko
- materai dan pajak sesuai ambang
- tanda terima guru per bulan yang belum lengkap atau belum ditandatangani
- jam mengajar dan ijazah guru, usia santri, kuota, nama dobel
- angka yang berbeda antarhalaman dan terbilang yang salah
- belanja yang dilarang juknis (seragam, materai, rehab gedung, hadiah, perayaan di BPPDGS)

Hasilnya laporan bertingkat KRITIS / PERINGATAN / INFO dengan saran perbaikan. Berkas baru disebut siap bila KRITIS nol.

## Isi repo

| Berkas | Fungsi |
|---|---|
| `SKILL.md` | Instruksi utama skill untuk Claude |
| `scripts/periksa_lpj.py` | Gerbang anti-tolak |
| `scripts/buat_bku.py` | BKU dan BKP per bulan dengan rumus dan rekap saldo nol |
| `scripts/terbilang.py` | Angka ke terbilang rupiah dan cek terbilang |
| `scripts/buat_template_input.py` | Membuat workbook input kosong |
| `scripts/data_input.py` | Pembaca workbook input (dipakai skrip lain) |
| `templates/input-data.xlsx` | Workbook input: INFO, RAB, BUKTI, HONOR, GURU, SANTRI, ANGKA_DOKUMEN |
| `templates/kerangka-proposal.md` | Urutan halaman proposal |
| `templates/kerangka-lpj.md` | Urutan halaman LPJ |
| `templates/*.csv` | Bentuk tabel RAB, Format 2/3, BKU, BKP, daftar bukti |
| `templates/daftar-periksa.md` | Daftar periksa manual |
| `references/alasan-penolakan.md` | Katalog alasan penolakan berkode |
| `references/simulasi-penilik.md` | Pemeriksaan akhir dari sudut pandang penilik |
| `references/kalimat-baku.md` | Kalimat surat bila tidak ada contoh dinas |

## Cara memakai sebagai skill

Unggah folder ini sebagai skill di Claude (`SKILL.md` ada di akar folder). Lalu tulis permintaan seperti:

- "Buatkan proposal BPPDGS Madin Wustho tahun 2027"
- "Susun LPJ BOP Pondok Pesantren tahun 2026, ini notanya"
- "Cek LPJ ini sebelum saya serahkan ke penilik"
- "LPJ saya dikembalikan, tolong cari kenapa"

## Cara memakai skrip tanpa Claude

```
pip install openpyxl
python3 scripts/buat_template_input.py input.xlsx      # buat workbook kosong
# isi input.xlsx
python3 scripts/periksa_lpj.py input.xlsx               # cek, hasil di hasil-periksa.md
python3 scripts/buat_bku.py input.xlsx bku.xlsx         # buat BKU/BKP
python3 scripts/terbilang.py 4200000                    # Empat juta dua ratus ribu rupiah
```

## Catatan penting

Satuan biaya, ambang materai dan pajak, batas usia santri, dan urutan sumber dana per tahap berubah setiap tahun dan berbeda antardaerah. Isi angka-angka itu di sheet INFO sesuai juknis terbaru dari dinas setempat. Skrip memeriksa konsistensi dan pola umum; keputusan akhir tetap pada juknis resmi dan nota asli.
