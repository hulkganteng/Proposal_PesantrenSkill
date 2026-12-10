#!/usr/bin/env python3
"""Pemeriksa anti-tolak untuk proposal dan LPJ dana bantuan pendidikan.

Membaca workbook input (lihat buat_template_input.py), menjalankan pemeriksaan
hitungan, tanggal, konsistensi, dan kepatuhan, lalu menulis laporan temuan.

Pemakaian:
  python3 periksa_lpj.py input.xlsx [--laporan hasil.md]

Kode keluar: 0 bila tidak ada temuan KRITIS, 2 bila ada.
"""
import argparse
import collections
import datetime as dt
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data_input import (NAMA_BULAN, TanggalTidakValid, akhir_bulan, ambil,  # noqa: E402
                        angka, baca, parse_tanggal)
from terbilang import cocok as terbilang_cocok, terbilang  # noqa: E402

KRITIS, PERINGATAN, INFO = "KRITIS", "PERINGATAN", "INFO"

# Kata yang hampir selalu ditolak juknis. Kunci: pola regex, nilai: alasan.
LARANGAN = {
    r"\b(seragam|jubah|baju|kaos|kaus|jas|sarung|kopiah|peci|songkok|jilbab|kerudung|sepatu|sandal)\b":
        "pakaian/barang pribadi, bukan inventaris lembaga",
    r"\b(materai|meterai)\b": "pembelian materai tidak bisa di-SPJ-kan",
    r"\b(rehab|renovasi|pembangunan|membangun|bangun gedung|semen|bata merah|batako|keramik|genteng|pengecoran|pengecatan gedung)\b":
        "rehab atau pembangunan gedung",
    r"\b(studi tur|study tour|studi banding|wisata|rekreasi|piknik|ziarah)\b": "studi tur/studi banding/rekreasi",
    r"\b(bonus|hadiah|doorprize|door prize|thr|tunjangan hari raya|bingkisan|parcel|santunan)\b":
        "bonus atau hadiah",
    r"\b(honor panitia|uang lelah panitia|insentif panitia)\b": "honor panitia",
    r"\b(iuran|sumbangan|donasi|infaq|infak|sedekah)\b": "iuran/sumbangan",
    r"\b(rokok|pulsa pribadi|bensin pribadi)\b": "kebutuhan pribadi",
    r"\b(bunga bank|deposito|pinjaman|dipinjamkan)\b": "dana disimpan atau dipinjamkan",
}
LARANGAN_BPPDGS = {
    r"\b(peringatan|perayaan|maulid|isra|mi'?raj|haul|halal bihalal|pengajian akbar|pawai|hari besar)\b":
        "perayaan hari besar (dilarang di BPPDGS; cek juknis BOP bila BOP)",
}
BERISIKO = {
    r"\b(konsumsi|snack|makan|minum|nasi|kue|jamuan|katering|catering|air mineral|aqua)\b":
        "konsumsi: kena pajak daerah dan wajib undangan, daftar hadir, notulen, foto",
    r"\b(transport|transportasi|uang saku)\b": "transport: wajib daftar penerima dan surat tugas",
    r"\b(laptop|komputer|printer|proyektor|lcd|hp|handphone|tablet|kamera)\b":
        "barang modal: cek apakah juknis mengizinkan dan catat sebagai inventaris",
}
IJAZAH_RENDAH = re.compile(r"\b(sd|mi|smp|mts|sltp|paket a|paket b|tidak sekolah|-)\b", re.I)
IJAZAH_MENENGAH = re.compile(r"\b(sma|ma|smk|slta|paket c|pondok|pesantren|aliyah)\b", re.I)


