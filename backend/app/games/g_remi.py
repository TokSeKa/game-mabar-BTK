"""Kartu Remi Nusantara: tiga permainan kartu remi populer dalam satu game (setting ``mode``).

- **Capsa Banting** (2–4 pemain): habiskan kartu dengan kombinasi tunggal/pasang/tris/5 kartu yang lebih tinggi; sisa kartu jadi minus.
- **Remi 41** (2–6 pemain): ambil-buang sampai tangan berisi kartu sejenis sebanyak mungkin; tepat 41 langsung menang ronde.
- **Cangkulan** (2–6 pemain): ikuti jenis kartu pembuka; tidak punya → mencangkul dari tumpukan. Habis duluan = juara.

Kode kartu sama dengan Poker: angka "23456789TJQKA" + jenis "s h d c" (misalnya "Th" = 10 hati). Semua pengocokan lewat rng(state).
"""

from __future__ import annotations

from itertools import combinations, product
from typing import Any

from .base import ActionError, Game, Setting, rng

ANGKA = "23456789TJQKA"
JENIS = "shdc"
DEK = [a + j for a in ANGKA for j in JENIS]
NAMA_JENIS = {"s": "♠", "h": "♥", "d": "♦", "c": "♣"}
NAMA_ANGKA = {"T": "10"}

# Capsa: 3 < 4 < … < K < A < 2 ; ♦ < ♣ < ♥ < ♠
C_ANGKA = "3456789TJQKA2"
C_JENIS = "dchs"
NAT = {a: i + 2 for i, a in enumerate(ANGKA)}          # nilai alami: 2..14 (A = 14)
BOM = ("empat", "straight flush")
URUT5 = {"straight": 1, "flush": 2, "full house": 3, "empat": 4, "straight flush": 5}
RONDE_BAWAAN = {"capsa": 5, "41": 5, "cangkul": 3}


def tulis(c: str) -> str:
    return NAMA_ANGKA.get(c[0], c[0]) + NAMA_JENIS[c[1]]


def cv(c: str) -> int:
    """Nilai kartu Capsa (angka dulu, lalu jenis)."""
    return C_ANGKA.index(c[0]) * 4 + C_JENIS.index(c[1])


def urut_capsa(kartu) -> list[str]:
    return sorted(kartu, key=cv)


def kombinasi(kartu) -> dict[str, Any] | None:
    """Kenali kombinasi Capsa. Hasil: {"jenis", "ukuran", "kuat" (tuple pembanding), "label"} atau None."""
    k = list(kartu)
    if len(set(k)) != len(k) or any(c not in DEK for c in k):
        return None
    n = len(k)
    angka = [c[0] for c in k]
    if n == 1:
        return {"jenis": "tunggal", "ukuran": 1, "kuat": (cv(k[0]),), "label": f"Tunggal {tulis(k[0])}"}
    if n in (2, 3):
        if len(set(angka)) != 1:
            return None
        top = max(k, key=cv)
        if n == 2:
            return {"jenis": "pasang", "ukuran": 2, "kuat": (cv(top),), "label": f"Pasang {NAMA_ANGKA.get(angka[0], angka[0])} (tertinggi {tulis(top)})"}
        return {"jenis": "tris", "ukuran": 3, "kuat": (C_ANGKA.index(angka[0]),), "label": f"Tris {NAMA_ANGKA.get(angka[0], angka[0])}"}
    if n != 5:
        return None
    hit: dict[str, int] = {}
    for a in angka:
        hit[a] = hit.get(a, 0) + 1
    flush = len({c[1] for c in k}) == 1
    nat = sorted(NAT[a] for a in angka)
    lurus, top_nat = False, 0
    if len(hit) == 5:
        if nat[-1] - nat[0] == 4:
            lurus, top_nat = True, nat[-1]
        elif nat == [2, 3, 4, 5, 14]:                      # A2345: A rendah, kartu puncak 5
            lurus, top_nat = True, 5
    if lurus:
        top = next(c for c in k if NAT[c[0]] == top_nat)
        jenis = "straight flush" if flush else "straight"
        dari = "A" if top_nat == 5 else NAMA_ANGKA.get(ANGKA[nat[0] - 2], ANGKA[nat[0] - 2])
        return {"jenis": jenis, "ukuran": 5, "kuat": (URUT5[jenis], top_nat, C_JENIS.index(top[1])),
                "label": f"{jenis.title()} {dari}–{tulis(top)}"}
    if flush:
        nilai = tuple(sorted((cv(c) for c in k), reverse=True))
        top = max(k, key=cv)
        return {"jenis": "flush", "ukuran": 5, "kuat": (2,) + nilai, "label": f"Flush {NAMA_JENIS[k[0][1]]} (tertinggi {tulis(top)})"}
    jumlah = sorted(hit.values())
    utama = max(hit, key=lambda a: (hit[a], C_ANGKA.index(a)))
    nm = NAMA_ANGKA.get(utama, utama)
    if jumlah == [2, 3]:
        return {"jenis": "full house", "ukuran": 5, "kuat": (3, C_ANGKA.index(utama)), "label": f"Full house {nm}"}
    if jumlah == [1, 4]:
        return {"jenis": "empat", "ukuran": 5, "kuat": (4, C_ANGKA.index(utama)), "label": f"Empat {nm} (bom)"}
    return None


