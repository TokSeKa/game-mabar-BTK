"""Susun: game susun keping di papan 15×15 bergaya teka-teki silang. Dua mode:

* **Angka** mengikuti A-Math (game resmi Thailand): keping angka 0–20, operator + − × ÷, keping pilihan +/− dan ×/÷,
  tanda =, dan keping kosong. Setiap deret yang terbentuk harus persamaan yang benar.
* **Kata** berbahasa Indonesia: keping huruf; setiap deret harus kata yang ada di kamus (KBBI, plus bentuk di- dan
  akhiran -nya/-lah/-kah/-pun/-ku/-mu pada kamus longgar). Ada mode tantang seperti turnamen.

Bisa lawan bot (pencari langkah di susun_bot.py). Semua keacakan (isi kantong, papan acak, misi) dari seed match.
"""

from __future__ import annotations

import math
import os
from fractions import Fraction
from functools import lru_cache
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

N = 15
TENGAH = (7, 7)

# Petak bonus (sama untuk papan A-Math dan papan susun kata klasik). E = seluruh deret (persamaan/kata), K = keping.
_E3 = [(0, 0), (0, 7), (0, 14), (7, 0), (7, 14), (14, 0), (14, 7), (14, 14)]
_E2 = [(1, 1), (2, 2), (3, 3), (4, 4), (10, 10), (11, 11), (12, 12), (13, 13),
       (1, 13), (2, 12), (3, 11), (4, 10), (13, 1), (12, 2), (11, 3), (10, 4)]
_K3 = [(1, 5), (1, 9), (5, 1), (5, 5), (5, 9), (5, 13), (9, 1), (9, 5), (9, 9), (9, 13), (13, 5), (13, 9)]
_K2 = [(0, 3), (0, 11), (2, 6), (2, 8), (3, 0), (3, 7), (3, 14), (6, 2), (6, 6), (6, 8), (6, 12), (7, 3), (7, 11),
       (8, 2), (8, 6), (8, 8), (8, 12), (11, 0), (11, 7), (11, 14), (12, 6), (12, 8), (14, 3), (14, 11)]

KALI, BAGI, KURANG = "×", "÷", "-"
OPERATOR = ("+", KURANG, KALI, BAGI)
PANGKAT, AKAR, BUKA, TUTUP = "^", "√", "(", ")"
MAHIR = (PANGKAT, AKAR, BUKA, TUTUP)                   # keping tambahan mode Mahir+ (tidak resmi)
KEPING_MAHIR = {"100": 3, "70": 2}                    # jumlah tiap keping Mahir+ per set
NILAI_MAHIR = {PANGKAT: 3, AKAR: 3, BUKA: 2, TUTUP: 2}
BATAS_MAHIR = 10 ** 15

# Set keping: (muka, jumlah, nilai). "?" = keping kosong (bisa jadi apa saja, nilai 0).
SET_ANGKA: dict[str, dict[str, Any]] = {
    "100": {"nama": "Resmi 100 keping (angka 0–20)", "rak": 8, "isi": [
        ("0", 5, 1), ("1", 6, 1), ("2", 6, 1), ("3", 5, 1), ("4", 5, 2), ("5", 4, 2), ("6", 4, 2), ("7", 4, 2),
        ("8", 4, 2), ("9", 4, 2), ("10", 2, 3), ("11", 1, 4), ("12", 2, 3), ("13", 1, 6), ("14", 1, 4), ("15", 1, 4),
        ("16", 1, 4), ("17", 1, 6), ("18", 1, 4), ("19", 1, 7), ("20", 1, 5),
        ("+", 4, 2), ("-", 4, 2), ("+/-", 5, 1), ("×", 4, 2), ("÷", 4, 2), ("×/÷", 4, 1), ("=", 11, 1), ("?", 4, 0)],
        "angka": [str(i) for i in range(21)]},
    "70": {"nama": "Pemula 70 keping (angka 0–16 dan 20)", "rak": 8, "isi": [
        ("0", 4, 1), ("1", 4, 1), ("2", 4, 1), ("3", 4, 1), ("4", 4, 2), ("5", 3, 2), ("6", 3, 2), ("7", 2, 2),
        ("8", 3, 2), ("9", 2, 2), ("10", 1, 3), ("11", 1, 4), ("12", 1, 3), ("13", 1, 6), ("14", 1, 4), ("15", 1, 4),
        ("16", 1, 4), ("20", 1, 5),
        ("+", 4, 2), ("-", 4, 2), ("+/-", 5, 1), ("×/÷", 4, 1), ("=", 8, 1), ("?", 4, 0)],
        "angka": [str(i) for i in range(17)] + ["20"]},
}
# Sebaran huruf bahasa Indonesia (100 keping, tanpa Q dan X; keduanya tetap bisa dipakai lewat keping kosong).
SET_KATA = [("a", 19, 1), ("n", 9, 1), ("e", 8, 1), ("i", 8, 1), ("t", 5, 1), ("u", 5, 1), ("r", 4, 1), ("o", 3, 1),
            ("s", 3, 1), ("k", 3, 2), ("m", 3, 2), ("d", 4, 3), ("g", 3, 3), ("l", 3, 4), ("h", 2, 4), ("p", 2, 4),
            ("b", 4, 5), ("y", 2, 5), ("f", 1, 5), ("v", 1, 5), ("c", 3, 8), ("w", 1, 8), ("j", 1, 10), ("z", 1, 10),
            ("?", 2, 0)]
HURUF = "abcdefghijklmnopqrstuvwxyz"
KLITIK = ("nya", "lah", "kah", "pun", "ku", "mu")
ALIAS = {"*": KALI, "x": KALI, "X": KALI, "/": BAGI, ":": BAGI, "−": KURANG, "–": KURANG}

MISI_ANGKA = [
    ("bagi", "Pakai tanda ÷", 10), ("kali", "Pakai tanda ×", 6), ("besar", "Nilai persamaan 100 atau lebih", 10),
    ("prima", "Nilai persamaan bilangan prima", 8), ("lima", "Pasang minimal 5 keping", 8),
    ("negatif", "Ada bilangan negatif (tanda − di depan)", 10), ("dua_sama", "Satu persamaan dengan dua tanda =", 15),
    ("nol", "Nilai persamaan 0", 10), ("dua_deret", "Bentuk 2 persamaan atau lebih sekaligus", 8),
    ("tiga_digit", "Pakai bilangan 3 angka", 10),
]
MISI_KATA = [
    ("panjang", "Kata 6 huruf atau lebih", 10), ("mahal", "Pakai huruf bernilai 5 atau lebih", 6),
    ("awalan", "Kata berawalan me-, ber-, di-, ter-, atau pe-", 8), ("akhiran", "Kata berakhiran -kan, -an, atau -i", 8),
    ("lima", "Pasang minimal 5 keping", 8), ("dua_deret", "Bentuk 2 kata atau lebih sekaligus", 8),
    ("vokal", "Kata yang diawali huruf vokal", 5), ("ganda", "Kata dengan huruf kembar berurutan (misal: saat, tanggal)", 8),
]


# ------------------------------------------------------------------ kamus
_DATA = os.path.join(os.path.dirname(__file__), "data", "kata_susun.txt")