class Laporan:
    def __init__(self):
        self.temuan = []

    def tambah(self, tingkat, bagian, pesan, saran=""):
        self.temuan.append((tingkat, bagian, pesan, saran))

    def hitung(self, tingkat):
        return sum(1 for t in self.temuan if t[0] == tingkat)

    def markdown(self, info):
        urut = {KRITIS: 0, PERINGATAN: 1, INFO: 2}
        baris = ["# Hasil Pemeriksaan Anti-Tolak", ""]
        baris.append(f"Lembaga: {info.get('nama_lembaga') or '-'}  ")
        baris.append(f"Bantuan: {info.get('jenis_bantuan') or '-'} {info.get('tahap') or ''} "
                     f"tahun {info.get('tahun_anggaran') or '-'} ({info.get('mode') or '-'})  ")
        baris.append(f"Diperiksa: {dt.datetime.now():%d-%m-%Y %H:%M}")
        baris.append("")
        k, p, i = self.hitung(KRITIS), self.hitung(PERINGATAN), self.hitung(INFO)
        status = "SIAP DISERAHKAN" if k == 0 else "BELUM SIAP: perbaiki semua temuan KRITIS"
        baris.append(f"**Status: {status}**  ")
        baris.append(f"KRITIS {k} | PERINGATAN {p} | INFO {i}")
        baris.append("")
        if not self.temuan:
            baris.append("Tidak ada temuan.")
            return "\n".join(baris)
        baris.append("| No | Tingkat | Bagian | Temuan | Saran perbaikan |")
        baris.append("|---|---|---|---|---|")
        for n, (t, b, m, s) in enumerate(sorted(self.temuan, key=lambda x: urut[x[0]]), 1):
            m = str(m).replace("|", "/")
            s = str(s).replace("|", "/")
            baris.append(f"| {n} | {t} | {b} | {m} | {s} |")
        return "\n".join(baris)


def rp(x):
    if x is None:
        return "-"
    tanda = "-" if x < 0 else ""
    return tanda + "Rp" + f"{abs(x):,.0f}".replace(",", ".")


def _tgl(lap, bagian, label, v, wajib=False):
    try:
        d = parse_tanggal(v)
    except TanggalTidakValid as e:
        lap.tambah(KRITIS, bagian, f"{label}: {e}", "Ganti dengan tanggal yang benar-benar ada.")
        return None
    if d is None and wajib:
        lap.tambah(PERINGATAN, bagian, f"{label} kosong.", "Isi tanggalnya.")
    return d


def _cocok_pola(teks, kamus):
    teks = (teks or "").lower()
    return [alasan for pola, alasan in kamus.items() if re.search(pola, teks)]


def periksa_info(d, lap):
    info = d["INFO"]
    jenis = str(info.get("jenis_bantuan") or "").strip().upper()
    mode = str(info.get("mode") or "").strip().lower()
    if jenis not in ("BPPDGS", "BOP"):
        lap.tambah(PERINGATAN, "INFO", f"jenis_bantuan tidak dikenali: {jenis or 'kosong'}",
                   "Isi BPPDGS atau BOP agar pemeriksaan khusus jenis bantuan berjalan.")
    if mode not in ("proposal", "lpj"):
        lap.tambah(PERINGATAN, "INFO", "mode kosong; dianggap lpj.", "Isi proposal atau lpj.")
        mode = "lpj"
    for k in ("nama_lembaga", "tahun_anggaran", "pagu_total"):
        if info.get(k) in (None, ""):
            lap.tambah(KRITIS, "INFO", f"{k} kosong.", "Data ini dipakai di hampir semua halaman.")
    return jenis, mode


def periode(info):
    try:
        th = int(angka(info.get("tahun_anggaran")))
        b0 = int(angka(info.get("bulan_awal")) or 1)
        b1 = int(angka(info.get("bulan_akhir")) or 12)
        return dt.date(th, b0, 1), akhir_bulan(th, b1)
    except (TypeError, ValueError):
        return None, None