def kalahkan(baru: dict, meja: dict | None, kartu_meja=None) -> bool:
    if meja is None:
        return True
    if baru["ukuran"] == meja["ukuran"]:
        return baru["kuat"] > meja["kuat"]
    # bom (empat+1 atau straight flush) mengalahkan tunggal 2 atau pasang 2
    return (baru["jenis"] in BOM and meja["jenis"] in ("tunggal", "pasang")
            and kartu_meja is not None and all(c[0] == "2" for c in kartu_meja))


def semua_kombinasi(tangan) -> list[list[str]]:
    """Semua kombinasi Capsa dari tangan (dibangun langsung per jenis, tidak mencoba semua 5 kartu)."""
    h = urut_capsa(tangan)
    per_angka: dict[str, list[str]] = {}
    per_jenis: dict[str, list[str]] = {}
    for c in h:
        per_angka.setdefault(c[0], []).append(c)
        per_jenis.setdefault(c[1], []).append(c)
    out: list[tuple[str, ...]] = [(c,) for c in h]
    for kk in per_angka.values():
        out += list(combinations(kk, 2)) + list(combinations(kk, 3))
    lima: set[tuple[str, ...]] = set()
    for awal in range(1, 11):                               # A2345 (A = 1) … 10JQKA
        urut = [ANGKA[(awal + i - 2) % 13] for i in range(5)]
        if all(a in per_angka for a in urut):
            for kk in product(*(per_angka[a] for a in urut)):
                lima.add(tuple(urut_capsa(kk)))
    for kk in per_jenis.values():
        for x in combinations(kk, 5):
            lima.add(tuple(x))
    for a, kk in per_angka.items():
        lain = [c for c in h if c[0] != a]
        for tr in combinations(kk, 3):
            for b, kb in per_angka.items():
                if b != a:
                    for ps in combinations(kb, 2):
                        lima.add(tuple(urut_capsa(tr + ps)))
        if len(kk) == 4:
            for c in lain:
                lima.add(tuple(urut_capsa(kk + [c])))
    out += sorted(lima)
    return [list(kk) for kk in out if kombinasi(kk)]


def nilai41(c: str) -> int:
    return 11 if c[0] == "A" else 10 if c[0] in "TJQK" else int(c[0])


def skor41(kartu) -> int:
    """Jumlah jenis terbanyak − jumlah kartu jenis lain."""
    if not kartu:
        return 0
    per = {j: 0 for j in JENIS}
    for c in kartu:
        per[c[1]] += nilai41(c)
    tot = sum(per.values())
    return 2 * max(per.values()) - tot


def jenis_utama(kartu) -> str:
    per = {j: 0 for j in JENIS}
    for c in kartu:
        per[c[1]] += nilai41(c)
    return max(JENIS, key=lambda j: (per[j], -JENIS.index(j)))


def nat_urut(c: str) -> tuple[int, int]:
    return (NAT[c[0]], JENIS.index(c[1]))