def _akar_dari_me(w: str) -> set[str]:
    """Kemungkinan bentuk dasar (dengan akhirannya) dari kata berawalan me-, untuk membentuk pasangan di-."""
    out: set[str] = set()
    r = w[2:]
    if r.startswith("ny") and len(r) > 2:
        out.add("s" + r[2:])                          # menyapu -> sapu
    if r.startswith("ng") and len(r) > 2:
        x = r[2:]
        out.update({x, "k" + x})                      # mengambil -> ambil, mengirim -> kirim
        if x.startswith("e") and len(x) > 2:
            out.add(x[1:])                            # mengecat -> cat
    if r.startswith("m") and len(r) > 1:
        out.update({"p" + r[1:], r[1:], r})           # memukul -> pukul, membeli -> beli, memainkan -> mainkan
    if r.startswith("n") and len(r) > 1:
        out.update({"t" + r[1:], r[1:], r})           # menendang -> tendang, mencari -> cari, menanti -> nanti
    if r[:1] in ("l", "r", "w", "y"):
        out.add(r)                                    # melihat -> lihat
    return out


@lru_cache(maxsize=1)
def kamus() -> tuple[frozenset[str], frozenset[str]]:
    """(entri KBBI, bentuk di- turunan). Dimuat sekali per proses."""
    try:
        with open(_DATA, encoding="utf-8") as f:
            kbbi = frozenset(w.strip() for w in f if w.strip())
    except OSError:
        kbbi = frozenset()

    def ada_dasar(stem: str) -> bool:
        if stem in kbbi:
            return True
        for suf in ("kan", "i"):
            if stem.endswith(suf) and len(stem) - len(suf) >= 2 and stem[:-len(suf)] in kbbi:
                return True
        return False

    turunan: set[str] = set()
    for w in kbbi:
        if w.startswith("memper") and len(w) > 7:
            turunan.add("diper" + w[6:])             # mempergunakan -> dipergunakan
        if w.startswith("me") and len(w) >= 5:
            for st in _akar_dari_me(w):
                d = "di" + st
                if len(st) >= 2 and len(d) <= N and d not in kbbi and ada_dasar(st):
                    turunan.add(d)
    return kbbi, frozenset(turunan)


def kata_sah(w: str, ketat: bool) -> bool:
    kbbi, turunan = kamus()
    if w in kbbi:
        return True
    if ketat:
        return False
    if w in turunan:
        return True
    for k in KLITIK:
        if w.endswith(k) and len(w) - len(k) >= 2:
            dasar = w[:-len(k)]
            if dasar in kbbi or dasar in turunan:
                return True
    return False


# ------------------------------------------------------------------ persamaan (mode Angka)
def teks_simbol(syms: list[str]) -> str:
    return "".join("−" if x == KURANG else x for x in syms)


def cek_persamaan(syms: list[str], bulat: bool = False) -> tuple[bool, str, Fraction | None]:
    """Cek satu deret keping mode Angka. Hasil (sah, alasan, nilai).

    Aturan A-Math: angka 0–9 yang berdempetan jadi satu bilangan (maksimal 3 angka, tidak boleh diawali 0); keping
    10–20 tidak bisa digabung; tanda − boleh di depan bilangan bukan nol di awal tiap ruas; tidak ada + di depan
    bilangan; dua operator tidak boleh berdampingan; kali/bagi dulu; tidak boleh bagi 0; semua ruas (dipisah =) sama.
    """
    if any(x in MAHIR for x in syms):
        return cek_mahir(syms, bulat)
    toks: list[tuple[str, str]] = []           # ("n", "123") | ("o", "+") | ("=", "=")
    i, n = 0, len(syms)
    while i < n:
        x = syms[i]
        if x.isdigit():
            j = i
            while j < n and syms[j].isdigit():
                j += 1
            run = syms[i:j]
            if len(run) > 1 and any(len(d) > 1 for d in run):
                return False, "keping 10–20 tidak bisa digabung dengan angka lain", None
            angka = "".join(run)
            if len(run) > 3:
                return False, "paling banyak 3 angka yang digabung", None
            if len(angka) > 1 and angka[0] == "0":
                return False, f"bilangan {angka} tidak boleh diawali 0", None
            toks.append(("n", angka))
            i = j
        elif x == "=":
            toks.append(("=", x))
            i += 1
        elif x in OPERATOR:
            toks.append(("o", x))
            i += 1
        else:
            return False, f"keping '{x}' tidak dikenal", None
    ruas: list[list[tuple[str, str]]] = [[]]
    for t in toks:
        if t[0] == "=":
            ruas.append([])
        else:
            ruas[-1].append(t)
    if len(ruas) < 2:
        return False, "bukan persamaan (tidak ada tanda =)", None
    if any(not r for r in ruas):
        return False, "tanda = tidak boleh di ujung atau berdampingan", None
    nilai: list[Fraction] = []
    for r in ruas:
        k = 0
        neg = False
        if r[0][0] == "o":
            if r[0][1] != KURANG:
                return False, f"tidak boleh diawali tanda {r[0][1]}", None
            neg, k = True, 1
        if k >= len(r) or r[k][0] != "n":
            return False, "dua tanda operasi berdampingan" if k < len(r) else "tanda − tanpa bilangan", None
        pertama = Fraction(int(r[k][1]))
        if neg:
            if pertama == 0:
                return False, "tanda − tidak boleh di depan 0", None
            pertama = -pertama
        acc, tanda, suku = Fraction(0), 1, pertama
        k += 1
        while k < len(r):
            op = r[k]
            if op[0] != "o":
                return False, "dua bilangan berdampingan", None
            if k + 1 >= len(r):
                return False, f"tidak boleh diakhiri tanda {teks_simbol([op[1]])}", None
            nx = r[k + 1]
            if nx[0] != "n":
                return False, "dua tanda operasi tidak boleh berdampingan", None
            v = Fraction(int(nx[1]))
            if op[1] == KALI:
                suku *= v
            elif op[1] == BAGI:
                if v == 0:
                    return False, "tidak boleh dibagi 0", None
                suku /= v
                if bulat and suku.denominator != 1:
                    return False, "hasil bagi harus bilangan bulat", None
            else:
                acc += tanda * suku
                tanda, suku = (1 if op[1] == "+" else -1), v
            k += 2
        nilai.append(acc + tanda * suku)
    if any(v != nilai[0] for v in nilai):
        rinci = " ≠ ".join(_fmt(v) for v in nilai)
        return False, f"tidak sama ({rinci})", None
    return True, "", nilai[0]


def _fmt(v: Fraction) -> str:
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


class _Salah(Exception):
    pass