def periksa_pagu(d, lap, jenis):
    info = d["INFO"]
    pagu = angka(info.get("pagu_total"))
    ns, ss = angka(info.get("jumlah_santri")), angka(info.get("satuan_santri"))
    nb = angka(info.get("jumlah_bulan")) or 1
    ng, sg = angka(info.get("jumlah_guru")) or 0, angka(info.get("satuan_guru")) or 0
    dana_santri = ns * ss * nb if ns and ss else None
    dana_guru = ng * sg * nb if jenis == "BPPDGS" else 0
    if jenis == "BPPDGS" and dana_santri is not None and pagu is not None:
        hitung = dana_santri + dana_guru
        if abs(hitung - pagu) > 0.5:
            lap.tambah(KRITIS, "PAGU",
                       f"Santri {ns:.0f} x {rp(ss)} x {nb:.0f} + guru {ng:.0f} x {rp(sg)} x {nb:.0f} = "
                       f"{rp(hitung)}, tetapi pagu_total {rp(pagu)}.",
                       "Samakan kuota, satuan, atau pagu dengan surat keputusan/pemberitahuan dinas.")
    if jenis == "BOP" and dana_santri is not None and pagu is not None and abs(dana_santri - pagu) > 0.5:
        lap.tambah(KRITIS, "PAGU", f"Santri {ns:.0f} x {rp(ss)} x {nb:.0f} = {rp(dana_santri)}, "
                   f"tetapi pagu_total {rp(pagu)}.", "Samakan dengan pagu dari dinas.")
    t = info.get("terbilang_total")
    if t and pagu is not None and not terbilang_cocok(int(pagu), str(t)):
        lap.tambah(KRITIS, "TERBILANG", f"Terbilang tertulis \"{t}\" tidak sama dengan {rp(pagu)}.",
                   f"Tulis: {terbilang(int(pagu))}.")
    return pagu, dana_santri, dana_guru


def periksa_rab(d, lap, jenis, pagu, dana_santri, dana_guru):
    rab = d["RAB"]
    if not rab:
        lap.tambah(KRITIS, "RAB", "Sheet RAB kosong.", "RAB proposal wajib menjadi acuan.")
        return {}
    per_komp = collections.OrderedDict()
    per_jenis = collections.defaultdict(float)
    per_tahap = collections.defaultdict(lambda: collections.defaultdict(float))
    huruf_per_komp = collections.defaultdict(list)
    for r in rab:
        b = f"RAB baris {r['_baris']}"
        komp = str(ambil(r, "komponen") or "").strip()
        ur = str(ambil(r, "uraian") or "").strip()
        vol, hrg, jml = angka(ambil(r, "volume")), angka(ambil(r, "harga")), angka(ambil(r, "jumlah"))
        jns = str(ambil(r, "jenis") or "OPERASIONAL").strip().upper()
        tahap = str(ambil(r, "tahap") or "-").strip()
        if vol is not None and hrg is not None:
            hit = vol * hrg
            if jml is None:
                jml = hit
            elif abs(hit - jml) > 0.5:
                lap.tambah(KRITIS, b, f"{ur}: {vol:g} x {rp(hrg)} = {rp(hit)}, tertulis {rp(jml)}.",
                           "Perbaiki volume, harga, atau jumlah.")
        if jml is None:
            lap.tambah(KRITIS, b, f"{ur}: jumlah kosong.", "Isi volume, harga, dan jumlah.")
            continue
        if vol is not None and vol != int(vol) and jns == "OPERASIONAL":
            lap.tambah(PERINGATAN, b, f"{ur}: volume pecahan ({vol:g}).", "Pakai satuan utuh.")
        if hrg is not None and hrg % 100 != 0 and jns == "OPERASIONAL":
            lap.tambah(INFO, b, f"{ur}: harga {rp(hrg)} tidak bulat ratusan.",
                       "Harga pasar lazimnya bulat; pastikan sesuai nota.")
        per_komp.setdefault(komp, 0.0)
        per_komp[komp] += jml
        per_jenis[jns] += jml
        per_tahap[tahap][jns] += jml
        h = str(ambil(r, "huruf") or "").strip().lower().rstrip(".")
        if h:
            huruf_per_komp[(tahap, komp)].append((h, r["_baris"]))
        teks = f"{komp} {ur}"
        for alasan in _cocok_pola(teks, LARANGAN):
            lap.tambah(KRITIS, b, f"\"{ur}\" terdeteksi sebagai {alasan}.", "Hapus atau ganti dengan pos yang diizinkan.")
        if jenis == "BPPDGS":
            for alasan in _cocok_pola(teks, LARANGAN_BPPDGS):
                lap.tambah(KRITIS, b, f"\"{ur}\": {alasan}.", "Hapus dari RAB BPPDGS.")
        for alasan in _cocok_pola(teks, BERISIKO):
            lap.tambah(PERINGATAN, b, f"\"{ur}\": {alasan}.", "Siapkan kelengkapannya atau ganti pos.")
        if jenis == "BPPDGS" and jns == "OPERASIONAL" and re.search(r"\bhonor\b", teks.lower()):
            lap.tambah(KRITIS, b, f"\"{ur}\": honor dibayar dari dana operasional santri.",
                       "Honor guru hanya dari pos bantuan guru.")

    for (tahap, komp), daftar in huruf_per_komp.items():
        hs = [h for h, _ in daftar]
        harap = [chr(ord("a") + i) for i in range(len(hs))]
        if hs != harap:
            lap.tambah(PERINGATAN, f"RAB {komp}", f"Urutan huruf {', '.join(hs)} (seharusnya {', '.join(harap)}).",
                       "Urutkan huruf tanpa loncatan atau dobel.")

    total = sum(per_jenis.values())
    tahap_ada = [t for t in per_tahap if t != "-"]
    if len(tahap_ada) <= 1 and pagu is not None and abs(total - pagu) > 0.5:
        lap.tambah(KRITIS, "RAB", f"Total RAB {rp(total)} tidak sama dengan pagu {rp(pagu)} "
                   f"(selisih {rp(total - pagu)}).", "Sesuaikan volume atau harga sampai tepat sama.")
    if len(tahap_ada) > 1:
        for t, isi in per_tahap.items():
            lap.tambah(INFO, f"RAB tahap {t}", f"Total tahap {t}: {rp(sum(isi.values()))}.",
                       "Cocokkan dengan rincian per tahap di surat permohonan.")
        if pagu is not None and abs(total - pagu) > 0.5:
            lap.tambah(KRITIS, "RAB", f"Jumlah semua tahap {rp(total)} tidak sama dengan pagu {rp(pagu)}.",
                       "Total di surat permohonan harus sama dengan jumlah semua tahap.")
    if jenis == "BPPDGS" and len(tahap_ada) <= 1:
        if dana_santri is not None and abs(per_jenis["OPERASIONAL"] - dana_santri) > 0.5:
            lap.tambah(KRITIS, "RAB", f"Operasional {rp(per_jenis['OPERASIONAL'])} tidak sama dengan dana santri "
                       f"{rp(dana_santri)}.", "Dana santri dan dana guru tidak boleh saling pindah.")
        if dana_guru and abs(per_jenis["GURU"] - dana_guru) > 0.5:
            lap.tambah(KRITIS, "RAB", f"Bantuan guru {rp(per_jenis['GURU'])} tidak sama dengan "
                       f"{rp(dana_guru)}.", "Bantuan guru = jumlah guru x satuan x bulan.")
    if jenis == "BOP" and total:
        maks = angka(d["INFO"].get("maks_persen_honor")) or 80
        persen = per_jenis["HONOR"] / total * 100
        lap.tambah(INFO, "RAB BOP", f"Honor {persen:.1f}% dan operasional {100 - persen:.1f}% dari total.",
                   "Tulis persentase ini di proposal.")
        if persen > maks + 1e-9:
            lap.tambah(KRITIS, "RAB BOP", f"Honor {persen:.1f}% melebihi batas {maks:g}%.",
                       "Pindahkan sebagian honor ke operasional.")
    return per_komp


