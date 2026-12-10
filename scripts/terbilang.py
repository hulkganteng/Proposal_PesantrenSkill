#!/usr/bin/env python3
"""Ubah angka rupiah menjadi kalimat terbilang, atau cocokkan terbilang yang sudah ditulis.

Pemakaian:
  python3 terbilang.py 7350000
  python3 terbilang.py 7350000 --cek "Tujuh juta tiga ratus lima puluh ribu rupiah"
"""
import argparse
import re
import sys

SATUAN = ["", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh",
          "delapan", "sembilan", "sepuluh", "sebelas"]


def _ucap(n: int) -> str:
    if n < 12:
        return SATUAN[n]
    if n < 20:
        return _ucap(n - 10) + " belas"
    if n < 100:
        return (_ucap(n // 10) + " puluh " + _ucap(n % 10)).strip()
    if n < 200:
        return ("seratus " + _ucap(n - 100)).strip()
    if n < 1000:
        return (_ucap(n // 100) + " ratus " + _ucap(n % 100)).strip()
    if n < 2000:
        return ("seribu " + _ucap(n - 1000)).strip()
    if n < 1_000_000:
        return (_ucap(n // 1000) + " ribu " + _ucap(n % 1000)).strip()
    if n < 1_000_000_000:
        return (_ucap(n // 1_000_000) + " juta " + _ucap(n % 1_000_000)).strip()
    if n < 1_000_000_000_000:
        return (_ucap(n // 1_000_000_000) + " miliar " + _ucap(n % 1_000_000_000)).strip()
    return (_ucap(n // 1_000_000_000_000) + " triliun " + _ucap(n % 1_000_000_000_000)).strip()


def terbilang(n: int, rupiah: bool = True) -> str:
    n = int(round(n))
    if n == 0:
        teks = "nol"
    else:
        teks = re.sub(r"\s+", " ", _ucap(abs(n)))
        if n < 0:
            teks = "minus " + teks
    if rupiah:
        teks += " rupiah"
    return teks[0].upper() + teks[1:]


def _normal(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z ]", " ", s)
    s = s.replace("rupiah", " ")
    return re.sub(r"\s+", " ", s).strip()


def cocok(n: int, tertulis: str) -> bool:
    return _normal(terbilang(n)) == _normal(tertulis)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("angka", type=str)
    p.add_argument("--cek", help="terbilang yang tertulis di dokumen")
    a = p.parse_args()
    n = int(re.sub(r"[^0-9-]", "", a.angka))
    benar = terbilang(n)
    print(benar)
    if a.cek is not None:
        if cocok(n, a.cek):
            print("COCOK")
        else:
            print(f"TIDAK COCOK. Tertulis: {a.cek}")
            sys.exit(1)


if __name__ == "__main__":
    main()
