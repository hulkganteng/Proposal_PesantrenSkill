#!/usr/bin/env python3
"""Susun Buku Kas Umum (BKU) dan Buku Kas Pembantu (BKP) per bulan dari workbook input.

Setiap bulan periode mendapat satu sheet BKU dan satu sheet BKP dengan rumus Excel,
saldo dibawa ke bulan berikutnya, bulan tanpa transaksi ditulis NIHIL,
dan sheet REKAP menunjukkan saldo akhir (harus nol).

Pemakaian:
  python3 buat_bku.py input.xlsx keluaran-bku.xlsx
"""
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data_input import NAMA_BULAN, akhir_bulan, ambil, angka, baca, parse_tanggal  # noqa: E402

TIPIS = Side(style="thin", color="000000")
KOTAK = Border(left=TIPIS, right=TIPIS, top=TIPIS, bottom=TIPIS)
TEBAL = Font(bold=True)
ABU = PatternFill("solid", fgColor="D9D9D9")
RP = '#,##0;[Red]-#,##0;"-"'


def transaksi(d):
    info = d["INFO"]
    jenis = str(info.get("jenis_bantuan") or "").upper()
    tahap = str(info.get("tahap") or "").strip()
    th = int(angka(info.get("tahun_anggaran")))
    nama_bantuan = f"{jenis} {('Tahap ' + tahap) if tahap else ''}".strip()
    trx = []
    tc = parse_tanggal(info.get("tanggal_cair"))
    pagu = angka(info.get("pagu_total")) or 0
    if tc:
        trx.append({"tgl": tc, "uraian": f"Penerimaan dana {nama_bantuan} tahun {th}",
                    "masuk": pagu, "keluar": 0, "bukti": "Rek. Koran", "pos": "PENERIMAAN"})
    for r in d["BUKTI"]:
        tl = parse_tanggal(ambil(r, "tanggal lunas") or ambil(r, "tanggal nota"))
        tn = parse_tanggal(ambil(r, "tanggal nota"))
        vol, hrg, jml = angka(ambil(r, "volume")), angka(ambil(r, "harga")), angka(ambil(r, "jumlah"))
        if jml is None and vol is not None and hrg is not None:
            jml = vol * hrg
        bln = NAMA_BULAN[tn.month] if tn else ""
        trx.append({"tgl": tl, "uraian": f"{ambil(r, 'komponen') or ''}: {ambil(r, 'uraian') or ''} ({bln})",
                    "masuk": 0, "keluar": jml or 0, "bukti": f"BKT-{ambil(r, 'no') or r['_baris']}",
                    "pos": str(ambil(r, "komponen") or "Operasional")})
    honor_bulan = {}
    for r in d["HONOR"]:
        bln = int(angka(ambil(r, "bulan")) or 0)
        tl = parse_tanggal(ambil(r, "tanggal lunas"))
        k = (bln, tl)
        honor_bulan.setdefault(k, 0)
        honor_bulan[k] += angka(ambil(r, "jumlah")) or 0
    label_honor = "Bantuan guru" if jenis == "BPPDGS" else "Honor pendidik"
    for (bln, tl), jml in sorted(honor_bulan.items(), key=lambda x: (x[0][1] or akhir_bulan(th, 12), x[0][0])):
        trx.append({"tgl": tl, "uraian": f"{label_honor} bulan {NAMA_BULAN[bln]} {th}",
                    "masuk": 0, "keluar": jml, "bukti": f"TT-{bln:02d}", "pos": label_honor})
    trx = [t for t in trx if t["tgl"]]
    trx.sort(key=lambda t: (t["tgl"], 0 if t["masuk"] else 1))
    return trx, th


def _judul(ws, teks, sub, lebar):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=lebar)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=lebar)
    ws["A1"], ws["A2"] = teks, sub
    for c in ("A1", "A2"):
        ws[c].font = Font(bold=True, size=12)
        ws[c].alignment = Alignment(horizontal="center")