def periksa_bukti(d, lap, jenis, per_komp_rab, tgl_cair, p0, p1, tgl_surat):
    bukti = d["BUKTI"]
    info = d["INFO"]
    am = angka(info.get("ambang_materai"))
    ap = angka(info.get("ambang_pajak"))
    if not bukti:
        lap.tambah(KRITIS, "BUKTI", "Sheet BUKTI kosong.", "Masukkan setiap nota asli.")
        return []
    per_komp = collections.defaultdict(float)
    per_toko = collections.defaultdict(float)
    semua_lunas = []
    nota_dobel = collections.Counter()
    for r in bukti:
        b = f"BUKTI no {ambil(r, 'no') or r['_baris']}"
        komp = str(ambil(r, "komponen") or "").strip()
        ur = str(ambil(r, "uraian") or "").strip()
        toko = str(ambil(r, "toko") or "").strip()
        vol, hrg, jml = angka(ambil(r, "volume")), angka(ambil(r, "harga")), angka(ambil(r, "jumlah"))
        if vol is not None and hrg is not None:
            hit = vol * hrg
            if jml is None:
                jml = hit
            elif abs(hit - jml) > 0.5:
                lap.tambah(KRITIS, b, f"{ur}: {vol:g} x {rp(hrg)} = {rp(hit)}, tertulis {rp(jml)}.",
                           "Cocokkan dengan nota asli.")
        jml = jml or 0
        per_komp[komp] += jml
        per_toko[toko or "(tanpa nama toko)"] += jml
        if not toko:
            lap.tambah(KRITIS, b, f"{ur}: nama toko kosong.", "Nota harus dari toko yang jelas dan berstempel.")
        elif re.search(r"\b(panitia|pengurus|bendahara|madrasah|madin|pondok|ponpes|tpq|yayasan|forum)\b", toko.lower()):
            lap.tambah(KRITIS, b, f"Toko \"{toko}\" tampak seperti pihak lembaga sendiri.",
                       "Nota harus dari penjual sungguhan.")
        if komp and per_komp_rab and komp not in per_komp_rab:
            lap.tambah(KRITIS, b, f"Komponen \"{komp}\" tidak ada di RAB.", "Pakai nama komponen persis seperti RAB.")
        teks = f"{komp} {ur}"
        for alasan in _cocok_pola(teks, LARANGAN):
            lap.tambah(KRITIS, b, f"\"{ur}\" terdeteksi sebagai {alasan}.", "Belanja ini berisiko ditolak.")
        if jenis == "BPPDGS":
            for alasan in _cocok_pola(teks, LARANGAN_BPPDGS):
                lap.tambah(KRITIS, b, f"\"{ur}\": {alasan}.", "Belanja ini berisiko ditolak.")
        for alasan in _cocok_pola(teks, BERISIKO):
            lap.tambah(PERINGATAN, b, f"\"{ur}\": {alasan}.", "Lengkapi dokumen pendukung.")

        tn = _tgl(lap, b, "tanggal nota", ambil(r, "tanggal nota"), wajib=True)
        tk = _tgl(lap, b, "tanggal kuitansi", ambil(r, "tanggal kuitansi"))
        tl = _tgl(lap, b, "tanggal lunas", ambil(r, "tanggal lunas"), wajib=True)
        if tn:
            nota_dobel[(toko.lower(), tn, jml)] += 1
            if p0 and not (p0 <= tn <= p1):
                lap.tambah(KRITIS, b, f"Tanggal nota {tn:%d-%m-%Y} di luar periode "
                           f"{p0:%d-%m-%Y} sampai {p1:%d-%m-%Y}.", "Belanja harus dalam periode tahap.")
            if tn.weekday() == 4:
                lap.tambah(INFO, b, f"Nota bertanggal hari Jumat ({tn:%d-%m-%Y}).",
                           "Pastikan toko memang buka hari itu.")
        if tn and tk and tn != tk:
            lap.tambah(PERINGATAN, b, f"Tanggal nota {tn:%d-%m-%Y} beda dengan kuitansi {tk:%d-%m-%Y}.",
                       "Nota dan kuitansi lazimnya bertanggal sama.")
        if tl:
            semua_lunas.append(tl)
            if tgl_cair and tl < tgl_cair:
                lap.tambah(KRITIS, b, f"Lunas dibayar {tl:%d-%m-%Y} sebelum dana cair {tgl_cair:%d-%m-%Y}.",
                           "Tanggal lunas paling cepat tanggal pengambilan dana.")
            if tn and tl < tn:
                lap.tambah(KRITIS, b, f"Lunas {tl:%d-%m-%Y} sebelum tanggal nota {tn:%d-%m-%Y}.",
                           "Lunas tidak boleh mendahului transaksi.")
            if tn and tgl_cair and (tn.year, tn.month) >= (tgl_cair.year, tgl_cair.month) \
                    and (tl.year, tl.month) != (tn.year, tn.month):
                lap.tambah(PERINGATAN, b, f"Nota {tn:%d-%m-%Y} sesudah dana cair, tetapi lunas di bulan lain "
                           f"({tl:%d-%m-%Y}).", "Belanja sesudah dana cair dilunasi di bulan yang sama.")
            if tgl_surat and tl > tgl_surat:
                lap.tambah(KRITIS, b, f"Lunas {tl:%d-%m-%Y} sesudah tanggal surat LPJ {tgl_surat:%d-%m-%Y}.",
                           "Surat pengantar LPJ dibuat sesudah pembayaran terakhir.")
        if am and jml > am:
            lap.tambah(INFO, b, f"{rp(jml)} di atas ambang materai {rp(am)}.", "Kuitansi diberi materai asli.")
        if ap and jml > ap:
            lap.tambah(PERINGATAN, b, f"{rp(jml)} di atas ambang pajak {rp(ap)}.",
                       "Lampirkan bukti setor pajak atau pecah sesuai transaksi nyata (jangan dipecah buatan).")

    for (toko, tn, jml), n in nota_dobel.items():
        if n > 1:
            lap.tambah(PERINGATAN, "BUKTI", f"{n} nota dari {toko or '-'} tanggal {tn:%d-%m-%Y} dengan nilai {rp(jml)} sama.",
                       "Pastikan bukan nota ganda.")
    total = sum(per_komp.values())
    if total and per_toko:
        toko_max, nilai_max = max(per_toko.items(), key=lambda x: x[1])
        if len(per_toko) == 1 and len(bukti) > 2:
            lap.tambah(PERINGATAN, "BUKTI", f"Semua belanja dari satu toko ({toko_max}).",
                       "Penilai sering curiga bila semua nota dari satu toko.")
        elif nilai_max / total > 0.6 and len(per_toko) > 1:
            lap.tambah(INFO, "BUKTI", f"{nilai_max / total * 100:.0f}% belanja di {toko_max}.",
                       "Wajar bila memang toko terdekat; siapkan jawaban bila ditanya.")
    for komp, nilai_rab in per_komp_rab.items():
        if not komp:
            continue
        nilai_bukti = per_komp.get(komp, 0)
        if nilai_rab and abs(nilai_bukti - nilai_rab) > 0.5 and komp in per_komp:
            lap.tambah(PERINGATAN, f"Realisasi {komp}", f"Bukti {rp(nilai_bukti)} vs RAB {rp(nilai_rab)} "
                       f"(selisih {rp(nilai_bukti - nilai_rab)}).", "Samakan atau beri penjelasan pergeseran.")
    return semua_lunas, total, per_komp


