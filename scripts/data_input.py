"""Pembaca workbook input (templates/input-data.xlsx) dipakai bersama oleh skrip lain.

Sheet yang dikenali: INFO, RAB, BUKTI, HONOR, GURU, SANTRI, ANGKA_DOKUMEN.
Sheet yang tidak ada dianggap kosong.
"""
import calendar
import datetime as dt
import re

import openpyxl

BULAN = {
    "januari": 1, "jan": 1, "februari": 2, "pebruari": 2, "feb": 2, "maret": 3, "mar": 3,
    "april": 4, "apr": 4, "mei": 5, "juni": 6, "jun": 6, "juli": 7, "jul": 7,
    "agustus": 8, "agu": 8, "agt": 8, "ags": 8, "september": 9, "sep": 9, "sept": 9,
    "oktober": 10, "okt": 10, "november": 11, "nov": 11, "nopember": 11,
    "desember": 12, "des": 12,
}
NAMA_BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
              "Agustus", "September", "Oktober", "November", "Desember"]


class TanggalTidakValid(ValueError):
    pass


def parse_tanggal(v):
    """Kembalikan date, None bila kosong, atau lempar TanggalTidakValid."""
    if v is None or (isinstance(v, str) and not v.strip()):
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    s = str(v).strip().lower()
    s = re.sub(r"\s+", " ", s)
    m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", s)
    if m:
        y, mo, d = map(int, m.groups())
    else:
        m = re.match(r"^(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})$", s)
        if m:
            d, mo, y = map(int, m.groups())
        else:
            m = re.match(r"^(\d{1,2}) ([a-z]+) (\d{4})$", s)
            if not m or m.group(2) not in BULAN:
                raise TanggalTidakValid(f"format tanggal tidak dikenali: {v!r}")
            d, mo, y = int(m.group(1)), BULAN[m.group(2)], int(m.group(3))
    if y < 100:
        y += 2000
    try:
        return dt.date(y, mo, d)
    except ValueError:
        raise TanggalTidakValid(f"tanggal tidak ada di kalender: {v!r}")


def akhir_bulan(tahun, bulan):
    return dt.date(tahun, bulan, calendar.monthrange(tahun, bulan)[1])


def angka(v):
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace("Rp", "").replace("rp", "").replace(" ", "")
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s):
        s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d+(,\d+)?", s):
        s = s.replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def _baca_tabel(ws):
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    kepala = [str(h).strip().lower() if h is not None else "" for h in rows[0]]
    hasil = []
    for i, r in enumerate(rows[1:], start=2):
        if r is None or all(c is None or str(c).strip() == "" for c in r):
            continue
        d = {kepala[j]: r[j] for j in range(min(len(kepala), len(r))) if kepala[j]}
        d["_baris"] = i
        hasil.append(d)
    return hasil


def baca(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    data = {"INFO": {}, "RAB": [], "BUKTI": [], "HONOR": [], "GURU": [],
            "SANTRI": [], "ANGKA_DOKUMEN": []}
    for nama in wb.sheetnames:
        kunci = nama.strip().upper()
        ws = wb[nama]
        if kunci == "INFO":
            for r in ws.iter_rows(min_row=2, values_only=True):
                if r and r[0] is not None and str(r[0]).strip():
                    data["INFO"][str(r[0]).strip().lower()] = r[1] if len(r) > 1 else None
        elif kunci in data:
            data[kunci] = _baca_tabel(ws)
    return data


def ambil(row, *nama):
    for n in nama:
        if n in row and row[n] not in (None, ""):
            return row[n]
    return None