def _kepala(ws, row, kolom):
    for i, k in enumerate(kolom, 1):
        c = ws.cell(row=row, column=i, value=k)
        c.font, c.fill, c.border = TEBAL, ABU, KOTAK
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def buat(path_in, path_out):
    d = baca(path_in)
    info = d["INFO"]
    trx, th = transaksi(d)
    b0 = int(angka(info.get("bulan_awal")) or 1)
    b1 = int(angka(info.get("bulan_akhir")) or 12)
    bulan_trx = [t["tgl"].month for t in trx if t["tgl"].year == th]
    if bulan_trx:
        b1 = max(b1, max(bulan_trx))
    lembaga = info.get("nama_lembaga") or "[ISI: nama lembaga]"
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    rekap = []
    saldo_sebelum = {"BKU": None, "BKP": None}

    for bln in range(b0, b1 + 1):
        isi = [t for t in trx if t["tgl"].year == th and t["tgl"].month == bln]
        sub = f"{lembaga} | Bulan {NAMA_BULAN[bln]} {th}"

        # BKU
        ws = wb.create_sheet(f"BKU {NAMA_BULAN[bln][:3]}")
        _judul(ws, "BUKU KAS UMUM", sub, 7)
        _kepala(ws, 4, ["No", "Tanggal", "No Bukti", "Uraian", "Penerimaan", "Pengeluaran", "Saldo"])
        r = 5
        ws.cell(r, 1, 1)
        ws.cell(r, 4, "Sisa saldo bulan sebelumnya")
        ws.cell(r, 5, 0)
        ws.cell(r, 6, 0)
        ws.cell(r, 7, f"=E{r}-F{r}")
        r += 1
        if not isi:
            ws.cell(r, 1, 2)
            ws.cell(r, 4, "NIHIL")
            ws.cell(r, 5, 0)
            ws.cell(r, 6, 0)
            ws.cell(r, 7, f"=G{r - 1}+E{r}-F{r}")
            r += 1
        for n, t in enumerate(isi, 2):
            ws.cell(r, 1, n)
            ws.cell(r, 2, t["tgl"]).number_format = "DD-MM-YYYY"
            ws.cell(r, 3, t["bukti"])
            ws.cell(r, 4, t["uraian"])
            ws.cell(r, 5, t["masuk"])
            ws.cell(r, 6, t["keluar"])
            ws.cell(r, 7, f"=G{r - 1}+E{r}-F{r}")
            r += 1
        ws.cell(r, 4, "JUMLAH").font = TEBAL
        ws.cell(r, 5, f"=SUM(E5:E{r - 1})").font = TEBAL
        ws.cell(r, 6, f"=SUM(F5:F{r - 1})").font = TEBAL
        ws.cell(r, 7, f"=E{r}-F{r}").font = TEBAL
        akhir = r
        # isi referensi saldo bulan lalu yang menunggu baris akhir
        if saldo_sebelum["BKU"]:
            prev, prev_akhir = saldo_sebelum["BKU"]
            ws.cell(5, 5, f"='{prev}'!G{prev_akhir}")
        for row in ws.iter_rows(min_row=5, max_row=akhir, max_col=7):
            for c in row:
                c.border = KOTAK
                if c.column >= 5:
                    c.number_format = RP
        for col, w in zip("ABCDEFG", (5, 12, 11, 52, 15, 15, 15)):
            ws.column_dimensions[col].width = w
        ttd = akhir + 2
        ws.cell(ttd, 5, f"[ISI: tempat], {akhir_bulan(th, bln):%d} {NAMA_BULAN[bln]} {th}")
        ws.cell(ttd + 1, 1, "Mengetahui, Kepala")
        ws.cell(ttd + 1, 5, "Bendahara")
        ws.cell(ttd + 5, 1, "[ISI: nama kepala]")
        ws.cell(ttd + 5, 5, "[ISI: nama bendahara]")
        saldo_sebelum["BKU"] = (ws.title, akhir)

        # BKP: hanya pengeluaran per pos
        wp = wb.create_sheet(f"BKP {NAMA_BULAN[bln][:3]}")
        _judul(wp, "BUKU KAS PEMBANTU", sub, 7)
        _kepala(wp, 4, ["No", "Tanggal", "No Bukti", "Pos/Komponen", "Uraian", "Pengeluaran", "Kumulatif"])
        r = 5
        keluar = [t for t in isi if t["keluar"]]
        if not keluar:
            wp.cell(r, 1, 1)
            wp.cell(r, 5, "NIHIL")
            wp.cell(r, 6, 0)
            wp.cell(r, 7, f"=F{r}")
            r += 1
        for n, t in enumerate(keluar, 1):
            wp.cell(r, 1, n)
            wp.cell(r, 2, t["tgl"]).number_format = "DD-MM-YYYY"
            wp.cell(r, 3, t["bukti"])
            wp.cell(r, 4, t["pos"])
            wp.cell(r, 5, t["uraian"])
            wp.cell(r, 6, t["keluar"])
            wp.cell(r, 7, f"=F{r}" if r == 5 else f"=G{r - 1}+F{r}")
            r += 1
        wp.cell(r, 5, "JUMLAH").font = TEBAL
        wp.cell(r, 6, f"=SUM(F5:F{r - 1})").font = TEBAL
        for row in wp.iter_rows(min_row=5, max_row=r, max_col=7):
            for c in row:
                c.border = KOTAK
                if c.column >= 6:
                    c.number_format = RP
        for col, w in zip("ABCDEFG", (5, 12, 11, 30, 48, 15, 15)):
            wp.column_dimensions[col].width = w
        rekap.append((NAMA_BULAN[bln], ws.title, akhir))

    wr = wb.create_sheet("REKAP", 0)
    _judul(wr, "REKAP BUKU KAS", f"{lembaga} | Tahun {th}", 5)
    _kepala(wr, 4, ["Bulan", "Penerimaan", "Pengeluaran", "Saldo akhir", "Status"])
    r = 5
    for nama, sheet, akhir in rekap:
        wr.cell(r, 1, nama)
        wr.cell(r, 2, f"=SUM('{sheet}'!E6:E{akhir - 1})")
        wr.cell(r, 3, f"='{sheet}'!F{akhir}")
        wr.cell(r, 4, f"='{sheet}'!G{akhir}")
        r += 1
    wr.cell(r, 1, "TOTAL").font = TEBAL
    wr.cell(r, 2, f"=SUM(B5:B{r - 1})").font = TEBAL
    wr.cell(r, 3, f"=SUM(C5:C{r - 1})").font = TEBAL
    wr.cell(r, 4, f"=D{r - 1}").font = TEBAL
    wr.cell(r, 5, f'=IF(ABS(D{r})<1,"SALDO NOL - OK","SALDO BELUM NOL")').font = TEBAL
    for row in wr.iter_rows(min_row=5, max_row=r, max_col=5):
        for c in row:
            c.border = KOTAK
            if 2 <= c.column <= 4:
                c.number_format = RP
    for col, w in zip("ABCDE", (14, 16, 16, 16, 22)):
        wr.column_dimensions[col].width = w
    wb.save(path_out)
    return path_out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    print(f"BKU/BKP dibuat: {buat(sys.argv[1], sys.argv[2])}")