def periksa_honor(d, lap, tgl_cair, p0, p1, tgl_surat, jenis):
    honor, guru = d["HONOR"], d["GURU"]
    info = d["INFO"]
    sg = angka(info.get("satuan_guru"))
    nama_guru = {str(ambil(g, "nama") or "").strip().lower() for g in guru}
    lunas = []
    total = 0.0
    per_bulan = collections.defaultdict(set)
    for r in honor:
        b = f"HONOR baris {r['_baris']}"
        nm = str(ambil(r, "nama guru", "nama") or "").strip()
        bln = angka(ambil(r, "bulan"))
        jml = angka(ambil(r, "jumlah")) or 0
        total += jml
        if nm.lower() not in nama_guru and guru:
            lap.tambah(KRITIS, b, f"\"{nm}\" tidak ada di daftar guru.", "Nama harus sama persis di semua halaman.")
        if jenis == "BPPDGS" and sg and abs(jml - sg) > 0.5:
            lap.tambah(KRITIS, b, f"{nm}: {rp(jml)} tidak sama dengan satuan {rp(sg)}.",
                       "Bantuan guru dibayar penuh sesuai satuan.")
        if not str(ambil(r, "ttd") or "").strip():
            lap.tambah(KRITIS, b, f"{nm} bulan {bln:g}: tanda tangan belum ada.", "Kolom tanda tangan tidak boleh kosong.")
        if bln:
            per_bulan[int(bln)].add(nm.lower())
        tt = _tgl(lap, b, "tanggal tanda terima", ambil(r, "tanggal tanda terima"), wajib=True)
        tl = _tgl(lap, b, "tanggal lunas", ambil(r, "tanggal lunas"), wajib=True)
        if tt and bln and p0:
            akhir = akhir_bulan(p0.year, int(bln))
            if tt != akhir:
                lap.tambah(PERINGATAN, b, f"Tanda terima {nm} bulan {NAMA_BULAN[int(bln)]} bertanggal {tt:%d-%m-%Y}.",
                           f"Lazimnya akhir bulan: {akhir:%d-%m-%Y}.")
        if tl:
            lunas.append(tl)
            if tgl_cair and tl < tgl_cair:
                lap.tambah(KRITIS, b, f"Honor {nm} lunas {tl:%d-%m-%Y} sebelum dana cair {tgl_cair:%d-%m-%Y}.",
                           "Tanggal lunas paling cepat tanggal pengambilan dana.")
            if bln and tgl_cair and p0 and int(bln) >= tgl_cair.month and tl.month != int(bln):
                lap.tambah(PERINGATAN, b, f"Honor bulan {NAMA_BULAN[int(bln)]} (sesudah dana cair) lunas {tl:%d-%m-%Y}.",
                           "Honor bulan sesudah dana cair dibayar di bulan itu.")
            if tgl_surat and tl > tgl_surat:
                lap.tambah(KRITIS, b, f"Honor lunas {tl:%d-%m-%Y} sesudah surat LPJ {tgl_surat:%d-%m-%Y}.",
                           "Mundurkan tanggal surat LPJ sesudah pembayaran terakhir.")
    if honor and p0:
        for bln in range(p0.month, p1.month + 1):
            kurang = nama_guru - per_bulan.get(bln, set())
            if guru and kurang:
                lap.tambah(KRITIS, f"HONOR {NAMA_BULAN[bln]}", f"Tanda terima belum ada untuk: {', '.join(sorted(kurang))}.",
                           "Satu tanda terima per guru per bulan.")
    return lunas, total