class _Mahir:
    """Pengurai mode Mahir+ untuk satu ruas: kurung, akar (√ di depan), pangkat (^, kanan dulu), kali/bagi, tambah/kurang.
    Tidak ada kali tersembunyi: 2(3) dan 2√4 tidak sah. Logika & pesannya sama persis dengan cekMahir di tampilan."""

    def __init__(self, r: list[tuple[str, str]], bulat: bool):
        self.r, self.k, self.bulat = r, 0, bulat

    def lihat(self) -> tuple[str, str] | None:
        return self.r[self.k] if self.k < len(self.r) else None

    @staticmethod
    def besar(v: Fraction) -> Fraction:
        if abs(v.numerator) > BATAS_MAHIR or v.denominator > BATAS_MAHIR:
            raise _Salah("bilangan terlalu besar")
        return v

    def ekspresi(self) -> Fraction:
        t = self.lihat()
        neg = False
        if t is not None and t[0] == "o":
            if t[1] != KURANG:
                raise _Salah(f"tidak boleh diawali tanda {teks_simbol([t[1]])}")
            self.k += 1
            nx = self.lihat()
            if nx is None:
                raise _Salah("tanda − tanpa bilangan")
            if nx[0] == "o":
                raise _Salah("dua tanda operasi berdampingan")
            if nx == ("n", "0"):
                raise _Salah("tanda − tidak boleh di depan 0")
            neg = True
        v = self.suku(None)
        if neg:
            v = -v
        while True:
            t = self.lihat()
            if t is None or t[0] != "o" or t[1] not in ("+", KURANG):
                return v
            self.k += 1
            w = self.suku(t[1])
            v = self.besar(v + w if t[1] == "+" else v - w)

    def suku(self, sebelum: str | None) -> Fraction:
        v = self.pangkat(sebelum)
        while True:
            t = self.lihat()
            if t is None or t[0] != "o" or t[1] not in (KALI, BAGI):
                return v
            self.k += 1
            w = self.pangkat(t[1])
            if t[1] == KALI:
                v = self.besar(v * w)
            else:
                if w == 0:
                    raise _Salah("tidak boleh dibagi 0")
                v = self.besar(v / w)
                if self.bulat and v.denominator != 1:
                    raise _Salah("hasil bagi harus bilangan bulat")

    def pangkat(self, sebelum: str | None) -> Fraction:
        a = self.atom(sebelum)
        if self.lihat() != ("o", PANGKAT):
            return a
        self.k += 1
        e = self.pangkat(PANGKAT)                       # kanan dulu: 2^3^2 = 2^9
        if e.denominator != 1:
            raise _Salah("pangkat harus bilangan bulat")
        if abs(e) > 40:
            raise _Salah("pangkat terlalu besar")
        if a == 0 and e <= 0:
            raise _Salah("0 tidak boleh dipangkatkan 0 atau bilangan negatif")
        if a != 0 and abs(e) * max(abs(a.numerator), a.denominator).bit_length() > 60:
            raise _Salah("bilangan terlalu besar")
        v = self.besar(a ** int(e))
        if self.bulat and v.denominator != 1:
            raise _Salah("hasil pangkat harus bilangan bulat")
        return v

    def atom(self, sebelum: str | None) -> Fraction:
        t = self.lihat()
        if t is None:
            if sebelum == AKAR:
                raise _Salah("akar tanpa bilangan")
            raise _Salah(f"tidak boleh diakhiri tanda {teks_simbol([sebelum or ''])}")
        if t[0] == "n":
            self.k += 1
            return Fraction(int(t[1]))
        if t[0] == "r":
            self.k += 1
            v = self.atom(AKAR)
            if v < 0:
                raise _Salah("tidak bisa mengakar bilangan negatif")
            a, b = math.isqrt(v.numerator), math.isqrt(v.denominator)
            if a * a != v.numerator or b * b != v.denominator:
                raise _Salah(f"√{_fmt(v)} tidak menghasilkan bilangan tepat")
            return Fraction(a, b)
        if t[0] == BUKA:
            self.k += 1
            nx = self.lihat()
            if nx is None:
                raise _Salah("kurung tidak ditutup")
            if nx[0] == TUTUP:
                raise _Salah("kurung kosong")
            v = self.ekspresi()
            nx = self.lihat()
            if nx is None:
                raise _Salah("kurung tidak ditutup")
            if nx[0] != TUTUP:
                raise _Salah("perlu tanda operasi di antara bilangan, kurung, dan akar")
            self.k += 1
            return v
        if t[0] == TUTUP:
            raise _Salah("kurung tutup tanpa isi")
        raise _Salah("dua tanda operasi tidak boleh berdampingan")


def cek_mahir(syms: list[str], bulat: bool = False) -> tuple[bool, str, Fraction | None]:
    """Mode Mahir+ (tidak resmi): aturan A-Math ditambah pangkat ^, akar kuadrat √ (hasil harus tepat), dan kurung."""
    toks: list[tuple[str, str]] = []
    i, n = 0, len(syms)
    while i < n:
        x = syms[i]
        if x.isdigit():
            j = i
            while j < n and syms[j].isdigit():
                j += 1
            run = syms[i:j]
            if len(run) > 1 and any(len(d) > 1 for d in run):
                return False, "keping 10–20 tidak bisa digabung dengan angka lain", None
            angka = "".join(run)
            if len(run) > 3:
                return False, "paling banyak 3 angka yang digabung", None
            if len(angka) > 1 and angka[0] == "0":
                return False, f"bilangan {angka} tidak boleh diawali 0", None
            toks.append(("n", angka))
            i = j
            continue
        if x == "=":
            toks.append(("=", x))
        elif x in OPERATOR or x == PANGKAT:
            toks.append(("o", x))
        elif x == AKAR:
            toks.append(("r", x))
        elif x in (BUKA, TUTUP):
            toks.append((x, x))
        else:
            return False, f"keping '{x}' tidak dikenal", None
        i += 1
    ruas: list[list[tuple[str, str]]] = [[]]
    for t in toks:
        if t[0] == "=":
            ruas.append([])
        else:
            ruas[-1].append(t)
    if len(ruas) < 2:
        return False, "bukan persamaan (tidak ada tanda =)", None
    if any(not r for r in ruas):
        return False, "tanda = tidak boleh di ujung atau berdampingan", None
    nilai: list[Fraction] = []
    try:
        for r in ruas:
            pr = _Mahir(r, bulat)
            v = pr.ekspresi()
            sisa = pr.lihat()
            if sisa is not None:
                raise _Salah("kurung tidak seimbang" if sisa[0] == TUTUP else
                             "perlu tanda operasi di antara bilangan, kurung, dan akar")
            nilai.append(v)
    except _Salah as e:
        return False, str(e), None
    if any(v != nilai[0] for v in nilai):
        rinci = " ≠ ".join(_fmt(v) for v in nilai)
        return False, f"tidak sama ({rinci})", None
    return True, "", nilai[0]


# ------------------------------------------------------------------ papan
def _orbit(r: int, c: int) -> frozenset[tuple[int, int]]:
    m = N - 1
    return frozenset({(r, c), (c, r), (r, m - c), (m - c, r), (m - r, c), (c, m - r), (m - r, m - c), (m - c, m - r)})


def buat_premi(mode: str, acak: Any = None) -> list[list[str]]:
    """Kode petak: E3/E2 = seluruh deret ×3/×2, K3/K2 = keping ×3/×2, "" = biasa. Bintang tengah: mode Angka
    keping ×3 (petak biru A-Math), mode Kata seluruh kata ×2."""
    letak: dict[tuple[int, int], str] = {}
    for kode, sel in (("E3", _E3), ("E2", _E2), ("K3", _K3), ("K2", _K2)):
        for rc in sel:
            letak[rc] = kode
    if acak is not None:
        semua = {_orbit(r, c) for r in range(N) for c in range(N)} - {_orbit(*TENGAH)}
        dipakai = {_orbit(*rc) for rc in letak if rc != TENGAH}
        per_ukuran: dict[int, list[frozenset[tuple[int, int]]]] = {}
        for o in sorted(semua, key=lambda o: sorted(o)):
            per_ukuran.setdefault(len(o), []).append(o)
        baru: dict[tuple[int, int], str] = {}
        for o in sorted(dipakai, key=lambda o: sorted(o)):
            calon = per_ukuran[len(o)]
            pilih = calon.pop(acak.randrange(len(calon)))
            kode = letak[next(iter(o))]
            for rc in pilih:
                baru[rc] = kode
        letak = baru
    grid = [[""] * N for _ in range(N)]
    for (r, c), kode in letak.items():
        grid[r][c] = kode
    grid[TENGAH[0]][TENGAH[1]] = "K3" if mode == "angka" else "E2"
    return grid


