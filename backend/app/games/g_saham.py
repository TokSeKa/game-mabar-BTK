"""Saham Gorengan (ala Acquire): pasang petak untuk mendirikan & membesarkan perusahaan, beli sahamnya, dan raup bonus
pemegang saham terbesar saat perusahaan dicaplok perusahaan lain. Uang terbanyak di akhir menang."""
from __future__ import annotations

import math
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

BARIS, KOLOM = 9, 12
PT = [  # (nama, kelas harga 0–2, warna)
    ("Tahu Bulat", 0, "#d9a441"), ("Cireng", 0, "#c77d3a"), ("Bakwan", 1, "#5aa469"), ("Pisang Molen", 1, "#e0c341"),
    ("Risol", 1, "#d1665a"), ("Lumpia", 2, "#4f86c6"), ("Martabak", 2, "#8a5cc2"),
]
AMAN, TAMAT = 11, 41


def nama_petak(r: int, c: int) -> str:
    return f"{c + 1}{'ABCDEFGHI'[r]}"


def baca_petak(t: Any) -> tuple[int, int]:
    if not isinstance(t, str) or len(t) < 2 or t[-1].upper() not in "ABCDEFGHI" or not t[:-1].isdigit():
        raise ActionError("Petak tidak dikenal.")
    c, r = int(t[:-1]) - 1, "ABCDEFGHI".index(t[-1].upper())
    if not 0 <= c < KOLOM:
        raise ActionError("Petak tidak dikenal.")
    return r, c


def harga(kelas: int, ukuran: int) -> int:
    if ukuran < 2:
        return 0
    dasar = ukuran * 100 if ukuran <= 5 else 600 if ukuran <= 10 else 700 if ukuran <= 20 else 800 if ukuran <= 30 \
        else 900 if ukuran <= 40 else 1000
    return dasar + 100 * kelas