def periksa_guru(d, lap, jenis):
    guru = d["GURU"]
    info = d["INFO"]
    ng = angka(info.get("jumlah_guru"))
    mj = angka(info.get("min_jam_guru"))
    if ng and len(guru) != int(ng):
        lap.tambah(KRITIS, "GURU", f"Daftar guru {len(guru)} orang, kuota {ng:.0f}.", "Samakan dengan kuota.")
    nama = collections.Counter(str(ambil(g, "nama") or "").strip().lower() for g in guru)
    for n, c in nama.items():
        if c > 1:
            lap.tambah(KRITIS, "GURU", f"Nama guru dobel: {n}.", "Satu guru hanya satu kali.")
    for g in guru:
        b = f"GURU {ambil(g, 'nama') or g['_baris']}"
        jam = angka(ambil(g, "jam per minggu", "jam"))
        ij = str(ambil(g, "ijazah") or "").strip()
        if mj and jam is not None and jam < mj:
            lap.tambah(KRITIS, b, f"Jam mengajar {jam:g} per minggu, minimal {mj:g}.", "Guru tidak memenuhi syarat penerima.")
        if jam is None:
            lap.tambah(PERINGATAN, b, "Jam mengajar kosong.", "Isi jam mengajar per minggu.")
        if not ij or IJAZAH_RENDAH.search(ij):
            lap.tambah(PERINGATAN, b, f"Ijazah \"{ij or 'kosong'}\".", "Cek syarat kualifikasi di juknis.")
        elif IJAZAH_MENENGAH.search(ij) and jenis == "BPPDGS":
            lap.tambah(INFO, b, f"Ijazah {ij}.", "Untuk guru swasta formal biasanya minimal D2; ustadz madin cek juknis.")
        if not str(ambil(g, "l/p") or "").strip():
            lap.tambah(INFO, b, "Kolom L/P kosong.", "Isi L atau P.")