class Susun(Game):
    id = "susun"
    nama = "Susun (Angka & Kata)"
    ringkas = ("Susun keping di papan seperti teka-teki silang. Mode Angka mengikuti A-Math (setiap deret harus persamaan "
               "yang benar); mode Kata berbahasa Indonesia.")
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 4
    bot = True
    hint_aksi = '{"pasang": [[baris, kolom, id_keping, simbol?], ...]}, {"tukar": [id, ...]}, "lewat", atau {"tantang": true}'
    timer = 150
    label_skor = "Poin"
    settings = [
        Setting("mode", "Mode", "pilihan", "angka",
                pilihan=[["angka", "Angka (persamaan, mengikuti A-Math)"], ["kata", "Kata (bahasa Indonesia)"]]),
        Setting("set_angka", "Set keping", "pilihan", "100", jika={"mode": "angka"},
                pilihan=[["100", "Resmi: 100 keping, angka 0–20, ada × dan ÷"],
                         ["70", "Pemula: 70 keping, angka 0–16 dan 20"]]),
        Setting("kamus", "Kamus", "pilihan", "longgar", jika={"mode": "kata"},
                pilihan=[["longgar", "Longgar: KBBI + bentuk di- dan akhiran -nya/-lah/-kah/-pun/-ku/-mu"],
                         ["ketat", "Ketat: hanya entri KBBI"]]),
        Setting("pecahan", "Hasil pecahan boleh (resmi)", "bool", True, grup="aturan", jika={"mode": "angka"},
                ket="Matikan untuk mode bilangan bulat: setiap pembagian harus habis (12÷4 boleh, 3÷2 tidak)."),
        Setting("mahir", "Mode Mahir+ (pangkat, akar, kurung)", "bool", False, grup="aturan", jika={"mode": "angka"},
                ket="Tidak resmi. Kantong ditambah keping ^ (pangkat), √ (akar kuadrat) serta kurung ( dan ). "
                    "Contoh: 2^3=8, √16=4, (2+3)×4=20. Akar harus hasil tepat; tidak ada kali tersembunyi seperti 2(3)."),
        Setting("tantang", "Mode tantang (seperti turnamen)", "bool", False, grup="aturan", jika={"mode": "kata"},
                ket="Kata tidak dicek saat dipasang. Pemain berikutnya boleh menantang: kata salah = langkah dibatalkan; "
                    "semua kata benar = penantang kehilangan giliran."),
        Setting("tim", "Main tim (2 lawan 2)", "bool", False, grup="aturan",
                ket="Hanya untuk 4 pemain: kursi 1 & 3 melawan kursi 2 & 4. Poin tim dijumlah."),
        Setting("papan_acak", "Papan acak", "bool", False, grup="kejutan",
                ket="Posisi petak bonus diacak tiap game (tetap simetris, jumlah tiap jenis sama)."),
        Setting("misi", "Misi giliran", "bool", False, grup="kejutan",
                ket="Tiap giliran ada misi acak, misalnya \"pakai ÷: +10\". Penuhi misinya untuk bonus."),
        Setting("jam_catur", "Jam catur (menit per pemain)", "int", 0, min=0, max=60, grup="aturan",
                ket="0 = mati (batas waktu per giliran biasa). Kalau diisi, tiap pemain punya bank waktu untuk seluruh game "
                    "(turnamen A-Math: 22 menit). Bank habis: giliran berikutnya hanya 30 detik, dan tiap menit lewat waktu "
                    "−10 poin di akhir game."),
    ]
    presets = [
        {"id": "bulat", "nama": "Bilangan bulat", "ket": "Mode Angka tanpa hasil pecahan.", "nilai": {"pecahan": False}},
        {"id": "turnamen_kata", "nama": "Turnamen kata", "ket": "Mode Kata dengan tantangan, papan resmi.",
         "nilai": {"tantang": True, "papan_acak": False, "misi": False, "jam_catur": 22}},
        {"id": "turnamen_angka", "nama": "Turnamen A-Math", "ket": "Papan resmi, jam catur 22 menit per pemain.",
         "nilai": {"pecahan": True, "papan_acak": False, "misi": False, "jam_catur": 22}},
        {"id": "pesta", "nama": "Pesta", "ket": "Papan acak dan misi giliran.", "nilai": {"papan_acak": True, "misi": True}},
    ]
    aturan = """
**Tujuan:** kumpulkan poin dengan menyusun keping di papan seperti teka-teki silang.

- Tiap giliran pasang 1 keping atau lebih dalam **satu baris atau satu kolom** tanpa celah, menempel keping yang sudah
  ada. Langkah pertama harus menutupi bintang di tengah.
- **Mode Angka (A-Math):** setiap deret mendatar/menurun yang terbentuk harus persamaan benar, misalnya `3×4=12`,
  `20=5×4=10+10`, `−6=4−10`. Angka 0–9 yang berdempetan jadi satu bilangan (maks. 3 angka, tidak boleh diawali 0);
  keping 10–20 tidak bisa digabung. Kali/bagi dulu. Pecahan boleh (bisa dimatikan). Keping +/− dan ×/÷ dipilih salah
  satu saat dipasang; keping kosong bisa jadi angka/operator/= apa saja (nilai 0). Isi rak 8; memakai kedelapannya
  sekaligus +40.
- **Mahir+** (pilihan, tidak resmi): ada keping `^` (pangkat, dihitung dari kanan), `√` (akar kuadrat, hasil harus tepat)
  dan kurung, misalnya `2^3=8`, `√16=4`, `(2+3)×4=20`. Tidak ada kali tersembunyi: `2(3)` tidak sah.
- **Mode Kata:** setiap deret harus kata di kamus. Isi rak 7; memakai ketujuhnya sekaligus +50.
- **Skor:** jumlah nilai keping di tiap deret yang terbentuk. Petak oranye/biru muda melipatgandakan keping baru di
  atasnya; petak kuning/merah melipatgandakan seluruh deret. Bonus petak hanya berlaku saat keping pertama dipasang.
- **Tukar** keping memakan giliran (isi kantong minimal 5 untuk Angka / 7 untuk Kata). **Lewat** juga boleh.
- **Selesai** saat kantong kosong dan ada pemain yang menghabiskan kepingnya (Angka: ia dapat 2× nilai keping sisa
  lawan; Kata: ia dapat nilai sisa lawan dan lawan dikurangi nilai sisanya sendiri), atau saat semua pemain lewat/tukar
  3 kali berturut-turut (semua dikurangi nilai keping sisanya).
- **Jam catur** (pilihan): tiap pemain punya bank waktu untuk seluruh game. Kalau habis, giliran berikutnya hanya 30 detik
  dan tiap menit lewat waktu −10 poin di akhir.
"""
    format_aksi = """`{"pasang": [[baris, kolom, id, simbol], ...]}` (simbol hanya untuk keping kosong dan keping pilihan),
`{"tukar": [id, ...]}`, `"lewat"`, `{"tantang": true}` (mode tantang), `"terima"`."""
    format_info = """```
{ "mode": "angka" | "kata", "papan": [[None | {"f": "7", "s": "7", "p": 2}, ...], ...],   # 15 × 15
  "rak": [{"id": 12, "f": "+/-", "p": 1}, ...], "kantong": 40, "tukar_min": 5,
  "skor": {"Ani": 32, ...}, "giliran": "Ani", "tunggu_tantang": false, "bisa_tantang": false, "misi": {...} | None }
```"""
    lib_docs = [
        {"nama": "langkah_calon", "jenis": "fungsi", "tanda": "langkah_calon()",
         "ket": 'Sampai 30 langkah pasang yang pasti sah, skor tertinggi dulu: [{"aksi": {"pasang": [...]}, "skor": 24, "keping": 4, '
                '"teks": "7+5=12", "kosong": 0}, ...]. Pencariannya terbatas (kata/persamaan dari rak, atau menyilang satu keping papan).'},
        {"nama": "tukar_saran", "jenis": "fungsi", "tanda": "tukar_saran()",
         "ket": 'Aksi tukar keping yang disarankan ({"tukar": [id, ...]}), atau "lewat" kalau isi kantong kurang untuk menukar.'},
        {"nama": "terakhir_salah", "jenis": "fungsi", "tanda": "terakhir_salah()",
         "ket": "Mode tantang: True kalau langkah terakhir lawan memuat kata yang tidak ada di kamus."},
    ]
    _UMUM = '''
def tanggap():
    if info()["bisa_tantang"] and terakhir_salah():
        return {"tantang": True}
    if info()["tunggu_tantang"]:
        return "terima"
    return None
'''
    templates = [
        {"id": "tertinggi", "nama": "Skor Tertinggi", "ket": "Pasang langkah dengan skor tertinggi; kalau tidak ada, tukar keping.",
         "kode": _UMUM + '''
def aksi():
    t = tanggap()
    if t is not None:
        return t
    calon = langkah_calon()
    if calon:
        return calon[0]["aksi"]
    return tukar_saran()
'''},
        {"id": "banyak", "nama": "Banyak Keping", "ket": "Utamakan langkah yang memakai keping paling banyak (mengejar bonus pakai semua keping).",
         "kode": _UMUM + '''
def aksi():
    t = tanggap()
    if t is not None:
        return t
    terbaik = None
    for c in langkah_calon():
        if terbaik is None or (c["keping"], c["skor"]) > (terbaik["keping"], terbaik["skor"]):
            terbaik = c
    return terbaik["aksi"] if terbaik else tukar_saran()
'''},
        {"id": "hemat", "nama": "Hemat Kosong", "ket": "Simpan keping kosong (?) untuk langkah besar; tukar kalau langkah terbaik di bawah 6 poin.",
         "kode": _UMUM + '''
def aksi():
    t = tanggap()
    if t is not None:
        return t
    calon = [c for c in langkah_calon() if c["kosong"] == 0 or c["skor"] >= 20]
    if calon and calon[0]["skor"] >= 6:
        return calon[0]["aksi"]
    saran = tukar_saran()
    if saran == "lewat" and calon:
        return calon[0]["aksi"]
    return saran
'''},
    ]

    # ------------------------------------------------------------ setup
    def _set(self, cfg: dict[str, Any]) -> dict[str, Any]:
        if cfg["mode"] == "kata":
            return {"isi": SET_KATA, "rak": 7, "bingo": 50, "kosong": list(HURUF), "tukar_min": 7}
        st = SET_ANGKA.get(cfg["set_angka"], SET_ANGKA["100"])
        ops = ["+", KURANG] + ([KALI, BAGI] if any(f in (KALI, BAGI, "×/÷") for f, _, _ in st["isi"]) else [])
        isi, kosong = st["isi"], st["angka"] + ops + ["="]
        if cfg.get("mahir"):
            jml = KEPING_MAHIR.get(cfg["set_angka"], 3)
            isi = isi + [(x, jml, NILAI_MAHIR[x]) for x in MAHIR]
            kosong = kosong + list(MAHIR)
        return {"isi": isi, "rak": st["rak"], "bingo": 40, "kosong": kosong, "tukar_min": 5}

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg}
        st = self._set(cfg)
        s["mode"] = cfg["mode"]
        s["premi"] = buat_premi(cfg["mode"], rng(s, "papan") if cfg["papan_acak"] else None)
        kantong = [{"f": f, "p": p} for f, jml, p in st["isi"] for _ in range(jml)]
        rng(s, "kantong").shuffle(kantong)
        for i, t in enumerate(kantong):
            t["id"] = i
        s["kantong"] = kantong
        s["rak"] = [[] for _ in range(n)]
        for p in range(n):
            self._ambil(s, p, st["rak"])
        s["papan"] = [[None] * N for _ in range(N)]
        s["skor"] = [0] * n
        s["bingo"] = [0] * n
        s["giliran"] = 0
        s["langkah"] = 0            # nomor giliran (naik setiap aksi selesai)
        s["nol"] = 0                # giliran tanpa skor berturut-turut (lewat/tukar/tantangan gagal)
        s["riwayat"] = []
        s["terakhir"] = None        # langkah pasang terakhir (untuk sorotan & tantangan)
        s["tunggu_tantang"] = False
        s["akhir"] = None
        s["misi"] = self._misi(s) if cfg["misi"] else None
        menit = int(cfg.get("jam_catur") or 0)
        s["jam"] = [menit * 60.0] * n if menit > 0 else None   # sisa bank waktu (detik)
        s["lewat"] = [0.0] * n                                  # detik dipakai setelah bank habis
        return s

    # ------------------------------------------------------------ jam catur
    DARURAT = 30.0      # detik per giliran setelah bank waktu habis

    def batas_waktu(self, s, p):
        if not s.get("jam") or s["akhir"]:
            return None
        bank = s["jam"][p]
        return max(bank, 3.0) if bank > 0.5 else self.DARURAT

    def pakai_waktu(self, s, dipakai):
        if not s.get("jam"):
            return
        for p, t in dipakai.items():
            t = max(0.0, float(t))
            if s["jam"][p] > 0.5:
                s["jam"][p] = round(max(0.0, s["jam"][p] - t), 1)
            else:
                s["lewat"][p] = round(s["lewat"][p] + t, 1)

    @staticmethod
    def denda_waktu(lewat: float) -> int:
        """−10 poin untuk setiap menit (atau bagiannya) lewat waktu."""
        return -10 * math.ceil(lewat / 60 - 1e-9) if lewat > 0 else 0

    def _ambil(self, s, p, sampai: int) -> list[int]:
        ids = []
        while len(s["rak"][p]) < sampai and s["kantong"]:
            t = s["kantong"].pop()
            s["rak"][p].append(t)
            ids.append(t["id"])
        return ids

    def _misi(self, s) -> dict[str, Any]:
        daftar = MISI_ANGKA if s["mode"] == "angka" else MISI_KATA
        mid, teks, bonus = daftar[rng(s, "misi", s["langkah"]).randrange(len(daftar))]
        return {"id": mid, "teks": teks, "bonus": bonus}

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        return [] if s["akhir"] else [s["giliran"]]

    def over(self, s):
        return s["akhir"] is not None

    def _tim(self, s) -> bool:
        return bool(s["cfg"].get("tim")) and len(s["names"]) == 4

    def scores(self, s):
        sk = s["skor"]
        if self._tim(s):
            return [sk[p] + sk[(p + 2) % 4] for p in range(4)]
        return list(sk)

    def tiebreak(self, s):
        return list(s["bingo"])

    def _bisa_tantang(self, s, p) -> bool:
        t = s["terakhir"]
        return bool(s["cfg"].get("tantang") and s["mode"] == "kata" and t and t.get("bisa_ditantang")
                    and t["p"] != p and s["giliran"] == p)

    # ------------------------------------------------------------ tampilan
    def _isi_set(self, s) -> list[list[Any]]:
        return [[f, j, p] for f, j, p in self._set(s["cfg"])["isi"]]

    def _sisa_tak_terlihat(self, s, p: int | None) -> dict[str, int]:
        sisa = {f: j for f, j, _ in self._set(s["cfg"])["isi"]}
        for row in s["papan"]:
            for x in row:
                if x:
                    sisa[x["f"]] = sisa.get(x["f"], 0) - 1
        if p is not None:
            for t in s["rak"][p]:
                sisa[t["f"]] -= 1
        return sisa

    def public(self, s):
        n = s["names"]
        st = self._set(s["cfg"])
        v: dict[str, Any] = {
            "mode": s["mode"], "N": N, "tengah": list(TENGAH), "premi": s["premi"], "papan": s["papan"],
            "kantong": len(s["kantong"]), "rak_jumlah": {n[p]: len(r) for p, r in enumerate(s["rak"])},
            "skor": {n[p]: x for p, x in enumerate(self.scores(s))},
            "skor_sendiri": {n[p]: x for p, x in enumerate(s["skor"])},
            "giliran": None if s["akhir"] else n[s["giliran"]], "langkah": s["langkah"],
            "terakhir": self._terakhir_view(s), "riwayat": s["riwayat"], "akhir": s["akhir"],
            "isi_set": self._isi_set(s), "rak_isi": st["rak"], "bingo_bonus": st["bingo"],
            "pilihan_kosong": st["kosong"], "tukar_min": st["tukar_min"], "pecahan": bool(s["cfg"].get("pecahan", True)),
            "tantang": bool(s["cfg"].get("tantang")) and s["mode"] == "kata", "tunggu_tantang": s["tunggu_tantang"],
            "tim": self._tim(s), "misi": s["misi"], "bingo": {n[p]: x for p, x in enumerate(s["bingo"])},
            "sisa": self._sisa_tak_terlihat(s, None),
            "jam": {n[p]: x for p, x in enumerate(s["jam"])} if s.get("jam") else None,
            "lewat": {n[p]: x for p, x in enumerate(s["lewat"]) if x > 0} if s.get("jam") else None,
        }
        return v

    def _terakhir_view(self, s):
        t = s["terakhir"]
        if not t:
            return None
        out = {k: t[k] for k in ("pemain", "sel", "deret", "skor", "bingo", "langkah") if k in t}
        # mode tantang: sah/tidaknya kata baru terbuka setelah ditantang atau game selesai
        if s["akhir"] or not s["cfg"].get("tantang"):
            out["salah"] = t.get("salah", [])
        return out

    def observe(self, s, p):
        v = self.public(s)
        v.update({"saya": p, "nama_saya": s["names"][p], "rak": s["rak"][p], "sisa": self._sisa_tak_terlihat(s, p),
                  "bisa_tantang": self._bisa_tantang(s, p)})
        return v

    def full_view(self, s):
        v = self.public(s)
        v["rak_semua"] = {s["names"][p]: r for p, r in enumerate(s["rak"])}
        if s["terakhir"]:
            v["terakhir"] = {**v["terakhir"], "salah": s["terakhir"].get("salah", [])}
        return v

    def reveal(self, s):
        return {"rak": {s["names"][p]: [t["f"] for t in r] for p, r in enumerate(s["rak"])}}

    # ------------------------------------------------------------ aksi
    def _simbol(self, s, tile: dict[str, Any], sym: Any) -> str:
        f = tile["f"]
        st = self._set(s["cfg"])
        if s["mode"] == "kata":
            if f == "?":
                x = str(sym or "").strip().lower()
                if len(x) != 1 or x not in HURUF:
                    raise ActionError("pilih huruf untuk keping kosong")
                return x
            return f
        x = ALIAS.get(str(sym), str(sym)) if sym is not None else None
        if f == "+/-":
            if x not in ("+", KURANG):
                raise ActionError("pilih + atau − untuk keping +/−")
            return x
        if f == "×/÷":
            if x not in (KALI, BAGI):
                raise ActionError("pilih × atau ÷ untuk keping ×/÷")
            return x
        if f == "?":
            if x not in st["kosong"]:
                raise ActionError("pilih angka/operator/= untuk keping kosong")
            return x
        return f

    def _baca_pasang(self, a: Any) -> list[tuple[int, int, int, Any]]:
        raw = a.get("pasang") if isinstance(a, dict) else None
        if not isinstance(raw, list) or not raw:
            raise ActionError("tidak ada keping yang dipasang")
        out = []
        for it in raw:
            if isinstance(it, dict):
                r, c, i, sym = it.get("r"), it.get("c"), it.get("id"), it.get("s")
            elif isinstance(it, (list, tuple)) and len(it) in (3, 4):
                r, c, i = it[0], it[1], it[2]
                sym = it[3] if len(it) == 4 else None
            else:
                raise ActionError("format pasang: [baris, kolom, id_keping, simbol]")
            out.append((as_int(r, "baris"), as_int(c, "kolom"), as_int(i, "id keping"), sym))
        return out

    def _hitung(self, s, p: int, items: list[tuple[int, int, int, Any]]) -> dict[str, Any]:
        """Cek pemasangan dan hitung skornya. Tidak mengubah state."""
        papan = s["papan"]
        rak = {t["id"]: t for t in s["rak"][p]}
        if len(items) > len(rak):
            raise ActionError("keping yang dipasang lebih banyak dari isi rakmu")
        baru: dict[tuple[int, int], dict[str, Any]] = {}
        dipakai: set[int] = set()
        for r, c, tid, sym in items:
            if not (0 <= r < N and 0 <= c < N):
                raise ActionError("ada keping di luar papan")
            if papan[r][c] is not None:
                raise ActionError("petak itu sudah terisi")
            if (r, c) in baru:
                raise ActionError("dua keping di petak yang sama")
            if tid not in rak or tid in dipakai:
                raise ActionError("keping itu tidak ada di rakmu")
            dipakai.add(tid)
            t = rak[tid]
            baru[(r, c)] = {"f": t["f"], "s": self._simbol(s, t, sym), "p": t["p"], "id": tid}
        baris = {r for r, _ in baru}
        kolom = {c for _, c in baru}
        if len(baris) > 1 and len(kolom) > 1:
            raise ActionError("keping harus dalam satu baris atau satu kolom")

        def isi(r, c):
            if not (0 <= r < N and 0 <= c < N):
                return None
            return baru.get((r, c)) or papan[r][c]

        if len(baru) > 1:
            if len(baris) == 1:
                r = next(iter(baris))
                if any(isi(r, c) is None for c in range(min(kolom), max(kolom) + 1)):
                    raise ActionError("ada celah di antara keping")
            else:
                c = next(iter(kolom))
                if any(isi(r, c) is None for r in range(min(baris), max(baris) + 1)):
                    raise ActionError("ada celah di antara keping")
        kosong = all(x is None for row in papan for x in row)
        if kosong:
            if TENGAH not in baru:
                raise ActionError("langkah pertama harus menutupi bintang di tengah papan")
        else:
            nempel = any(papan[r + dr][c + dc] is not None for r, c in baru
                         for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= r + dr < N and 0 <= c + dc < N)
            if not nempel:
                raise ActionError("keping harus menempel keping yang sudah ada di papan")

        def deret(r, c, dr, dc):
            while isi(r - dr, c - dc) is not None:
                r, c = r - dr, c - dc
            out = []
            while isi(r, c) is not None:
                out.append((r, c))
                r, c = r + dr, c + dc
            return out

        arah = [(0, 1), (1, 0)]
        if len(baru) > 1:
            utama = (0, 1) if len(baris) == 1 else (1, 0)
            lain = (1, 0) if utama == (0, 1) else (0, 1)
            r0, c0 = next(iter(baru))
            semua = [deret(r0, c0, *utama)] + [deret(r, c, *lain) for r, c in sorted(baru)]
        else:
            r0, c0 = next(iter(baru))
            semua = [deret(r0, c0, *d) for d in arah]
        semua = [d for d in semua if len(d) >= 2]
        if not semua:
            raise ActionError("pasang minimal 2 keping yang membentuk deret" if kosong else
                              "keping harus membentuk deret dengan keping lain")
        cfg = s["cfg"]
        angka = s["mode"] == "angka"
        ketat = cfg.get("kamus") == "ketat"
        hasil, salah = [], []
        for d in semua:
            syms = [isi(r, c)["s"] for r, c in d]
            if angka:
                ok, alasan, nilai = cek_persamaan(syms, bulat=not cfg.get("pecahan", True))
                teks = teks_simbol(syms)
            else:
                teks = "".join(syms)
                ok, alasan, nilai = kata_sah(teks, ketat), "tidak ada di kamus", None
            dasar, kali = 0, 1
            for r, c in d:
                x = isi(r, c)
                pt = x["p"]
                if (r, c) in baru:
                    kode = s["premi"][r][c]
                    if kode == "K3":
                        pt *= 3
                    elif kode == "K2":
                        pt *= 2
                    elif kode == "E3":
                        kali *= 3
                    elif kode == "E2":
                        kali *= 2
                dasar += pt
            item = {"teks": teks, "skor": dasar * kali, "sel": [list(rc) for rc in d], "ok": ok,
                    "nilai": _fmt(nilai) if nilai is not None else None}
            if not ok:
                item["alasan"] = alasan
                salah.append(teks)
            hasil.append(item)
        st = self._set(cfg)
        bingo = len(baru) == st["rak"]
        total = sum(h["skor"] for h in hasil) + (st["bingo"] if bingo else 0)
        return {"baru": baru, "deret": hasil, "salah": salah, "bingo": bingo, "skor": total}

    def _cek_misi(self, s, h: dict[str, Any]) -> bool:
        m = s["misi"]
        if not m:
            return False
        mid = m["id"]
        syms = [x["s"] for x in h["baru"].values()]
        deret = h["deret"]
        if mid == "lima":
            return len(h["baru"]) >= 5
        if mid == "dua_deret":
            return len(deret) >= 2
        if s["mode"] == "angka":
            nilai = []
            for d in deret:
                try:
                    nilai.append(Fraction(d["nilai"]))
                except (TypeError, ValueError, ZeroDivisionError):
                    pass
            semua_teks = "".join(d["teks"] for d in deret)
            if mid == "bagi":
                return BAGI in syms
            if mid == "kali":
                return KALI in syms
            if mid == "besar":
                return any(abs(v) >= 100 for v in nilai)
            if mid == "nol":
                return any(v == 0 for v in nilai)
            if mid == "prima":
                return any(v.denominator == 1 and v.numerator > 1
                           and all(v.numerator % k for k in range(2, int(v.numerator ** 0.5) + 1)) for v in nilai)
            if mid == "negatif":
                return any(d["teks"].startswith("−") or "=−" in d["teks"] for d in deret)
            if mid == "dua_sama":
                return any(d["teks"].count("=") >= 2 for d in deret)
            if mid == "tiga_digit":
                import re
                return re.search(r"\d{3}", semua_teks) is not None
            return False
        kata = [d["teks"] for d in deret]
        if mid == "panjang":
            return any(len(w) >= 6 for w in kata)
        if mid == "mahal":
            return any(x["p"] >= 5 for x in h["baru"].values())
        if mid == "awalan":
            return any(w.startswith(("me", "ber", "di", "ter", "pe")) for w in kata)
        if mid == "akhiran":
            return any(w.endswith(("kan", "an", "i")) for w in kata)
        if mid == "vokal":
            return any(w[0] in "aiueo" for w in kata)
        if mid == "ganda":
            return any(any(w[k] == w[k + 1] for k in range(len(w) - 1)) for w in kata)
        return False

    def validate(self, s, p, a):
        if isinstance(a, str):
            a = {a.strip().lower(): True}
        if not isinstance(a, dict):
            raise ActionError('aksi tidak dikenal; pakai {"pasang": [...]}, {"tukar": [...]}, atau "lewat"')
        if s["tunggu_tantang"]:
            if a.get("tantang"):
                if not self._bisa_tantang(s, p):
                    raise ActionError("tidak ada langkah yang bisa ditantang")
                return {"tantang": True}
            if a.get("terima") or a.get("lewat"):
                return {"terima": True}
            raise ActionError("pemain terakhir sudah menghabiskan kepingnya: pilih tantang atau terima")
        if a.get("tantang"):
            if not self._bisa_tantang(s, p):
                raise ActionError("tidak ada langkah yang bisa ditantang")
            return {"tantang": True}
        if a.get("lewat") or a.get("terima"):
            return {"lewat": True}
        if "tukar" in a:
            ids = a.get("tukar")
            if not isinstance(ids, list) or not ids:
                raise ActionError("pilih keping yang mau ditukar")
            ids = [as_int(i, "id keping") for i in ids]
            punya = {t["id"] for t in s["rak"][p]}
            if len(set(ids)) != len(ids) or any(i not in punya for i in ids):
                raise ActionError("keping yang ditukar harus ada di rakmu")
            minimal = self._set(s["cfg"])["tukar_min"]
            if len(s["kantong"]) < minimal:
                raise ActionError(f"tukar hanya boleh kalau isi kantong minimal {minimal} (sekarang {len(s['kantong'])})")
            return {"tukar": ids}
        if "pasang" in a:
            items = self._baca_pasang(a)
            h = self._hitung(s, p, items)
            if h["salah"] and not (s["cfg"].get("tantang") and s["mode"] == "kata"):
                d = next(d for d in h["deret"] if not d["ok"])
                raise ActionError(f"\"{d['teks'].upper() if s['mode'] == 'kata' else d['teks']}\" tidak sah: {d['alasan']}")
            return {"pasang": [[r, c, i, h["baru"][(r, c)]["s"]] for r, c, i, _ in items]}
        raise ActionError('aksi tidak dikenal; pakai {"pasang": [...]}, {"tukar": [...]}, atau "lewat"')

    def default(self, s, p):
        return {"terima": True} if s["tunggu_tantang"] else {"lewat": True}

    def _lanjut(self, s):
        s["giliran"] = (s["giliran"] + 1) % len(s["names"])
        s["langkah"] += 1
        if s["cfg"].get("misi"):
            s["misi"] = self._misi(s)

    def _catat(self, s, item: dict[str, Any]):
        s["riwayat"].append({"no": len(s["riwayat"]) + 1, **item})

    def apply(self, s, actions):
        (p, a), = actions.items()
        n = s["names"]
        ev: list[dict[str, Any]] = []
        st = self._set(s["cfg"])
        if a.get("tantang"):
            self._tantangan(s, p, ev)
            return ev
        if a.get("terima"):
            # langkah penutup tidak ditantang: game selesai
            t = s["terakhir"]
            s["tunggu_tantang"] = False
            self._catat(s, {"pemain": n[p], "jenis": "terima", "skor": 0})
            self._selesai(s, "habis", ev, t["p"])
            return ev
        # aksi apa pun selain menantang menutup kesempatan menantang langkah sebelumnya
        if s["terakhir"]:
            s["terakhir"]["bisa_ditantang"] = False
        if a.get("lewat"):
            s["nol"] += 1
            self._catat(s, {"pemain": n[p], "jenis": "lewat", "skor": 0})
            ev.append({"jenis": "sn_lewat", "pemain": n[p]})
        elif "tukar" in a:
            ids = set(a["tukar"])
            balik = [t for t in s["rak"][p] if t["id"] in ids]
            s["rak"][p] = [t for t in s["rak"][p] if t["id"] not in ids]
            self._ambil(s, p, st["rak"])
            s["kantong"].extend(balik)
            rng(s, "tukar", s["langkah"]).shuffle(s["kantong"])
            s["nol"] += 1
            self._catat(s, {"pemain": n[p], "jenis": "tukar", "jumlah": len(balik), "skor": 0})
            ev.append({"jenis": "sn_tukar", "pemain": n[p], "jumlah": len(balik)})
        else:
            items = [(r, c, i, sym) for r, c, i, sym in a["pasang"]]
            h = self._hitung(s, p, items)
            for (r, c), x in h["baru"].items():
                s["papan"][r][c] = {"s": x["s"], "f": x["f"], "p": x["p"], "o": p, "n": s["langkah"]}
            dipakai = {x["id"] for x in h["baru"].values()}
            keluar = [t for t in s["rak"][p] if t["id"] in dipakai]
            s["rak"][p] = [t for t in s["rak"][p] if t["id"] not in dipakai]
            ambil = self._ambil(s, p, st["rak"])
            skor = h["skor"]
            bonus_misi = 0
            if self._cek_misi(s, h):
                bonus_misi = s["misi"]["bonus"]
                skor += bonus_misi
            s["skor"][p] += skor
            if h["bingo"]:
                s["bingo"][p] += 1
            s["nol"] = 0
            deret = [{k: d[k] for k in ("teks", "skor", "nilai")} for d in h["deret"]]
            s["terakhir"] = {"p": p, "pemain": n[p], "sel": [[r, c] for r, c in h["baru"]], "deret": deret,
                             "skor": skor, "bingo": h["bingo"], "langkah": s["langkah"], "salah": h["salah"],
                             "keping": keluar, "ambil": ambil, "misi": bonus_misi,
                             "bisa_ditantang": bool(s["cfg"].get("tantang") and s["mode"] == "kata")}
            self._catat(s, {"pemain": n[p], "jenis": "pasang", "deret": [d["teks"] for d in deret], "skor": skor,
                            "bingo": h["bingo"], "misi": bonus_misi})
            ev.append({"jenis": "sn_pasang", "pemain": n[p], "deret": [d["teks"] for d in deret], "skor": skor,
                       "bingo": h["bingo"], "misi": bonus_misi, "mode": s["mode"]})
            if not s["rak"][p] and not s["kantong"]:
                if s["terakhir"]["bisa_ditantang"]:
                    s["tunggu_tantang"] = True
                    self._lanjut(s)
                    return ev
                self._selesai(s, "habis", ev, p)
                return ev
        if s["nol"] >= 3 * len(n):
            self._selesai(s, "lewat", ev)
            return ev
        self._lanjut(s)
        return ev

    def _tantangan(self, s, p, ev):
        n = s["names"]
        t = s["terakhir"]
        q = t["p"]
        t["bisa_ditantang"] = False
        if t["salah"]:
            # langkah dibatalkan: keping kembali ke rak pemiliknya, keping yang baru diambil kembali ke kantong
            for r, c in t["sel"]:
                s["papan"][r][c] = None
            ambil = set(t["ambil"])
            kembali = [x for x in s["rak"][q] if x["id"] in ambil]
            s["rak"][q] = [x for x in s["rak"][q] if x["id"] not in ambil] + t["keping"]
            urut = {i: k for k, i in enumerate(t["ambil"])}
            for x in sorted(kembali, key=lambda x: -urut[x["id"]]):
                s["kantong"].append(x)
            s["skor"][q] -= t["skor"]
            if t["bingo"]:
                s["bingo"][q] -= 1
            self._catat(s, {"pemain": n[p], "jenis": "tantang", "hasil": "batal", "target": n[q],
                            "deret": t["salah"], "skor": -t["skor"]})
            ev.append({"jenis": "sn_tantang", "pemain": n[p], "target": n[q], "hasil": "batal", "kata": t["salah"]})
            s["terakhir"] = None
            s["tunggu_tantang"] = False
            # penantang tetap melanjutkan gilirannya
            return
        self._catat(s, {"pemain": n[p], "jenis": "tantang", "hasil": "sah", "target": n[q], "skor": 0})
        ev.append({"jenis": "sn_tantang", "pemain": n[p], "target": n[q], "hasil": "sah"})
        if s["tunggu_tantang"]:
            s["tunggu_tantang"] = False
            self._selesai(s, "habis", ev, q)
            return
        s["nol"] += 1
        if s["nol"] >= 3 * len(n):
            self._selesai(s, "lewat", ev)
            return
        self._lanjut(s)

    def _selesai(self, s, cara: str, ev, oleh: int | None = None):
        n = s["names"]
        sisa = [sum(t["p"] for t in r) for r in s["rak"]]
        ubah = [0] * len(n)
        if cara == "habis" and oleh is not None:
            lawan = sum(sisa[q] for q in range(len(n)) if q != oleh)
            if s["mode"] == "angka":
                ubah[oleh] = 2 * lawan
            else:
                ubah[oleh] = lawan
                for q in range(len(n)):
                    if q != oleh:
                        ubah[q] = -sisa[q]
        else:
            ubah = [-x for x in sisa]
        denda = [self.denda_waktu(x) for x in s.get("lewat") or [0.0] * len(n)]
        for q in range(len(n)):
            ubah[q] += denda[q]
            s["skor"][q] += ubah[q]
        s["akhir"] = {"cara": cara, "oleh": n[oleh] if oleh is not None else None,
                      "sisa": {n[q]: sisa[q] for q in range(len(n))}, "ubah": {n[q]: ubah[q] for q in range(len(n))},
                      "denda_waktu": {n[q]: denda[q] for q in range(len(n)) if denda[q]}}
        s["terakhir"] = s["terakhir"] and {**s["terakhir"], "bisa_ditantang": False}
        ev.append({"jenis": "sn_akhir", "cara": cara, "oleh": s["akhir"]["oleh"], "ubah": s["akhir"]["ubah"]})
        s["langkah"] += 1

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        from .susun_bot import cari

        def langkah_calon():
            if s["akhir"] or s["giliran"] != p or s["tunggu_tantang"]:
                return []
            return cari(self, s, p)[:30]

        def tukar_saran():
            st = self._set(s["cfg"])
            if len(s["kantong"]) < st["tukar_min"]:
                return "lewat"
            rak = s["rak"][p]
            hitung: dict[str, int] = {}
            buang = []
            for t in sorted(rak, key=lambda x: (-x["p"], x["id"])):
                hitung[t["f"]] = hitung.get(t["f"], 0) + 1
                if s["mode"] == "kata":
                    jelek = t["p"] >= 5 and t["f"] != "?" or hitung[t["f"]] > 2
                else:
                    jelek = (t["f"] == "=" and hitung[t["f"]] > 2) or (t["f"] in ("+", "-", "×", "÷") and hitung[t["f"]] > 1) \
                        or (t["f"].isdigit() and int(t["f"]) >= 13)
                if jelek:
                    buang.append(t["id"])
            if not buang:
                buang = [t["id"] for t in sorted(rak, key=lambda x: (-x["p"], x["id"]))[:3] if t["f"] != "?"] or [rak[0]["id"]]
            return {"tukar": buang}

        def terakhir_salah():
            t = s["terakhir"]
            return bool(t and t.get("salah"))

        return {"langkah_calon": langkah_calon, "tukar_saran": tukar_saran, "terakhir_salah": terakhir_salah}
