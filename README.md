# Skill Proposal dan LPJ Bantuan Pendidikan

Skill Claude untuk menyusun proposal pengajuan dan laporan pertanggungjawaban (LPJ) dana hibah pendidikan daerah. Dipakai untuk madrasah diniyah takmiliyah (Ula/Awwaliyah dan Wustho), TPQ/TPA, pondok pesantren, dan guru swasta.

Jenis bantuan yang dicakup:

- BPPDGS (Bantuan Penyelenggaraan Pendidikan Diniyah dan Guru Swasta) atau BOSDA Madin, dua tahap per tahun
- BOP (Bantuan Operasional Penyelenggaraan) TPA/TPQ/Madin dan Pondok Pesantren, satu kali per tahun

Repo/folder ini tidak berisi data lembaga mana pun. Nama, NIK, guru, santri, dan angka selalu diminta dari pengguna saat skill dipakai.

## Isi folder

| Berkas | Fungsi |
|---|---|
| `SKILL.md` | Instruksi utama skill untuk Claude |
| `templates/kerangka-proposal.md` | Urutan halaman dan isi proposal permohonan dana hibah |
| `templates/kerangka-lpj.md` | Urutan halaman dan isi LPJ |
| `templates/format-rab.csv` | Tabel rencana anggaran (RAB) per komponen |
| `templates/format-2-santri.csv` | Daftar santri penerima (Format 2) |
| `templates/format-3-guru.csv` | Daftar guru penerima (Format 3) |
| `templates/format-bku.csv` | Buku Kas Umum per bulan |
| `templates/format-bkp.csv` | Buku Kas Pembantu per bulan |
| `templates/daftar-bukti.csv` | Daftar nota dan kuitansi untuk dicocokkan bendahara |
| `templates/daftar-periksa.md` | Daftar periksa sebelum berkas diserahkan |

## Cara memakai

Unggah folder ini sebagai skill di Claude (berkas `SKILL.md` ada di akar folder). Setelah itu cukup tulis permintaan seperti:

- "Buatkan proposal BPPDGS Madin Wustho tahun 2027"
- "Susun LPJ BOP Pondok Pesantren tahun 2026, ini notanya"
- "Cek LPJ ini sebelum saya serahkan ke penilik"

Claude akan menanyakan data yang belum ada, menyusun dokumen, menghitung ulang semua angka, lalu melaporkan selisih atau hal yang berisiko ditolak.

## Catatan penting

Satuan biaya, ambang materai dan pajak, batas usia santri, serta urutan sumber dana per tahap bisa berubah setiap tahun dan berbeda antardaerah. Juknis atau contoh format terbaru dari dinas setempat selalu menjadi acuan utama. Berkas akhir tetap harus dicocokkan dengan nota dan kuitansi asli.
