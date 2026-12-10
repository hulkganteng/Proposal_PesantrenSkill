#!/usr/bin/env python3
"""Buat workbook input kosong untuk diisi dari data lembaga.

Pemakaian: python3 buat_template_input.py keluaran.xlsx
"""
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

INFO = [
    ("jenis_bantuan", "", "BPPDGS atau BOP (BOSDA Madin ditulis BPPDGS)"),
    ("mode", "", "proposal atau lpj"),
    ("nama_lembaga", "", "Nama lengkap lembaga sesuai izin operasional"),
    ("jenjang", "", "Ula, Wustho, TPQ, Madin, Ponpes, dll."),
    ("tahun_anggaran", "", "Contoh: 2026"),
    ("tahap", "", "I atau II untuk BPPDGS; kosongkan untuk BOP"),
    ("sumber_dana", "", "APBD Provinsi / APBD Kabupaten"),
    ("bulan_awal", "", "Angka bulan awal periode (1 sampai 12)"),
    ("bulan_akhir", "", "Angka bulan akhir periode (1 sampai 12)"),
    ("tanggal_cair", "", "Tanggal dana diambil di bank (LPJ)"),
    ("tanggal_surat", "", "Tanggal surat permohonan (proposal) atau surat pengantar LPJ"),
    ("jumlah_santri", "", "Kuota santri penerima"),
    ("satuan_santri", "", "Rp per santri per bulan (BPPDGS) atau per tahun (BOP)"),
    ("jumlah_bulan", "", "6 untuk satu tahap BPPDGS; 1 bila satuan sudah per tahun"),
    ("jumlah_guru", "", "Kuota guru penerima (0 bila tidak ada)"),
    ("satuan_guru", "", "Rp per guru per bulan"),
    ("pagu_total", "", "Total dana yang diajukan atau cair untuk periode ini"),
    ("batas_usia_santri", "", "Contoh: Ula 15, Wustho 19; kosongkan bila tidak diatur"),
    ("min_jam_guru", "", "Jam mengajar minimal per minggu, contoh 18"),
    ("maks_persen_honor", "", "BOP: batas honor dari total, contoh 80"),
    ("ambang_materai", "", "Nilai kuitansi yang wajib bermaterai, contoh 5000000"),
    ("ambang_pajak", "", "Nilai belanja yang kena pajak, contoh 2000000"),
    ("terbilang_total", "", "Terbilang total seperti yang tertulis di surat (opsional)"),
]

TABEL = {
    "RAB": ["tahap", "komponen", "huruf", "uraian", "volume", "satuan", "harga", "jumlah", "jenis"],
    "BUKTI": ["no", "komponen", "uraian", "toko", "tanggal nota", "tanggal kuitansi",
              "tanggal lunas", "volume", "harga", "jumlah"],
    "HONOR": ["bulan", "nama guru", "jumlah", "tanggal tanda terima", "tanggal lunas", "ttd"],
    "GURU": ["nama", "l/p", "tanggal lahir", "ijazah", "jam per minggu", "mengajar"],
    "SANTRI": ["nama", "l/p", "tanggal lahir", "nomor induk", "kelas"],
    "ANGKA_DOKUMEN": ["halaman", "nilai", "terbilang"],
}

CATATAN = {
    "RAB": "jenis: OPERASIONAL, GURU (bantuan guru BPPDGS), atau HONOR (honor pendidik BOP). "
           "Isi jumlah persis seperti yang tertulis di dokumen.",
    "BUKTI": "Satu baris per nota. Komponen harus sama persis dengan kolom komponen di RAB.",
    "HONOR": "Satu baris per guru per bulan. bulan: angka 1 sampai 12. ttd: Y bila sudah ditandatangani.",
    "GURU": "ijazah: SD/SMP/SMA/MA/D2/S1, dll.",
    "SANTRI": "Tanggal lahir dipakai untuk cek batas usia.",
    "ANGKA_DOKUMEN": "Total yang tertulis di tiap halaman: sampul, surat, laporan, BKU, dll.",
}

KEPALA = Font(bold=True, color="FFFFFF")
ISI = PatternFill("solid", fgColor="1F4E78")


def buat(path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "INFO"
    ws.append(["kunci", "nilai", "keterangan"])
    for baris in INFO:
        ws.append(list(baris))
    for c in ws[1]:
        c.font, c.fill = KEPALA, ISI
    ws.column_dimensions["A"].width = 22
    ws.column_dimensions["B"].width = 28
    ws.column_dimensions["C"].width = 70
    dv = DataValidation(type="list", formula1='"BPPDGS,BOP"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add("B2")
    dv2 = DataValidation(type="list", formula1='"proposal,lpj"', allow_blank=True)
    ws.add_data_validation(dv2)
    dv2.add("B3")

    for nama, kolom in TABEL.items():
        s = wb.create_sheet(nama)
        s.append(kolom)
        for c in s[1]:
            c.font, c.fill = KEPALA, ISI
            c.alignment = Alignment(wrap_text=True)
        for i in range(1, len(kolom) + 1):
            s.column_dimensions[openpyxl.utils.get_column_letter(i)].width = 18
        s.cell(row=1, column=len(kolom) + 2, value=CATATAN[nama]).font = Font(italic=True, color="808080")
        if nama == "RAB":
            dv = DataValidation(type="list", formula1='"OPERASIONAL,GURU,HONOR"', allow_blank=True)
            s.add_data_validation(dv)
            dv.add("I2:I500")
    wb.save(path)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    buat(sys.argv[1])
    print(f"Template input dibuat: {sys.argv[1]}")