def periksa_santri(d, lap, p1):
    santri = d["SANTRI"]
    info = d["INFO"]
    ns = angka(info.get("jumlah_santri"))
    batas = angka(info.get("batas_usia_santri"))
    if ns and santri and len(santri) != int(ns):
        lap.tambah(KRITIS, "SANTRI", f"Daftar santri {len(santri)} anak, kuota {ns:.0f}.", "Samakan dengan kuota.")
    if not santri:
        lap.tambah(INFO, "SANTRI", "Sheet SANTRI kosong; cek usia dan jumlah dilewati.", "Isi bila ingin diperiksa.")
        return
    kunci = collections.Counter()
    terlalu_tua = []
    for s in santri:
        b = f"SANTRI {ambil(s, 'nama') or s['_baris']}"
        tl = _tgl(lap, b, "tanggal lahir", ambil(s, "tanggal lahir"), wajib=True)
        kunci[(str(ambil(s, "nama") or "").strip().lower(), tl)] += 1
        if tl and batas and p1:
            usia = p1.year - tl.year - ((p1.month, p1.day) < (tl.month, tl.day))
            if usia > batas:
                terlalu_tua.append(f"{ambil(s, 'nama')} ({usia} th)")
    for (n, t), c in kunci.items():
        if c > 1:
            lap.tambah(KRITIS, "SANTRI", f"Santri dobel: {n}.", "Hapus salah satu.")
    if terlalu_tua:
        lap.tambah(KRITIS, "SANTRI", f"{len(terlalu_tua)} santri lewat batas usia {batas:g} tahun: "
                   f"{', '.join(terlalu_tua[:10])}{' ...' if len(terlalu_tua) > 10 else ''}.",
                   "Ganti dengan santri yang memenuhi syarat.")