class SahamGorengan(Game):
    id = "saham"
    nama = "Saham Gorengan"
    ringkas = ("Dirikan perusahaan gorengan di papan 12×9, beli sahamnya, lalu biarkan perusahaan besar mencaplok yang "
               "kecil: pemegang saham terbesar dapat bonus. Uang terbanyak menang.")
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 6
    bot = True
    timer = 60
    label_skor = "Uang"
    settings = [
        Setting("modal", "Modal awal", "int", 6000, 1000, 20000),
        Setting("saham_rahasia", "Saham & uang pemain lain dirahasiakan", "bool", False, grup="informasi"),
    ]
    aturan = f"""
**Tujuan:** uang terbanyak di akhir game.

**Giliranmu:** 1) pasang satu petak dari tanganmu, 2) beli sampai 3 saham perusahaan yang sudah berdiri, 3) ambil petak baru.

- Petak yang menyambung ke petak lepas **mendirikan perusahaan** baru (pilih yang mana). Pendiri dapat 1 saham gratis.
- Petak yang menyambung ke satu perusahaan **membesarkannya**. Harga saham naik mengikuti ukuran perusahaan.
- Petak yang menyambungkan dua perusahaan atau lebih memicu **pencaplokan**: yang terbesar bertahan, yang lain bubar.
  Pemegang saham terbanyak perusahaan yang bubar dapat **bonus 10× harga saham**, terbanyak kedua **5×**. Lalu tiap
  pemegang saham memilih: **jual**, **tukar 2:1** dengan saham perusahaan yang bertahan, atau **simpan**.
- Perusahaan dengan {AMAN}+ petak **aman** (tidak bisa dicaplok).
- Saat ada perusahaan {TAMAT}+ petak atau semua perusahaan aman, pemain yang sedang giliran boleh **mengakhiri game**: semua
  bonus dibayar dan semua saham dijual.

Perusahaan murah: Tahu Bulat, Cireng · sedang: Bakwan, Pisang Molen, Risol · mahal: Lumpia, Martabak.
"""
    format_aksi = """`{"petak": "5C", "dirikan": nomor_pt, "bertahan": nomor_pt}`, `{"jual": n, "tukar": n}`,
`{"beli": {"0": 2, "5": 1}}`, tambahkan `"akhiri": true` untuk mengakhiri game (kalau syaratnya terpenuhi)."""
    format_info = """```
{ "fase": "pasang" | "jual" | "beli", "giliran": "Ani", "uang_saya": 5400, "saham_saya": [0, 2, 0, 0, 1, 0, 0],
  "tangan": [{"petak": "5C", "jenis": "biasa" | "dirikan" | "besar" | "gabung" | "tidak" | "mati", ...}, ...],
  "pt": [{"nama": "Tahu Bulat", "ukuran": 4, "harga": 400, "bank": 22, "aman": false, "aktif": true}, ...],
  "gabung": {"bubar": 2, "bertahan": 5, "giliran": "Ani"} atau None, "bisa_akhiri": false,
  "uang": {...}, "saham": {...} }          # uang & saham pemain lain (kalau tidak dirahasiakan)
```"""
    lib_docs = [
        {"nama": "pilihan_pasang", "jenis": "fungsi", "tanda": "pilihan_pasang()",
         "ket": 'Petak yang bisa dipasang: [{"aksi": {...}, "jenis": "dirikan", "pt": 3, "bonus_saya": 0, "saham_saya": 0}, ...]. '
                '"bonus_saya" = perkiraan bonusmu dari pencaplokan yang dipicu petak itu.'},
        {"nama": "pilihan_beli", "jenis": "fungsi", "tanda": "pilihan_beli()",
         "ket": 'Perusahaan yang sahamnya bisa kamu beli: [{"pt": 1, "harga": 400, "saya": 2, "lawan_maks": 3, "ukuran": 4, "aman": False, "bank": 20}, ...]. '
                '"lawan_maks" = saham terbanyak milik satu lawan (None kalau dirahasiakan).'},
        {"nama": "kekayaan", "jenis": "fungsi", "tanda": "kekayaan(kursi)",
         "ket": "Perkiraan kekayaan: uang + nilai jual saham (tanpa argumen = milikmu; None kalau dirahasiakan)."},
        {"nama": "pemimpin_lain", "jenis": "fungsi", "tanda": "pemimpin_lain()", "ket": "Kekayaan lawan terkaya (None kalau dirahasiakan)."},
    ]
    _UMUM = '''
def pasang(pendiri):
    terbaik, nilai = None, -9999
    for c in pilihan_pasang():
        n = c["bonus_saya"] / 100
        if c["jenis"] == "dirikan":
            n += 8 if pendiri else 4
        elif c["jenis"] == "besar":
            n += 1 + c["saham_saya"]
        elif c["jenis"] == "gabung":
            n += 2
        if n > nilai:
            terbaik, nilai = c, n
    if terbaik is None:
        return {"lewat": True}
    return terbaik["aksi"]


def beli(batas_harga, sisa_uang):
    uang = info()["uang_saya"]
    beli = {}
    total = 0
    calon = pilihan_beli()
    urut = sorted(calon, key=lambda c: (-(c["saya"] > 0 or c["ukuran"] <= 3), c["harga"]))
    for c in urut:
        if total >= 3:
            break
        if c["harga"] > batas_harga or c["aman"] and c["saya"] == 0:
            continue
        lawan = c["lawan_maks"] if c["lawan_maks"] is not None else 0
        perlu = min(3 - total, max(1, lawan + 1 - c["saya"]), c["bank"])
        while perlu > 0 and uang - c["harga"] >= sisa_uang:
            beli[str(c["pt"])] = beli.get(str(c["pt"]), 0) + 1
            uang -= c["harga"]
            total += 1
            perlu -= 1
    out = {"beli": beli}
    if info()["bisa_akhiri"]:
        pl = pemimpin_lain()
        if pl is None or kekayaan() > pl:
            out["akhiri"] = True
    return out


def jual(tukar_dulu):
    g = info()["gabung"]
    punya = info()["saham_saya"][g["bubar"]]
    if tukar_dulu:
        bank = info()["pt"][g["bertahan"]]["bank"]
        tukar = min(punya - punya % 2, bank * 2)
        return {"jual": 0, "tukar": tukar}
    return {"jual": punya, "tukar": 0}


def main(pendiri, batas_harga, sisa_uang, tukar_dulu):
    f = info()["fase"]
    if f == "pasang":
        if info()["bisa_akhiri"]:
            pl = pemimpin_lain()
            if pl is not None and kekayaan() > pl * 1.1:
                return {"akhiri": True}
        return pasang(pendiri)
    if f == "jual":
        return jual(tukar_dulu)
    return beli(batas_harga, sisa_uang)
'''
    templates = [
        {"id": "investor", "nama": "Investor", "ket": "Kejar mayoritas di perusahaan yang sudah dipegang, picu pencaplokan yang memberi bonus, tukar saham saat dicaplok.",
         "kode": _UMUM + '''
def aksi():
    return main(False, 900, 1000, True)
'''},
        {"id": "pendiri", "nama": "Pendiri", "ket": "Rajin mendirikan perusahaan baru dan membeli saham perusahaan kecil yang murah.",
         "kode": _UMUM + '''
def aksi():
    return main(True, 700, 500, True)
'''},
        {"id": "hemat", "nama": "Hemat", "ket": "Hanya membeli saham murah (≤ 500), menyimpan banyak uang, dan menjual semua saham saat dicaplok.",
         "kode": _UMUM + '''
def aksi():
    return main(False, 500, 2500, False)
'''},
    ]

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        kantong = [(r, c) for r in range(BARIS) for c in range(KOLOM)]
        rng({"seed": seed}, "petak").shuffle(kantong)
        s: dict[str, Any] = {
            "seed": seed, "names": list(names), "cfg": cfg, "papan": [[None] * KOLOM for _ in range(BARIS)],
            "kantong": [list(x) for x in kantong], "tangan": [[] for _ in range(n)], "uang": [int(cfg["modal"])] * n,
            "saham": [[0] * 7 for _ in range(n)], "bank": [25] * 7, "giliran": rng({"seed": seed}, "mulai").randrange(n),
            "fase": "pasang", "gabung": None, "riwayat": [], "langkah": 0, "selesai": False, "akhir": None, "putaran": 0,
        }
        for p in range(n):
            self._isi_tangan(s, p)
        return s

    def _isi_tangan(self, s, p):
        while len(s["tangan"][p]) < 6 and s["kantong"]:
            s["tangan"][p].append(s["kantong"].pop())

    # ------------------------------------------------------------ geometri & status
    def _ukuran(self, s, i: int) -> int:
        return sum(1 for row in s["papan"] for x in row if x == i)

    def _aktif(self, s) -> list[int]:
        ada = {x for row in s["papan"] for x in row if x is not None and x >= 0}
        return sorted(ada)

    def _tetangga(self, r, c):
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= r + dr < BARIS and 0 <= c + dc < KOLOM:
                yield r + dr, c + dc

    def status(self, s, r: int, c: int) -> dict[str, Any]:
        """Akibat memasang petak (r, c): biasa / dirikan / besar / gabung, atau tidak bisa."""
        papan = s["papan"]
        pt = {papan[x][y] for x, y in self._tetangga(r, c) if papan[x][y] is not None and papan[x][y] >= 0}
        lepas = any(papan[x][y] == -1 for x, y in self._tetangga(r, c))
        if not pt:
            if not lepas:
                return {"jenis": "biasa"}
            bebas = [i for i in range(7) if i not in self._aktif(s)]
            return {"jenis": "dirikan", "pilihan": bebas} if bebas else {"jenis": "tidak", "sebab": "Semua 7 perusahaan sudah berdiri."}
        if len(pt) == 1:
            return {"jenis": "besar", "pt": next(iter(pt))}
        ukuran = {i: self._ukuran(s, i) for i in pt}
        if sum(1 for x in ukuran.values() if x >= AMAN) >= 2:
            return {"jenis": "mati", "sebab": "Menyambungkan dua perusahaan aman."}
        maks = max(ukuran.values())
        return {"jenis": "gabung", "calon": sorted(i for i, x in ukuran.items() if x == maks), "pt": sorted(pt)}

    def bisa_akhiri(self, s) -> bool:
        aktif = self._aktif(s)
        if not aktif:
            return False
        uk = [self._ukuran(s, i) for i in aktif]
        return max(uk) >= TAMAT or all(x >= AMAN for x in uk)

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        if s["selesai"]:
            return []
        if s["fase"] == "jual":
            return [s["gabung"]["antre"][0]]
        return [s["giliran"]]

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["uang"]]

    def _info_pt(self, s) -> list[dict[str, Any]]:
        out = []
        for i, (nama, kelas, warna) in enumerate(PT):
            uk = self._ukuran(s, i)
            out.append({"nama": nama, "kelas": kelas, "warna": warna, "ukuran": uk, "harga": harga(kelas, uk),
                        "bank": s["bank"][i], "aman": uk >= AMAN, "aktif": uk >= 2})
        return out

    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        buka = viewer == "semua" or s["selesai"] or not s["cfg"]["saham_rahasia"]
        g = s["gabung"]
        v: dict[str, Any] = {
            "papan": s["papan"], "pt": self._info_pt(s), "fase": s["fase"], "langkah": s["langkah"],
            "giliran": n[s["giliran"]], "kantong": len(s["kantong"]), "riwayat": s["riwayat"][-25:],
            "bisa_akhiri": self.bisa_akhiri(s), "akhir": s["akhir"],
            "gabung": None if g is None else {"bubar": g["bubar"][0] if g["bubar"] else None, "bertahan": g["bertahan"],
                                              "giliran": n[g["antre"][0]] if g["antre"] else None},
        }
        if buka:
            v["uang"] = {n[p]: x for p, x in enumerate(s["uang"])}
            v["saham"] = {n[p]: x for p, x in enumerate(s["saham"])}
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p], "uang_saya": s["uang"][p], "saham_saya": s["saham"][p],
                  "tangan": [{"petak": nama_petak(r, c), **self.status(s, r, c)} for r, c in s["tangan"][p]]})
        return v

    # ------------------------------------------------------------ validasi
    def validate(self, s, p, a):
        if s["selesai"] or p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa objek.")
        akhiri = bool(a.get("akhiri"))
        if akhiri and not self.bisa_akhiri(s):
            raise ActionError("Game baru bisa diakhiri kalau ada perusahaan 41+ petak atau semua perusahaan aman.")
        f = s["fase"]
        if f == "pasang":
            if akhiri:
                return {"akhiri": True}
            if a.get("lewat"):
                if any(self.status(s, r, c)["jenis"] not in ("tidak", "mati") for r, c in s["tangan"][p]):
                    raise ActionError("Masih ada petak yang bisa dipasang.")
                return {"lewat": True}
            r, c = baca_petak(a.get("petak"))
            if [r, c] not in s["tangan"][p]:
                raise ActionError("Petak itu tidak ada di tanganmu.")
            st = self.status(s, r, c)
            out: dict[str, Any] = {"petak": [r, c]}
            if st["jenis"] in ("tidak", "mati"):
                raise ActionError(st["sebab"])
            if st["jenis"] == "dirikan":
                d = a.get("dirikan")
                d = as_int(d, "perusahaan") if d is not None else None
                if d not in st["pilihan"]:
                    raise ActionError("Pilih perusahaan yang didirikan.")
                out["dirikan"] = d
            if st["jenis"] == "gabung":
                if len(st["calon"]) == 1:
                    out["bertahan"] = st["calon"][0]
                else:
                    b = a.get("bertahan")
                    b = as_int(b, "perusahaan") if b is not None else None
                    if b not in st["calon"]:
                        raise ActionError("Ukuran seri: pilih perusahaan yang bertahan.")
                    out["bertahan"] = b
            return out
        if f == "jual":
            g = s["gabung"]
            d, b = g["bubar"][0], g["bertahan"]
            punya = s["saham"][p][d]
            jual, tukar = as_int(a.get("jual", 0), "jumlah jual"), as_int(a.get("tukar", 0), "jumlah tukar")
            if jual < 0 or tukar < 0 or tukar % 2 or jual + tukar > punya:
                raise ActionError(f"Kamu punya {punya} saham {PT[d][0]}. Tukar harus genap (2:1).")
            if tukar // 2 > s["bank"][b]:
                raise ActionError(f"Saham {PT[b][0]} di bank tinggal {s['bank'][b]}.")
            return {"jual": jual, "tukar": tukar}
        if f == "beli":
            beli = a.get("beli") or {}
            if not isinstance(beli, dict):
                raise ActionError("Format beli: {\"beli\": {\"nomor_pt\": jumlah}}.")
            rapi: dict[int, int] = {}
            for k, x in beli.items():
                i, j = as_int(k, "perusahaan"), as_int(x, "jumlah")
                if j < 0 or not 0 <= i < 7:
                    raise ActionError("Pembelian tidak valid.")
                if j:
                    rapi[i] = rapi.get(i, 0) + j
            info = self._info_pt(s)
            if sum(rapi.values()) > 3:
                raise ActionError("Maksimal 3 saham per giliran.")
            biaya = 0
            for i, j in rapi.items():
                if not info[i]["aktif"]:
                    raise ActionError(f"{PT[i][0]} belum berdiri.")
                if j > s["bank"][i]:
                    raise ActionError(f"Saham {PT[i][0]} di bank tinggal {s['bank'][i]}.")
                biaya += j * info[i]["harga"]
            if biaya > s["uang"][p]:
                raise ActionError("Uangmu tidak cukup.")
            return {"beli": rapi, "akhiri": akhiri}
        raise ActionError("Game sudah selesai.")

    def default(self, s, p):
        f = s["fase"]
        if f == "jual":
            return {"jual": 0, "tukar": 0}
        if f == "beli":
            return {"beli": {}}
        for r, c in s["tangan"][p]:          # bentuk aksi yang sudah tervalidasi (room memakainya langsung)
            st = self.status(s, r, c)
            if st["jenis"] in ("biasa", "besar"):
                return {"petak": [r, c]}
            if st["jenis"] == "dirikan":
                return {"petak": [r, c], "dirikan": st["pilihan"][0]}
            if st["jenis"] == "gabung":
                return {"petak": [r, c], "bertahan": st["calon"][0]}
        return {"lewat": True}

    # ------------------------------------------------------------ jalannya giliran
    def _log(self, s, ev, teks: str, **data):
        s["riwayat"].append(teks)
        ev.append({"jenis": "sg_info", "teks": teks, **data})

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        p = self.pending(s)[0]
        a = actions[p]
        f = s["fase"]
        if a.get("akhiri") and f == "pasang":
            self._akhiri(s, ev, s["names"][p])
        elif f == "pasang":
            self._pasang(s, p, a, ev)
        elif f == "jual":
            self._jual(s, p, a, ev)
        elif f == "beli":
            self._beli(s, p, a, ev)
        s["langkah"] += 1
        return ev

    def _isi(self, s, r, c, ke: int):
        """Petak (r, c) dan semua petak lepas/bubar yang tersambung menjadi milik perusahaan `ke`."""
        papan = s["papan"]
        papan[r][c] = ke
        tumpuk = [(r, c)]
        while tumpuk:
            x, y = tumpuk.pop()
            for xx, yy in self._tetangga(x, y):
                if papan[xx][yy] is not None and papan[xx][yy] != ke:
                    papan[xx][yy] = ke
                    tumpuk.append((xx, yy))

    def _pasang(self, s, p, a, ev):
        n = s["names"]
        if a.get("lewat"):
            self._log(s, ev, f"{n[p]} tidak punya petak yang bisa dipasang")
            s["fase"] = "beli"
            return
        r, c = a["petak"]
        s["tangan"][p].remove([r, c])
        st = self.status(s, r, c)
        nama = nama_petak(r, c)
        if st["jenis"] == "biasa":
            s["papan"][r][c] = -1
            self._log(s, ev, f"{n[p]} memasang {nama}")
        elif st["jenis"] == "dirikan":
            d = a["dirikan"]
            self._isi(s, r, c, d)
            if s["bank"][d] > 0:
                s["bank"][d] -= 1
                s["saham"][p][d] += 1
            self._log(s, ev, f"{n[p]} memasang {nama} dan mendirikan {PT[d][0]} (+1 saham gratis)", pt=d)
        elif st["jenis"] == "besar":
            self._isi(s, r, c, st["pt"])
            self._log(s, ev, f"{n[p]} memasang {nama}: {PT[st['pt']][0]} membesar")
        else:
            b = a["bertahan"]
            bubar = sorted((i for i in st["pt"] if i != b), key=lambda i: (-self._ukuran(s, i), i))
            s["papan"][r][c] = -1
            s["gabung"] = {"petak": [r, c], "bertahan": b, "bubar": bubar, "antre": [], "pemicu": p}
            self._log(s, ev, f"{n[p]} memasang {nama}: {PT[b][0]} mencaplok " + ", ".join(PT[i][0] for i in bubar), pt=b)
            self._mulai_bubar(s, ev)
            return
        s["fase"] = "beli"

    def _bonus(self, s, i: int, ev, label: str):
        n = s["names"]
        uk = self._ukuran(s, i)
        hg = harga(PT[i][1], uk)
        besar, kecil = 10 * hg, 5 * hg
        punya = {p: s["saham"][p][i] for p in range(len(n)) if s["saham"][p][i] > 0}
        if not punya:
            return
        bulat = lambda x: int(math.ceil(x / 100) * 100)                     # noqa: E731
        urut = sorted(set(punya.values()), reverse=True)
        satu = [p for p, x in punya.items() if x == urut[0]]
        bayar: dict[int, int] = {}
        if len(punya) == 1:
            bayar[satu[0]] = besar + kecil
        elif len(satu) > 1:
            for p in satu:
                bayar[p] = bulat((besar + kecil) / len(satu))
        else:
            bayar[satu[0]] = besar
            dua = [p for p, x in punya.items() if x == urut[1]]
            for p in dua:
                bayar[p] = bayar.get(p, 0) + bulat(kecil / len(dua))
        for p, x in bayar.items():
            s["uang"][p] += x
        self._log(s, ev, f"Bonus {PT[i][0]} ({label}): " + ", ".join(f"{n[p]} +{x}" for p, x in bayar.items()))

    def _mulai_bubar(self, s, ev):
        g = s["gabung"]
        while g["bubar"]:
            d = g["bubar"][0]
            self._bonus(s, d, ev, "bubar")
            k = len(s["names"])
            g["antre"] = [q for q in ((g["pemicu"] + j) % k for j in range(k)) if s["saham"][q][d] > 0]
            if g["antre"]:
                g["harga"] = harga(PT[d][1], self._ukuran(s, d))
                s["fase"] = "jual"
                return
            self._tutup_bubar(s)
        r, c = g["petak"]
        self._isi(s, r, c, g["bertahan"])
        s["gabung"] = None
        s["fase"] = "beli"

    def _tutup_bubar(self, s):
        g = s["gabung"]
        d = g["bubar"].pop(0)
        for row in s["papan"]:
            for y, x in enumerate(row):
                if x == d:
                    row[y] = g["bertahan"]

    def _jual(self, s, p, a, ev):
        n = s["names"]
        g = s["gabung"]
        d, b = g["bubar"][0], g["bertahan"]
        s["saham"][p][d] -= a["jual"] + a["tukar"]
        s["bank"][d] += a["jual"] + a["tukar"]
        s["uang"][p] += a["jual"] * g["harga"]
        dapat = a["tukar"] // 2
        s["saham"][p][b] += dapat
        s["bank"][b] -= dapat
        self._log(s, ev, f"{n[p]}: jual {a['jual']}, tukar {a['tukar']}→{dapat} {PT[b][0]}, simpan {s['saham'][p][d]} {PT[d][0]}")
        g["antre"].pop(0)
        if not g["antre"]:
            self._tutup_bubar(s)
            self._mulai_bubar(s, ev)

    def _beli(self, s, p, a, ev):
        n = s["names"]
        info = self._info_pt(s)
        for i, j in a["beli"].items():
            s["uang"][p] -= j * info[i]["harga"]
            s["saham"][p][i] += j
            s["bank"][i] -= j
        if a["beli"]:
            self._log(s, ev, f"{n[p]} membeli " + ", ".join(f"{j} {PT[i][0]}" for i, j in a["beli"].items()))
        if a.get("akhiri"):
            self._akhiri(s, ev, n[p])
            return
        self._buang_mati(s, p, ev)
        self._isi_tangan(s, p)
        self._giliran_berikut(s, ev)

    def _buang_mati(self, s, p, ev):
        mati = [t for t in s["tangan"][p] if self.status(s, *t)["jenis"] == "mati"]
        for t in mati:
            s["tangan"][p].remove(t)
        if mati:
            self._log(s, ev, f"{s['names'][p]} mengganti {len(mati)} petak mati")

    def _giliran_berikut(self, s, ev):
        k = len(s["names"])
        s["giliran"] = (s["giliran"] + 1) % k
        s["fase"] = "pasang"
        s["putaran"] += 1
        bisa = any(self.status(s, *t)["jenis"] not in ("tidak", "mati") for q in range(k) for t in s["tangan"][q])
        if (not s["kantong"] and not bisa) or s["putaran"] >= 400:
            self._akhiri(s, ev, None)

    def _akhiri(self, s, ev, oleh: str | None):
        n = s["names"]
        for i in self._aktif(s):
            self._bonus(s, i, ev, "akhir game")
        jual = {}
        for p in range(len(n)):
            total = 0
            for i in range(7):
                uk = self._ukuran(s, i)
                if s["saham"][p][i] and uk >= 2:
                    total += s["saham"][p][i] * harga(PT[i][1], uk)
            s["uang"][p] += total
            jual[n[p]] = total
        s["selesai"], s["fase"] = True, "selesai"
        s["akhir"] = {"oleh": oleh, "jual": jual}
        self._log(s, ev, ("Game diakhiri oleh " + oleh if oleh else "Petak habis, game selesai") + ". Semua saham dijual.")
        ev.append({"jenis": "sg_akhir", "uang": {n[p]: x for p, x in enumerate(s["uang"])}})

    # ------------------------------------------------------------ bot
    def _perkiraan_bonus(self, s, i: int, q: int) -> int:
        hg = harga(PT[i][1], self._ukuran(s, i))
        besar, kecil = 10 * hg, 5 * hg
        punya = {x: s["saham"][x][i] for x in range(len(s["names"])) if s["saham"][x][i] > 0}
        if q not in punya:
            return 0
        urut = sorted(set(punya.values()), reverse=True)
        satu = [x for x, v in punya.items() if v == urut[0]]
        if len(punya) == 1:
            return besar + kecil
        if q in satu:
            return (besar + kecil) // len(satu) if len(satu) > 1 else besar
        if len(satu) == 1 and len(urut) > 1 and punya[q] == urut[1]:
            return kecil // sum(1 for v in punya.values() if v == urut[1])
        return 0

    def bot_library(self, s, p, obs):
        buka = not s["cfg"]["saham_rahasia"]
        n = len(s["names"])

        def pilihan_pasang():
            if s["fase"] != "pasang" or self.pending(s) != [p]:
                return []
            out = []
            for r, c in s["tangan"][p]:
                st = self.status(s, r, c)
                j = st["jenis"]
                if j in ("tidak", "mati"):
                    continue
                if j == "dirikan":
                    for d in st["pilihan"]:
                        out.append({"aksi": {"petak": nama_petak(r, c), "dirikan": d}, "jenis": j, "pt": d, "bonus_saya": 0, "saham_saya": 0})
                elif j == "gabung":
                    for b in st["calon"]:
                        bonus = sum(self._perkiraan_bonus(s, i, p) for i in st["pt"] if i != b)
                        out.append({"aksi": {"petak": nama_petak(r, c), "bertahan": b}, "jenis": j, "pt": b, "bonus_saya": bonus,
                                    "saham_saya": s["saham"][p][b]})
                elif j == "besar":
                    out.append({"aksi": {"petak": nama_petak(r, c)}, "jenis": j, "pt": st["pt"], "bonus_saya": 0,
                                "saham_saya": s["saham"][p][st["pt"]]})
                else:
                    out.append({"aksi": {"petak": nama_petak(r, c)}, "jenis": j, "pt": None, "bonus_saya": 0, "saham_saya": 0})
            return out

        def pilihan_beli():
            if s["fase"] != "beli" or self.pending(s) != [p]:
                return []
            out = []
            for i, x in enumerate(self._info_pt(s)):
                if not x["aktif"] or x["bank"] <= 0 or x["harga"] > s["uang"][p]:
                    continue
                lawan = max((s["saham"][q][i] for q in range(n) if q != p), default=0) if buka else None
                out.append({"pt": i, "harga": x["harga"], "saya": s["saham"][p][i], "lawan_maks": lawan, "ukuran": x["ukuran"],
                            "aman": x["aman"], "bank": x["bank"]})
            return out

        def _kaya(q):
            info = self._info_pt(s)
            return s["uang"][q] + sum(s["saham"][q][i] * info[i]["harga"] for i in range(7))

        def kekayaan(q=None):
            q = p if q is None else as_int(q, "kursi")
            if not 0 <= q < n:
                raise ActionError(f"tidak ada kursi nomor {q}")
            if q != p and not buka:
                return None
            return _kaya(q)

        def pemimpin_lain():
            if not buka:
                return None
            return max(_kaya(q) for q in range(n) if q != p)

        return {"pilihan_pasang": pilihan_pasang, "pilihan_beli": pilihan_beli, "kekayaan": kekayaan, "pemimpin_lain": pemimpin_lain}