class KartuRemi(Game):
    id = "remi"
    nama = "Kartu Remi Nusantara"
    ringkas = "Tiga permainan kartu remi favorit: Capsa Banting, Remi 41, dan Cangkulan. Bisa lawan bot."
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 6
    bot = True
    timer = 30
    label_skor = "Poin"
    jeda_pada = ("rm_ronde",)
    jeda_hasil = 5.0
    hint_aksi = '{"keluar": [kartu…]} / {"lewat": true} (Capsa), {"ambil": "tumpukan"|"buangan"} lalu {"buang": kartu, "ketuk": bool} (41), {"main": kartu} (Cangkulan)'
    settings = [
        Setting("mode", "Permainan", "pilihan", "capsa",
                pilihan=[["capsa", "Capsa Banting (2–4 pemain)"], ["41", "Remi 41 (2–6 pemain)"], ["cangkul", "Cangkulan (2–6 pemain)"]]),
        Setting("ronde", "Jumlah ronde", "int", 0, 0, 10, ket="0 = bawaan permainan (Capsa & 41: 5, Cangkulan: 3)."),
    ]
    aturan = """
Pilih permainannya di pengaturan **Permainan**. Kartu remi biasa 52 lembar.

**Capsa Banting** (2–4 pemain)
- 4 pemain 13 kartu; 3 pemain 17 kartu (sisa 1 kartu ke pemegang kartu terkecil); 2 pemain 13 kartu (sisanya tidak dipakai).
- Urutan angka **3 < 4 < … < K < A < 2**, urutan jenis **♦ < ♣ < ♥ < ♠**.
- Pemegang kartu terkecil (biasanya **3♦**) membuka, dan kombinasi pertamanya harus berisi kartu itu.
- Kombinasi: **tunggal**, **pasang**, **tris**, atau **5 kartu**: straight < flush < full house < empat+1 < straight flush.
  Straight dibandingkan dari kartu puncaknya (A boleh di A2345 atau 10JQKA, tidak boleh berputar seperti JQKA2); flush dari
  kartu tertinggi. Kombinasi harus berukuran sama dan lebih tinggi dari meja.
- **Bom** (empat+1 atau straight flush) boleh mengalahkan tunggal 2 atau pasang 2.
- **Lewat**: yang sudah lewat tidak ikut lagi sampai meja bersih. Kalau semua lewat, pemain terakhir yang mengeluarkan kartu
  memulai kombinasi bebas.
- Ronde selesai saat ada yang habis kartunya. Sisa kartu jadi **minus**: ×2 kalau ≥ 10 kartu, ×3 kalau belum mengeluarkan satu
  kartu pun. Bawaan 5 ronde; minus paling sedikit menang.

**Remi 41** (2–6 pemain, 4 kartu per pemain)
- Giliran: **ambil** 1 kartu dari tumpukan tertutup atau kartu buangan teratas pemain sebelummu, lalu **buang** 1 kartu.
- Nilai: A = 11, K/Q/J/10 = 10, kartu lain sesuai angka. **Skor tangan** = jumlah jenis terbanyak − jumlah kartu jenis lain.
- Tepat **41** (A + tiga kartu bernilai 10 sejenis) → ronde langsung selesai.
- **Ketuk**: setelah membuang boleh mengetuk → tiap pemain lain dapat satu giliran terakhir, lalu semua membuka kartu.
  Tumpukan habis → ronde selesai. Skor tangan ditambahkan ke total; bawaan 5 ronde, total tertinggi menang.

**Cangkulan** (2–6 pemain, 7 kartu per pemain)
- Satu kartu tumpukan dibuka untuk menentukan jenis trik pertama.
- Tiap pemain wajib mengikuti jenis kartu pembuka trik. Tidak punya → **mencangkul** otomatis dari tumpukan sampai dapat jenis
  itu (tumpukan habis → lewat).
- Kartu tertinggi (A tertinggi) menang trik dan membuka trik berikutnya dengan kartu bebas.
- Urutan habis kartu = peringkat; yang terakhir masih memegang kartu kalah. Poin per ronde = jumlah pemain − 1 − peringkat.
  Bawaan 3 ronde.
"""
    format_aksi = """- **Capsa**: `{"keluar": ["3d", "3s"]}` atau `{"lewat": true}` (lewat hanya kalau meja tidak kosong).
- **41**: fase `ambil`: `{"ambil": "tumpukan"}` / `{"ambil": "buangan"}`; fase `buang`: `{"buang": "Kh", "ketuk": false}`.
- **Cangkulan**: `{"main": "Ah"}`. Mencangkul dijalankan server; kamu hanya dapat giliran kalau punya kartu sah.
- Semua aksi yang sah ada di `langkah_sah()` (Capsa: urut dari kombinasi terlemah)."""
    format_info = """```
{ "mode": "capsa" | "41" | "cangkul", "ronde": 2, "ronde_maks": 5, "giliran": 1,
  "tangan": ["3d", "5c", ...],            # kartumu (urut)
  "jumlah_kartu": [13, 12, 13, 13], "total": [-4, 0, -12, -6],
  # Capsa
  "meja": {"kartu": ["9s"], "jenis": "tunggal", "oleh": 3} atau None, "lewat": [0, 2], "buka": "3d" atau None,
  # 41
  "fase": "ambil" | "buang", "tumpukan": 30, "buang": [["Kh", "2c"], [...], ...], "buangan_ambil": "2c" atau None,
  "ketuk": {"oleh": 2, "sisa": 1} atau None,
  # Cangkulan
  "kartu_buka": "7h", "jenis_trik": "h" atau None, "trik": [[0, "9h"], [1, "Jh"]], "habis": [2],
  "riwayat": [ {"ronde": 1, "poin": [0, -4, -26, -6]} ] }
```"""
    lib_docs = [
        {"nama": "mode", "jenis": "fungsi", "tanda": "mode()", "ket": 'Permainan yang dipakai: "capsa", "41", atau "cangkul".'},
        {"nama": "tangan", "jenis": "fungsi", "tanda": "tangan()", "ket": "Daftar kartumu, urut dari terkecil."},
        {"nama": "langkah_sah", "jenis": "fungsi", "tanda": "langkah_sah()",
         "ket": "Semua aksi yang sah sekarang. Capsa: urut dari kombinasi terlemah, `{\"lewat\": true}` di akhir kalau boleh lewat."},
        {"nama": "nilai_kombinasi", "jenis": "fungsi", "tanda": "nilai_kombinasi(kartu)",
         "ket": 'Kombinasi Capsa dari daftar kartu: {"jenis": "pasang", "label": "Pasang K", "bom": False} atau None kalau bukan kombinasi.'},
        {"nama": "skor_tangan", "jenis": "fungsi", "tanda": "skor_tangan(kartu)", "ket": "Skor 41 untuk daftar kartu (tanpa argumen = tanganmu)."},
        {"nama": "nilai_kartu", "jenis": "fungsi", "tanda": "nilai_kartu(k)", "ket": "Nilai kartu di 41: A = 11, 10/J/Q/K = 10, lainnya sesuai angka."},
        {"nama": "jenis_terbanyak", "jenis": "fungsi", "tanda": "jenis_terbanyak(kartu)", "ket": 'Jenis ("s", "h", "d", "c") dengan jumlah nilai 41 terbesar (tanpa argumen = tanganmu).'},
    ]
    _UMUM = '''
def capsa_hemat():
    keluar = [a for a in langkah_sah() if "keluar" in a]
    if not keluar:
        return {"lewat": True}
    biasa = [a for a in keluar if not nilai_kombinasi(a["keluar"])["bom"]]
    if info()["meja"] is None:
        for uk in [5, 3, 2, 1]:
            pil = [a for a in biasa if len(a["keluar"]) == uk]
            if pil:
                return pil[0]
        return keluar[0]
    if biasa:
        return biasa[0]
    if len(tangan()) <= 6:
        return keluar[0]
    return {"lewat": True}


def main41(batas_ketuk):
    t = tangan()
    if info()["fase"] == "ambil":
        b = info()["buangan_ambil"]
        if b is not None and b[1] == jenis_terbanyak() and nilai_kartu(b) >= 7:
            return {"ambil": "buangan"}
        if info()["tumpukan"] == 0 and b is not None:
            return {"ambil": "buangan"}
        return {"ambil": "tumpukan"}
    utama = jenis_terbanyak()
    lain = [k for k in t if k[1] != utama]
    calon = lain if lain else t
    buang = calon[0]
    for k in calon:
        if nilai_kartu(k) < nilai_kartu(buang):
            buang = k
    sisa = [k for k in t if k != buang]
    ketuk = info()["ketuk"] is None and skor_tangan(sisa) >= batas_ketuk
    return {"buang": buang, "ketuk": ketuk}


def cangkul_rendah():
    return langkah_sah()[0]
'''
    templates = [
        {"id": "hemat", "nama": "Hemat", "ket": "Capsa: kombinasi terkecil yang menang, bom disimpan. 41: ketuk di skor ≥ 30. Cangkulan: kartu terkecil.",
         "kode": _UMUM + '''
def aksi():
    if mode() == "capsa":
        return capsa_hemat()
    if mode() == "41":
        return main41(30)
    return cangkul_rendah()
'''},
        {"id": "banting", "nama": "Banting", "ket": "Capsa: keluarkan kombinasi paling banyak kartu dan paling kuat. 41: ketuk di skor ≥ 25. Cangkulan: kartu terbesar.",
         "kode": _UMUM + '''
def aksi():
    sah = langkah_sah()
    if mode() == "capsa":
        keluar = [a for a in sah if "keluar" in a]
        if not keluar:
            return {"lewat": True}
        terbesar = keluar[-1]
        for a in keluar:
            if len(a["keluar"]) > len(terbesar["keluar"]):
                terbesar = a
        return terbesar
    if mode() == "41":
        return main41(25)
    return sah[-1]
'''},
        {"id": "kumpul", "nama": "Kumpul Jenis", "ket": "41: kumpulkan satu jenis, ketuk di skor ≥ 35. Capsa & Cangkulan: hemat.",
         "kode": _UMUM + '''
def aksi():
    if mode() == "41":
        return main41(35)
    if mode() == "capsa":
        return capsa_hemat()
    return cangkul_rendah()
'''},
        {"id": "buangtinggi", "nama": "Buang Tinggi", "ket": "Cangkulan: buang kartu tertinggi supaya menang trik dan memilih jenis. Lainnya: hemat.",
         "kode": _UMUM + '''
def aksi():
    if mode() == "cangkul":
        return langkah_sah()[-1]
    if mode() == "41":
        return main41(30)
    return capsa_hemat()
'''},
    ]

    # ------------------------------------------------------------ pengaturan
    def cek_pemain(self, cfg, n):
        if (cfg or {}).get("mode", "capsa") == "capsa" and n > 4:
            return "Capsa Banting maksimal 4 pemain. Pilih Remi 41 atau Cangkulan untuk 5–6 pemain."
        return None

    def _ronde_maks(self, cfg):
        return int(cfg["ronde"]) or RONDE_BAWAAN[cfg["mode"]]

    # ------------------------------------------------------------ mulai
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n, "mode": cfg["mode"],
                             "ronde": 0, "ronde_maks": self._ronde_maks(cfg), "total": [0] * n, "riwayat": [],
                             "log": [], "selesai": False}
        self._ronde_baru(s, [])
        return s

    def _ronde_baru(self, s, ev):
        s["ronde"] += 1
        n, m = s["n"], s["mode"]
        dek = list(DEK)
        rng(s, "dek", s["ronde"]).shuffle(dek)
        s["log"] = []
        if m == "capsa":
            per = 13 if n in (2, 4) else 52 // n
            tangan = [dek[i * per:(i + 1) * per] for i in range(n)]
            sisa = dek[n * per:] if n != 2 else []
            buka = min((c for t in tangan for c in t), key=cv)
            pb = next(p for p in range(n) if buka in tangan[p])
            tangan[pb] += sisa
            s.update(tangan=[urut_capsa(t) for t in tangan], meja=None, lewat=[], buka=buka, giliran=pb,
                     sudah_keluar=[False] * n)
        elif m == "41":
            tangan = [dek[i * 4:(i + 1) * 4] for i in range(n)]
            s.update(tangan=[sorted(t, key=nat_urut) for t in tangan], tumpukan=dek[n * 4:], buang=[[] for _ in range(n)],
                     fase="ambil", ketuk=None, giliran=(s["ronde"] - 1) % n)
        else:
            tangan = [dek[i * 7:(i + 1) * 7] for i in range(n)]
            tump = dek[n * 7:]
            buka = tump.pop()
            mulai = (s["ronde"] - 1) % n
            s.update(tangan=[sorted(t, key=nat_urut) for t in tangan], tumpukan=tump, kartu_buka=buka, jenis_trik=buka[1],
                     trik=[], habis=[], perlu=[(mulai + i) % n for i in range(n)], pembuka=mulai, giliran=mulai)
            self._lanjut_cangkul(s, ev)
        ev.append({"jenis": "rm_mulai", "ronde": s["ronde"], "mode": m})

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        return [] if s["selesai"] else [s["giliran"]]

    def _view(self, s, buka_semua: bool):
        n, m = s["n"], s["mode"]
        v: dict[str, Any] = {"mode": m, "ronde": s["ronde"], "ronde_maks": s["ronde_maks"], "giliran": s["giliran"],
                             "total": list(s["total"]), "jumlah_kartu": [len(t) for t in s["tangan"]],
                             "riwayat": [dict(r) for r in s["riwayat"][-4:]], "log": list(s["log"][-8:]),
                             "selesai": s["selesai"]}
        if m == "capsa":
            v.update(meja=dict(s["meja"]) if s["meja"] else None, lewat=list(s["lewat"]), buka=s["buka"],
                     kunci_giliran=f"{s['ronde']}:{s['giliran']}:{len(s['log'])}")
        elif m == "41":
            prev = (s["giliran"] - 1) % n
            v.update(fase=s["fase"], tumpukan=len(s["tumpukan"]), buang=[list(b) for b in s["buang"]],
                     buangan_ambil=s["buang"][prev][-1] if s["buang"][prev] and s["fase"] == "ambil" else None,
                     ketuk=dict(s["ketuk"]) if s["ketuk"] else None,
                     kunci_giliran=f"{s['ronde']}:{s['giliran']}:{s['fase']}:{len(s['log'])}")
        else:
            v.update(tumpukan=len(s["tumpukan"]), kartu_buka=s["kartu_buka"], jenis_trik=s["jenis_trik"],
                     trik=[list(x) for x in s["trik"]], habis=list(s["habis"]),
                     kunci_giliran=f"{s['ronde']}:{s['giliran']}:{len(s['log'])}")
        if buka_semua:
            v["semua_tangan"] = [list(t) for t in s["tangan"]]
        return v

    def public(self, s):
        return self._view(s, s["selesai"])

    def full_view(self, s):
        return self._view(s, True)

    def observe(self, s, p):
        v = {**self._view(s, s["selesai"]), "saya": p, "nama_saya": s["names"][p], "tangan": list(s["tangan"][p])}
        if not s["selesai"] and s["giliran"] == p:
            sah = self._sah(s, p)
            if s["mode"] == "capsa":
                v["sah"] = {",".join(a["keluar"]): kombinasi(a["keluar"])["label"] for a in sah if "keluar" in a}
            elif s["mode"] == "cangkul":
                v["sah"] = [a["main"] for a in sah]
        return v

    # ------------------------------------------------------------ aksi sah
    def _sah(self, s, p) -> list[dict[str, Any]]:
        if s["selesai"] or s["giliran"] != p:
            return []
        m, t = s["mode"], s["tangan"][p]
        if m == "capsa":
            meja = s["meja"]
            mk = kombinasi(meja["kartu"]) if meja else None
            out = []
            for kk in semua_kombinasi(t):
                if s["buka"] and s["buka"] not in kk:
                    continue
                k = kombinasi(kk)
                if kalahkan(k, mk, meja and meja["kartu"]):
                    out.append((k["ukuran"], k["kuat"], kk))
            out.sort(key=lambda x: (x[0], x[1]))
            res: list[dict[str, Any]] = [{"keluar": kk} for _, _, kk in out]
            if meja is not None:
                res.append({"lewat": True})
            return res
        if m == "41":
            if s["fase"] == "ambil":
                prev = (p - 1) % s["n"]
                res = [{"ambil": "tumpukan"}] if s["tumpukan"] else []
                if s["buang"][prev]:
                    res.append({"ambil": "buangan"})
                return res
            res = [{"buang": c, "ketuk": False} for c in t]
            if s["ketuk"] is None:
                res += [{"buang": c, "ketuk": True} for c in t]
            return res
        j = s["jenis_trik"]
        boleh = [c for c in t if j is None or c[1] == j]
        return [{"main": c} for c in sorted(boleh, key=nat_urut)]

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Bukan giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        m, t = s["mode"], s["tangan"][p]
        if m == "capsa":
            if a.get("lewat") is True:
                if s["meja"] is None:
                    raise ActionError("Meja kosong: kamu harus mengeluarkan kombinasi.")
                return {"lewat": True}
            kk = a.get("keluar")
            if not isinstance(kk, (list, tuple)) or not kk or not all(isinstance(c, str) for c in kk):
                raise ActionError('Kirim {"keluar": [kartu…]} atau {"lewat": true}.')
            if len(set(kk)) != len(kk) or any(c not in t for c in kk):
                raise ActionError("Kartu itu tidak ada di tanganmu.")
            k = kombinasi(kk)
            if k is None:
                raise ActionError("Bukan kombinasi Capsa (tunggal, pasang, tris, atau 5 kartu).")
            if s["buka"] and s["buka"] not in kk:
                raise ActionError(f"Kombinasi pertama harus berisi {tulis(s['buka'])}.")
            if not kalahkan(k, kombinasi(s["meja"]["kartu"]) if s["meja"] else None, s["meja"] and s["meja"]["kartu"]):
                raise ActionError("Kombinasi itu tidak mengalahkan kartu di meja.")
            return {"keluar": urut_capsa(kk)}
        if m == "41":
            if s["fase"] == "ambil":
                dari = a.get("ambil")
                if dari not in ("tumpukan", "buangan"):
                    raise ActionError('Kirim {"ambil": "tumpukan"} atau {"ambil": "buangan"}.')
                if dari == "tumpukan" and not s["tumpukan"]:
                    raise ActionError("Tumpukan habis.")
                if dari == "buangan" and not s["buang"][(p - 1) % s["n"]]:
                    raise ActionError("Belum ada kartu buangan dari pemain sebelummu.")
                return {"ambil": dari}
            c = a.get("buang")
            if c not in t:
                raise ActionError('Kirim {"buang": kartu, "ketuk": false} dengan kartu dari tanganmu.')
            ketuk = bool(a.get("ketuk", False))
            if ketuk and s["ketuk"] is not None:
                raise ActionError("Sudah ada yang mengetuk.")
            return {"buang": c, "ketuk": ketuk}
        c = a.get("main")
        if c not in t:
            raise ActionError('Kirim {"main": kartu} dengan kartu dari tanganmu.')
        if s["jenis_trik"] is not None and c[1] != s["jenis_trik"]:
            raise ActionError(f"Wajib mengikuti jenis {NAMA_JENIS[s['jenis_trik']]}.")
        return {"main": c}

    def default(self, s, p):
        m, t = s["mode"], s["tangan"][p]
        if m == "capsa":
            if s["meja"] is not None:
                return {"lewat": True}
            return {"keluar": [s["buka"] or urut_capsa(t)[0]]}
        if m == "41":
            if s["fase"] == "ambil":
                return {"ambil": "tumpukan" if s["tumpukan"] else "buangan"}
            utama = jenis_utama(t)
            calon = [c for c in t if c[1] != utama] or list(t)
            return {"buang": min(calon, key=lambda c: (nilai41(c), nat_urut(c))), "ketuk": False}
        return self._sah(s, p)[0]

    # ------------------------------------------------------------ jalan
    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        p = s["giliran"]
        try:
            a = self.validate(s, p, actions.get(p))
        except ActionError:
            a = self.default(s, p)
        getattr(self, "_jalan_" + {"capsa": "capsa", "41": "e41", "cangkul": "cangkul"}[s["mode"]])(s, p, a, ev)
        return ev

    def _catat(self, s, teks):
        s["log"].append(teks)

    # Capsa ---------------------------------------------------------
    def _jalan_capsa(self, s, p, a, ev):
        n, nm = s["n"], s["names"]
        if "lewat" in a:
            s["lewat"].append(p)
            self._catat(s, f"{nm[p]} lewat")
            ev.append({"jenis": "rm_lewat", "p": nm[p]})
        else:
            kk = a["keluar"]
            k = kombinasi(kk)
            for c in kk:
                s["tangan"][p].remove(c)
            s["sudah_keluar"][p] = True
            s["buka"] = None
            s["meja"] = {"kartu": kk, "jenis": k["jenis"], "label": k["label"], "oleh": p}
            self._catat(s, f"{nm[p]}: {k['label']}")
            ev.append({"jenis": "rm_keluar", "p": nm[p], "kartu": kk, "label": k["label"]})
            if not s["tangan"][p]:
                minus = []
                for q in range(n):
                    sisa = len(s["tangan"][q])
                    kali = 3 if not s["sudah_keluar"][q] else 2 if sisa >= 10 else 1
                    minus.append(-sisa * kali)
                self._akhir_ronde(s, minus, ev, nm[p])
                return
        owner = s["meja"]["oleh"]
        q = (p + 1) % n
        while q != owner and q in s["lewat"]:
            q = (q + 1) % n
        if q == owner:
            s["meja"], s["lewat"] = None, []
            self._catat(s, f"Semua lewat: {nm[q]} bebas membuka")
            ev.append({"jenis": "rm_bersih", "p": nm[q]})
        s["giliran"] = q

    # 41 -------------------------------------------------------------
    def _jalan_e41(self, s, p, a, ev):
        n, nm = s["n"], s["names"]
        if s["fase"] == "ambil":
            if a["ambil"] == "tumpukan":
                c = s["tumpukan"].pop()
                self._catat(s, f"{nm[p]} mengambil dari tumpukan")
            else:
                c = s["buang"][(p - 1) % n].pop()
                self._catat(s, f"{nm[p]} mengambil {tulis(c)} dari buangan")
            s["tangan"][p] = sorted(s["tangan"][p] + [c], key=nat_urut)
            s["fase"] = "buang"
            ev.append({"jenis": "rm_ambil", "p": nm[p], "dari": a["ambil"], "kartu": c if a["ambil"] == "buangan" else None})
            return
        c = a["buang"]
        s["tangan"][p].remove(c)
        s["buang"][p].append(c)
        self._catat(s, f"{nm[p]} membuang {tulis(c)}" + (" dan MENGETUK" if a["ketuk"] else ""))
        ev.append({"jenis": "rm_buang", "p": nm[p], "kartu": c, "ketuk": a["ketuk"]})
        if skor41(s["tangan"][p]) == 41:
            ev.append({"jenis": "rm_41", "p": nm[p]})
            self._catat(s, f"{nm[p]} mendapat 41!")
            return self._akhir_ronde(s, [skor41(t) for t in s["tangan"]], ev, nm[p])
        if a["ketuk"]:
            s["ketuk"] = {"oleh": p, "sisa": n - 1}
        elif s["ketuk"] is not None:
            s["ketuk"]["sisa"] -= 1
        if (s["ketuk"] is not None and s["ketuk"]["sisa"] <= 0) or not s["tumpukan"]:
            sk = [skor41(t) for t in s["tangan"]]
            return self._akhir_ronde(s, sk, ev, nm[max(range(n), key=lambda q: (sk[q], -q))])
        s["fase"], s["giliran"] = "ambil", (p + 1) % n

    # Cangkulan -----------------------------------------------------
    def _lanjut_cangkul(self, s, ev):
        """Maju ke pemain berikutnya yang harus bermain di trik ini (mencangkul otomatis). Selesaikan trik kalau semua sudah."""
        nm = s["names"]
        while True:
            while s["perlu"]:
                q = s["perlu"][0]
                t = s["tangan"][q]
                if not t:
                    s["perlu"].pop(0)
                    continue
                j = s["jenis_trik"]
                if j is None or any(c[1] == j for c in t):
                    s["giliran"] = q
                    return
                ambil = 0
                while s["tumpukan"]:
                    c = s["tumpukan"].pop()
                    t.append(c)
                    ambil += 1
                    if c[1] == j:
                        break
                t.sort(key=nat_urut)
                if ambil:
                    self._catat(s, f"{nm[q]} mencangkul {ambil} kartu")
                    ev.append({"jenis": "rm_cangkul", "p": nm[q], "jumlah": ambil})
                if any(c[1] == j for c in t):
                    s["giliran"] = q
                    return
                self._catat(s, f"{nm[q]} lewat (tumpukan habis)")
                ev.append({"jenis": "rm_lewat", "p": nm[q]})
                s["perlu"].pop(0)
            # trik selesai
            if s["trik"]:
                pem = max(s["trik"], key=lambda x: nat_urut(x[1]))[0]
                self._catat(s, f"{nm[pem]} menang trik")
                ev.append({"jenis": "rm_trik", "p": nm[pem], "kartu": [c for _, c in s["trik"]]})
            else:
                pem = s["pembuka"]
            aktif = [q for q in range(s["n"]) if s["tangan"][q]]
            if len(aktif) <= 1:
                return self._akhir_cangkul(s, ev)
            mulai = pem
            while not s["tangan"][mulai]:
                mulai = (mulai + 1) % s["n"]
            s["trik"], s["jenis_trik"], s["pembuka"] = [], None, mulai
            s["perlu"] = [(mulai + i) % s["n"] for i in range(s["n"]) if s["tangan"][(mulai + i) % s["n"]]]
            # pembuka trik baru selalu punya kartu → giliran langsung
            s["giliran"] = mulai
            return

    def _akhir_cangkul(self, s, ev):
        n = s["n"]
        urut = list(s["habis"]) + [q for q in range(n) if q not in s["habis"]]
        poin = [0] * n
        for r, q in enumerate(urut):
            poin[q] = n - 1 - r
        self._akhir_ronde(s, poin, ev, s["names"][urut[0]])

    def _jalan_cangkul(self, s, p, a, ev):
        nm = s["names"]
        c = a["main"]
        s["tangan"][p].remove(c)
        if s["jenis_trik"] is None:
            s["jenis_trik"] = c[1]
        s["trik"].append([p, c])
        if s["perlu"] and s["perlu"][0] == p:
            s["perlu"].pop(0)
        self._catat(s, f"{nm[p]} main {tulis(c)}")
        ev.append({"jenis": "rm_main", "p": nm[p], "kartu": c})
        if not s["tangan"][p]:
            s["habis"].append(p)
            self._catat(s, f"{nm[p]} habis kartu (peringkat {len(s['habis'])})")
            ev.append({"jenis": "rm_habis", "p": nm[p], "peringkat": len(s["habis"])})
            if sum(1 for t in s["tangan"] if t) <= 1:
                return self._akhir_cangkul(s, ev)
        self._lanjut_cangkul(s, ev)

    # ------------------------------------------------------------ ronde
    def _akhir_ronde(self, s, poin, ev, pemenang):
        n = s["n"]
        for q in range(n):
            s["total"][q] += poin[q]
        r: dict[str, Any] = {"ronde": s["ronde"], "poin": list(poin), "pemenang": pemenang}
        if s["mode"] == "41":
            r["tangan"] = [list(t) for t in s["tangan"]]
        elif s["mode"] == "capsa":
            r["sisa"] = [len(t) for t in s["tangan"]]
        s["riwayat"].append(r)
        ev.append({"jenis": "rm_ronde", "ronde": s["ronde"], "pemenang": pemenang,
                   "poin": {s["names"][q]: poin[q] for q in range(n)}})
        if s["ronde"] >= s["ronde_maks"]:
            s["selesai"] = True
            s["semua_akhir"] = [list(t) for t in s["tangan"]]
            ev.append({"jenis": "rm_akhir"})
        else:
            self._ronde_baru(s, ev)

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["total"]]

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        def mode():
            return s["mode"]

        def tangan():
            return list(s["tangan"][p])

        def langkah_sah():
            return self._sah(s, p)

        def nilai_kombinasi(kartu):
            if not isinstance(kartu, (list, tuple)):
                raise ActionError("nilai_kombinasi butuh daftar kartu")
            k = kombinasi([str(c) for c in kartu])
            return None if k is None else {"jenis": k["jenis"], "label": k["label"], "bom": k["jenis"] in BOM}

        def _kartu(kartu):
            if kartu is None:
                return list(s["tangan"][p])
            if not isinstance(kartu, (list, tuple)) or any(str(c) not in DEK for c in kartu):
                raise ActionError("butuh daftar kode kartu seperti ['Ah', 'Ks']")
            return [str(c) for c in kartu]

        def skor_tangan(kartu=None):
            return skor41(_kartu(kartu))

        def nilai_kartu(k):
            if str(k) not in DEK:
                raise ActionError(f"bukan kode kartu: {k}")
            return nilai41(str(k))

        def jenis_terbanyak(kartu=None):
            return jenis_utama(_kartu(kartu))

        return {"mode": mode, "tangan": tangan, "langkah_sah": langkah_sah, "nilai_kombinasi": nilai_kombinasi,
                "skor_tangan": skor_tangan, "nilai_kartu": nilai_kartu, "jenis_terbanyak": jenis_terbanyak}

    def reveal(self, s):
        return {"tangan": s.get("semua_akhir")}