def periksa_angka_dokumen(d, lap, pagu):
    for r in d["ANGKA_DOKUMEN"]:
        hal = ambil(r, "halaman") or f"baris {r['_baris']}"
        v = angka(ambil(r, "nilai"))
        t = ambil(r, "terbilang")
        if v is not None and pagu is not None and abs(v - pagu) > 0.5:
            lap.tambah(KRITIS, f"Halaman {hal}", f"Tertulis {rp(v)}, pagu {rp(pagu)}.", "Samakan angka di semua halaman.")
        if t and v is not None and not terbilang_cocok(int(v), str(t)):
            lap.tambah(KRITIS, f"Halaman {hal}", f"Terbilang \"{t}\" salah untuk {rp(v)}.", f"Tulis: {terbilang(int(v))}.")


def jalankan(path):
    d = baca(path)
    lap = Laporan()
    jenis, mode = periksa_info(d, lap)
    info = d["INFO"]
    p0, p1 = periode(info)
    tgl_cair = _tgl(lap, "INFO", "tanggal_cair", info.get("tanggal_cair"), wajib=(mode == "lpj"))
    tgl_surat = _tgl(lap, "INFO", "tanggal_surat", info.get("tanggal_surat"), wajib=True)
    if mode == "lpj" and tgl_cair and p0 and not (p0 <= tgl_cair <= p1 + dt.timedelta(days=31)):
        lap.tambah(PERINGATAN, "INFO", f"Tanggal cair {tgl_cair:%d-%m-%Y} di luar periode.", "Cek buku rekening.")
    if mode == "proposal" and tgl_surat and p0 and tgl_surat >= p0:
        lap.tambah(INFO, "INFO", f"Surat proposal bertanggal {tgl_surat:%d-%m-%Y}, sudah masuk tahun anggaran.",
                   "Pastikan sesuai jadwal pengajuan dinas (biasanya proposal diajukan tahun sebelumnya).")

    pagu, dana_santri, dana_guru = periksa_pagu(d, lap, jenis)
    per_komp_rab = periksa_rab(d, lap, jenis, pagu, dana_santri, dana_guru)
    periksa_guru(d, lap, jenis)
    periksa_santri(d, lap, p1)
    periksa_angka_dokumen(d, lap, pagu)

    if mode == "lpj":
        lunas_b, total_b, _ = periksa_bukti(d, lap, jenis, per_komp_rab, tgl_cair, p0, p1, tgl_surat)
        lunas_h, total_h = periksa_honor(d, lap, tgl_cair, p0, p1, tgl_surat, jenis)
        realisasi = total_b + total_h
        if pagu is not None and abs(realisasi - pagu) > 0.5:
            lap.tambah(KRITIS, "REALISASI", f"Bukti {rp(total_b)} + honor {rp(total_h)} = {rp(realisasi)}, "
                       f"dana cair {rp(pagu)} (sisa {rp(pagu - realisasi)}).",
                       "Saldo akhir harus nol, atau sisa dana disetor kembali sesuai juknis.")
        semua = lunas_b + lunas_h
        if semua and tgl_surat and tgl_surat < max(semua):
            pass  # sudah dilaporkan per baris
    return d, lap


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--laporan", default=None, help="path laporan markdown (default: hasil-periksa.md)")
    a = ap.parse_args()
    d, lap = jalankan(a.input)
    md = lap.markdown(d["INFO"])
    out = a.laporan or os.path.join(os.path.dirname(os.path.abspath(a.input)), "hasil-periksa.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(md + "\n")
    print(md)
    print(f"\nLaporan ditulis ke {out}")
    sys.exit(2 if lap.hitung(KRITIS) else 0)


if __name__ == "__main__":
    main()
