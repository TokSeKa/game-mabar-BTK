"""Kudeta (ala Coup): tiap pemain punya 2 kartu peran rahasia (pengaruh). Boleh mengaku peran apa saja untuk memakai
kemampuannya; orang lain boleh menantang atau memblok. Kehilangan kedua kartu = keluar. Yang terakhir bertahan menang."""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

BENDAHARA, PEMBUNUH, PANGLIMA, DUTA, PERMAISURI = "Bendahara", "Pembunuh", "Panglima", "Duta", "Permaisuri"
PERAN = [BENDAHARA, PEMBUNUH, PANGLIMA, DUTA, PERMAISURI]
# aksi: (peran yang diakui, biaya, butuh target, bisa diblok oleh, siapa yang boleh memblok)
AKSI: dict[str, dict[str, Any]] = {
    "pendapatan": {"klaim": None, "biaya": 0, "target": False, "blok": [], "label": "Pendapatan +1"},
    "bantuan": {"klaim": None, "biaya": 0, "target": False, "blok": [BENDAHARA], "label": "Bantuan asing +2"},
    "kudeta": {"klaim": None, "biaya": 7, "target": True, "blok": [], "label": "Kudeta (bayar 7)"},
    "pajak": {"klaim": BENDAHARA, "biaya": 0, "target": False, "blok": [], "label": "Pajak +3"},
    "bunuh": {"klaim": PEMBUNUH, "biaya": 3, "target": True, "blok": [PERMAISURI], "label": "Bunuh (bayar 3)"},
    "rampas": {"klaim": PANGLIMA, "biaya": 0, "target": True, "blok": [PANGLIMA, DUTA], "label": "Rampas 2 koin"},
    "tukar": {"klaim": DUTA, "biaya": 0, "target": False, "blok": [], "label": "Tukar kartu"},
}


class Kudeta(Game):
    id = "kudeta"
    nama = "Kudeta"
    ringkas = ("Dua kartu peran rahasia, satu meja penuh pembohong. Akui peran apa saja, tantang yang mencurigakan, "
               "blok serangan, dan jadilah yang terakhir bertahan.")
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 6
    bot = True
    timer = 30
    jeda_pada, jeda_hasil = ("kd_keluar",), 2.5
    label_skor = "Peringkat"
    settings = [
        Setting("koin_awal", "Koin awal", "int", 2, 0, 6),
    ]
    aturan = f"""
**Tujuan:** jadi pemain terakhir yang masih punya kartu.

Tiap pemain mulai dengan **2 kartu peran rahasia** dan 2 koin. Kehilangan kartu = kartunya dibuka; dua-duanya terbuka = keluar.

**Aksi di giliranmu** (boleh mengaku peran yang tidak kamu punya!):
- Pendapatan +1 · Bantuan asing +2 (bisa diblok {BENDAHARA}) · **Kudeta** bayar 7: lawan kehilangan 1 kartu (wajib kalau
  koinmu 10+).
- {BENDAHARA}: **Pajak** +3, dan memblok bantuan asing.
- {PEMBUNUH}: **Bunuh** bayar 3: lawan kehilangan 1 kartu (bisa diblok {PERMAISURI}).
- {PANGLIMA}: **Rampas** 2 koin dari lawan (bisa diblok {PANGLIMA} atau {DUTA}).
- {DUTA}: **Tukar**: ambil 2 kartu dari tumpukan, simpan yang kamu mau, kembalikan sisanya.

**Tantang:** siapa pun boleh menantang pengakuan peran (aksi maupun blok). Kalau yang ditantang memang punya kartunya,
penantang kehilangan 1 kartu dan kartu yang ditunjukkan ditukar baru. Kalau bohong, ia kehilangan 1 kartu dan aksinya
batal (koin bunuh dikembalikan).
"""
    format_aksi = """Giliranmu: `{"aksi": "pajak"}` / `{"aksi": "bunuh", "target": kursi}` ... Saat menanggapi: `"lewat"`,
`"tantang"`, `{"blok": "Permaisuri"}`. Kehilangan kartu: `{"buang": nomor_kartu}`. Tukar: `{"simpan": [nomor, ...]}`."""

    format_info = """```
{ "fase": "aksi" | "respon" | "respon_blok" | "buang" | "tukar", "giliran": "Ani",
  "pemain": [{"nama": "Ani", "koin": 3, "hidup": true, "kartu": [null, "Duta"], "buka": [false, true]}, ...],
  "kartu_saya": [{"r": "Bendahara", "buka": false}, {"r": "Duta", "buka": true}],
  "aksi": {"pemain": "Budi", "jenis": "bunuh", "klaim": "Pembunuh", "target": "Ani"} atau None,
  "blok": {"pemain": "Ani", "klaim": "Permaisuri"} atau None,
  "pilihan_tukar": ["Duta", "Pembunuh", "Panglima"], "simpan_berapa": 1 }     # hanya saat kamu menukar
```"""
    lib_docs = [
        {"nama": "punya", "jenis": "fungsi", "tanda": "punya(peran)", "ket": "True kalau kamu memegang peran itu (kartu tertutup)."},
        {"nama": "peluang_punya", "jenis": "fungsi", "tanda": "peluang_punya(kursi, peran)",
         "ket": "Perkiraan peluang (0–1) pemain itu memegang peran tersebut, dihitung dari kartu yang belum kamu lihat."},
        {"nama": "aksi_sekarang", "jenis": "fungsi", "tanda": "aksi_sekarang()",
         "ket": 'Aksi yang sedang berjalan dengan nomor kursi: {"jenis", "pelaku", "target", "klaim", "blok_oleh", "blok_klaim"} atau None.'},
        {"nama": "lawan_hidup", "jenis": "fungsi", "tanda": "lawan_hidup()", "ket": "Nomor kursi lawan yang masih bermain."},
        {"nama": "koin", "jenis": "fungsi", "tanda": "koin(kursi)", "ket": "Koin pemain itu (tanpa argumen = koinmu)."},
        {"nama": "kartu_hidup", "jenis": "fungsi", "tanda": "kartu_hidup(kursi)", "ket": "Banyaknya kartu tertutup pemain itu (tanpa argumen = milikmu)."},
    ]
    _UMUM = '''
NILAI = {"Pembunuh": 5, "Bendahara": 4, "Permaisuri": 3, "Panglima": 2, "Duta": 1}


def target_terkuat():
    terbaik, nilai = None, -1
    for q in lawan_hidup():
        n = kartu_hidup(q) * 10 + koin(q)
        if n > nilai:
            terbaik, nilai = q, n
    return terbaik


def buang_termurah():
    kartu = info()["kartu_saya"]
    pilih, nilai = None, 99
    for i in range(len(kartu)):
        if not kartu[i]["buka"] and NILAI[kartu[i]["r"]] < nilai:
            pilih, nilai = i, NILAI[kartu[i]["r"]]
    return {"buang": pilih}


def simpan_terbaik():
    pil = info()["pilihan_tukar"]
    urut = sorted(range(len(pil)), key=lambda i: -NILAI[pil[i]])
    return {"simpan": urut[:info()["simpan_berapa"]]}


def aksi_giliran(bohong):
    t = target_terkuat()
    if koin() >= 7:
        return {"aksi": "kudeta", "target": t}
    if (punya("Pembunuh") or bohong) and koin() >= 3 and t is not None:
        return {"aksi": "bunuh", "target": t}
    if punya("Bendahara") or bohong:
        return {"aksi": "pajak"}
    kaya = None
    for q in lawan_hidup():
        if koin(q) >= 2 and (kaya is None or koin(q) > koin(kaya)):
            kaya = q
    if punya("Panglima") and kaya is not None:
        return {"aksi": "rampas", "target": kaya}
    if punya("Duta"):
        return {"aksi": "tukar"}
    return {"aksi": "pendapatan"}


def tanggap(ambang_tantang, bohong_blok):
    a = aksi_sekarang()
    f = info()["fase"]
    if f == "respon_blok":
        if a["pelaku"] == saya() and peluang_punya(a["blok_oleh"], a["blok_klaim"]) < ambang_tantang:
            return "tantang"
        return "lewat"
    sasaran_saya = a["target"] == saya()
    if a["jenis"] == "bunuh" and sasaran_saya:
        if punya("Permaisuri") or (bohong_blok and kartu_hidup() == 1):
            return {"blok": "Permaisuri"}
    if a["jenis"] == "rampas" and sasaran_saya:
        if punya("Panglima"):
            return {"blok": "Panglima"}
        if punya("Duta"):
            return {"blok": "Duta"}
    if a["jenis"] == "bantuan" and punya("Bendahara"):
        return {"blok": "Bendahara"}
    if a["klaim"] is not None and (sasaran_saya or a["jenis"] == "pajak"):
        if peluang_punya(a["pelaku"], a["klaim"]) < ambang_tantang:
            return "tantang"
    return "lewat"


def main(bohong, ambang_tantang, bohong_blok):
    f = info()["fase"]
    if f == "aksi":
        return aksi_giliran(bohong)
    if f == "buang":
        return buang_termurah()
    if f == "tukar":
        return simpan_terbaik()
    return tanggap(ambang_tantang, bohong_blok)
'''
    templates = [
        {"id": "jujur", "nama": "Jujur", "ket": "Hanya memakai peran yang benar-benar dipegang; menantang kalau peluang lawan jujur < 25%.",
         "kode": _UMUM + '''
def aksi():
    return main(False, 0.25, False)
'''},
        {"id": "bohong", "nama": "Pembohong", "ket": "Mengaku Bendahara/Pembunuh walau tidak punya, dan memblok bunuh dengan Permaisuri palsu saat tinggal satu kartu.",
         "kode": _UMUM + '''
def aksi():
    return main(True, 0.12, True)
'''},
        {"id": "tantang", "nama": "Penantang", "ket": "Jujur saat beraksi, tapi rajin menantang (peluang lawan jujur < 50%).",
         "kode": _UMUM + '''
def aksi():
    return main(False, 0.5, False)
'''},
    ]

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg, "langkah": 0, "kocok": 0}
        dek = [r for r in PERAN for _ in range(3)]
        rng(s, "dek").shuffle(dek)
        s["kartu"] = [[{"r": dek.pop(), "buka": False} for _ in range(2)] for _ in range(n)]
        s.update({"dek": dek, "koin": [int(cfg["koin_awal"])] * n, "giliran": rng(s, "mulai").randrange(n),
                  "fase": "aksi", "aksi": None, "blok": None, "antre": [], "tunggu": None, "tukar": None,
                  "keluar": [], "riwayat": [], "selesai": False})
        return s

    def _hidup(self, s, p: int) -> bool:
        return any(not k["buka"] for k in s["kartu"][p])

    def _pemain_hidup(self, s) -> list[int]:
        return [p for p in range(len(s["names"])) if self._hidup(s, p)]

    def _punya(self, s, p: int, peran: str) -> int | None:
        for i, k in enumerate(s["kartu"][p]):
            if not k["buka"] and k["r"] == peran:
                return i
        return None

    def _kocok(self, s):
        s["kocok"] += 1
        rng(s, "kocok", s["kocok"]).shuffle(s["dek"])

    def _ganti(self, s, p: int, i: int):
        """Kartu yang terbukti jujur dikembalikan ke tumpukan, lalu ambil kartu baru."""
        s["dek"].append(s["kartu"][p][i]["r"])
        self._kocok(s)
        s["kartu"][p][i] = {"r": s["dek"].pop(), "buka": False}

    # ------------------------------------------------------------ giliran
    def _penanggap(self, s) -> list[int]:
        a = s["aksi"]
        if s["fase"] == "respon_blok":
            return [p for p in self._pemain_hidup(s) if p != s["blok"]["pemain"]]
        return [p for p in self._pemain_hidup(s) if p != a["pemain"]]

    def pending(self, s):
        f = s["fase"]
        if f == "aksi":
            return [s["giliran"]]
        if f in ("respon", "respon_blok"):
            return self._penanggap(s)
        if f == "buang":
            return [s["tunggu"]]
        if f == "tukar":
            return [s["aksi"]["pemain"]]
        return []

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        n = len(s["names"])
        out = [0.0] * n
        for k, p in enumerate(s["keluar"]):
            out[p] = float(k)
        for p in self._pemain_hidup(s):
            out[p] = float(n - 1)
        return out

    # ------------------------------------------------------------ tampilan
    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        semua = viewer == "semua" or s["selesai"]
        a, b = s["aksi"], s["blok"]
        v: dict[str, Any] = {
            "fase": s["fase"], "langkah": s["langkah"], "giliran": n[s["giliran"]], "dek": len(s["dek"]),
            "pemain": [{"nama": n[p], "koin": s["koin"][p], "hidup": self._hidup(s, p),
                        "kartu": [k["r"] if (k["buka"] or semua) else None for k in s["kartu"][p]],
                        "buka": [k["buka"] for k in s["kartu"][p]]} for p in range(len(n))],
            "aksi": None if a is None else {"pemain": n[a["pemain"]], "jenis": a["jenis"], "label": AKSI[a["jenis"]]["label"],
                                            "klaim": AKSI[a["jenis"]]["klaim"],
                                            "target": n[a["target"]] if a.get("target") is not None else None},
            "blok": None if b is None else {"pemain": n[b["pemain"]], "klaim": b["klaim"]},
            "tunggu": n[s["tunggu"]] if s["fase"] == "buang" else None,
            "riwayat": s["riwayat"][-14:], "keluar": [n[p] for p in s["keluar"]],
            "info_aksi": {k: {"label": x["label"], "klaim": x["klaim"], "biaya": x["biaya"], "target": x["target"], "blok": x["blok"]}
                          for k, x in AKSI.items()},
        }
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p], "kartu_saya": [dict(k) for k in s["kartu"][p]]})
        if s["fase"] == "tukar" and s["aksi"]["pemain"] == p:
            v["pilihan_tukar"] = s["tukar"]["pilihan"]
            v["simpan_berapa"] = s["tukar"]["k"]
        return v

    # ------------------------------------------------------------ validasi
    def validate(self, s, p, a):
        if s["selesai"] or p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        f = s["fase"]
        if f == "aksi":
            if not isinstance(a, dict) or not isinstance(a.get("aksi"), str) or a["aksi"] not in AKSI:
                raise ActionError("Pilih aksi: " + ", ".join(AKSI) + ".")
            j = a["aksi"]
            info = AKSI[j]
            if s["koin"][p] >= 10 and j != "kudeta":
                raise ActionError("Koinmu 10 atau lebih: wajib Kudeta.")
            if s["koin"][p] < info["biaya"]:
                raise ActionError(f"Koin kurang: {info['label']} butuh {info['biaya']} koin.")
            out: dict[str, Any] = {"aksi": j}
            if info["target"]:
                t = as_int(a.get("target"), "target")
                if t == p or not 0 <= t < len(s["names"]) or not self._hidup(s, t):
                    raise ActionError("Pilih lawan yang masih bermain.")
                out["target"] = t
            return out
        if f in ("respon", "respon_blok"):
            if a == "lewat":
                return "lewat"
            if a == "tantang":
                if f == "respon" and not AKSI[s["aksi"]["jenis"]]["klaim"]:
                    raise ActionError("Aksi ini tidak mengaku peran, jadi tidak bisa ditantang.")
                return "tantang"
            if isinstance(a, dict) and "blok" in a and f == "respon":
                info = AKSI[s["aksi"]["jenis"]]
                if not isinstance(a["blok"], str) or a["blok"] not in info["blok"]:
                    raise ActionError("Aksi ini tidak bisa diblok dengan peran itu.")
                if s["aksi"]["jenis"] != "bantuan" and s["aksi"].get("target") != p:
                    raise ActionError("Hanya sasaran aksi yang boleh memblok.")
                return {"blok": a["blok"]}
            raise ActionError("Pilih: lewat, tantang, atau blok.")
        if f == "buang":
            i = as_int(a.get("buang") if isinstance(a, dict) else a, "nomor kartu")
            if not 0 <= i < 2 or s["kartu"][p][i]["buka"]:
                raise ActionError("Pilih kartumu yang masih tertutup.")
            return {"buang": i}
        if f == "tukar":
            pil = a.get("simpan") if isinstance(a, dict) else None
            k = s["tukar"]["k"]
            if not isinstance(pil, list) or len(pil) != k or len(set(pil)) != k:
                raise ActionError(f"Pilih tepat {k} kartu untuk disimpan.")
            idx = [as_int(x, "nomor kartu") for x in pil]
            if any(not 0 <= x < len(s["tukar"]["pilihan"]) for x in idx):
                raise ActionError("Nomor kartu tidak ada.")
            return {"simpan": sorted(idx)}
        raise ActionError("Game sudah selesai.")

    def default(self, s, p):
        f = s["fase"]
        if f == "aksi":
            if s["koin"][p] >= 10:
                lawan = [q for q in self._pemain_hidup(s) if q != p]
                return {"aksi": "kudeta", "target": lawan[0]}
            return {"aksi": "pendapatan"}
        if f == "buang":
            return {"buang": next(i for i, k in enumerate(s["kartu"][p]) if not k["buka"])}
        if f == "tukar":
            return {"simpan": list(range(s["tukar"]["k"]))}
        return "lewat"

    # ------------------------------------------------------------ jalannya aksi
    def _log(self, s, teks: str, ev, **data):
        s["riwayat"].append(teks)
        ev.append({"jenis": "kd_info", "teks": teks, **data})

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        f = s["fase"]
        if f == "aksi":
            p = s["giliran"]
            a = actions[p]
            j = a["aksi"]
            info = AKSI[j]
            s["koin"][p] -= info["biaya"]
            s["aksi"] = {"pemain": p, "jenis": j, "target": a.get("target"), "dibayar": info["biaya"]}
            s["blok"] = None
            sasaran = f" ke {n[a['target']]}" if a.get("target") is not None else ""
            klaim = f" (mengaku {info['klaim']})" if info["klaim"] else ""
            self._log(s, f"{n[p]}: {info['label']}{sasaran}{klaim}", ev, pemain=n[p], aksi=j)
            if j == "pendapatan":
                s["antre"] = [("efek",)]
            elif j == "kudeta":
                s["antre"] = [("buang", a["target"])]
            else:
                s["fase"] = "respon"
                s["langkah"] += 1
                return ev
        elif f == "respon":
            self._tanggap_aksi(s, actions, ev)
        elif f == "respon_blok":
            self._tanggap_blok(s, actions, ev)
        elif f == "buang":
            p = s["tunggu"]
            self._buka_kartu(s, p, actions[p]["buang"], ev)
        elif f == "tukar":
            p = s["aksi"]["pemain"]
            pil = s["tukar"]["pilihan"]
            simpan = [pil[i] for i in actions[p]["simpan"]]
            balik = [pil[i] for i in range(len(pil)) if i not in actions[p]["simpan"]]
            tertutup = [i for i, k in enumerate(s["kartu"][p]) if not k["buka"]]
            for i, r in zip(tertutup, simpan):
                s["kartu"][p][i] = {"r": r, "buka": False}
            s["dek"].extend(balik)
            self._kocok(s)
            self._log(s, f"{n[p]} selesai menukar kartu", ev)
        self._jalan(s, ev)
        s["langkah"] += 1
        return ev

    def _urut_dari(self, s, p: int, calon: list[int]) -> list[int]:
        k = len(s["names"])
        return sorted(calon, key=lambda q: (q - p) % k)

    def _tanggap_aksi(self, s, actions, ev):
        n = s["names"]
        a = s["aksi"]
        p = a["pemain"]
        info = AKSI[a["jenis"]]
        penantang = self._urut_dari(s, p, [q for q, x in actions.items() if x == "tantang"])
        pemblok = self._urut_dari(s, p, [q for q, x in actions.items() if isinstance(x, dict)])
        if penantang:
            c = penantang[0]
            i = self._punya(s, p, info["klaim"])
            if i is not None:
                self._log(s, f"{n[c]} menantang {n[p]}, ternyata {n[p]} memang {info['klaim']}! {n[c]} kehilangan 1 kartu",
                          ev, hasil="jujur")
                self._ganti(s, p, i)
                s["antre"] = [("buang", c)]
                if pemblok:
                    s["antre"].append(("blok", pemblok[0], actions[pemblok[0]]["blok"]))
                else:
                    s["antre"].append(("efek",))
            else:
                self._log(s, f"{n[c]} menantang {n[p]}: ketahuan bohong! Aksi batal, {n[p]} kehilangan 1 kartu", ev, hasil="bohong")
                s["koin"][p] += a["dibayar"]
                s["antre"] = [("buang", p)]
            return
        if pemblok:
            s["antre"] = [("blok", pemblok[0], actions[pemblok[0]]["blok"])]
            return
        s["antre"] = [("efek",)]

    def _tanggap_blok(self, s, actions, ev):
        n = s["names"]
        b = s["blok"]
        q = b["pemain"]
        penantang = self._urut_dari(s, q, [x for x, y in actions.items() if y == "tantang"])
        if not penantang:
            self._log(s, f"Aksi {n[s['aksi']['pemain']]} diblok oleh {n[q]}", ev, hasil="diblok")
            s["antre"] = []
            return
        c = penantang[0]
        i = self._punya(s, q, b["klaim"])
        if i is not None:
            self._log(s, f"{n[c]} menantang blok {n[q]}, ternyata benar {b['klaim']}! Aksi tetap diblok, {n[c]} kehilangan 1 kartu",
                      ev, hasil="jujur")
            self._ganti(s, q, i)
            s["antre"] = [("buang", c)]
        else:
            self._log(s, f"{n[c]} menantang blok {n[q]}: bohong! Blok batal, {n[q]} kehilangan 1 kartu", ev, hasil="bohong")
            s["antre"] = [("buang", q), ("efek",)]

    def _jalan(self, s, ev):
        """Kerjakan antrean langkah sampai perlu menunggu keputusan pemain; kalau habis, giliran berikutnya."""
        n = s["names"]
        while s["antre"]:
            langkah = s["antre"].pop(0)
            jenis = langkah[0]
            if jenis == "buang":
                p = langkah[1]
                tertutup = [i for i, k in enumerate(s["kartu"][p]) if not k["buka"]]
                if not tertutup:
                    continue
                if len(tertutup) == 1:
                    self._buka_kartu(s, p, tertutup[0], ev)
                    continue
                s["fase"], s["tunggu"] = "buang", p
                return
            if jenis == "blok":
                _, q, klaim = langkah
                if not self._hidup(s, q):
                    s["antre"].insert(0, ("efek",))
                    continue
                s["blok"] = {"pemain": q, "klaim": klaim}
                self._log(s, f"{n[q]} memblok dengan mengaku {klaim}", ev, pemain=n[q], blok=klaim)
                s["fase"] = "respon_blok"
                return
            if jenis == "efek":
                if self._efek(s, ev):
                    return
        self._giliran_berikut(s, ev)

    def _efek(self, s, ev) -> bool:
        """Jalankan aksi. True kalau perlu menunggu pemain (tukar)."""
        n = s["names"]
        a = s["aksi"]
        p, j, t = a["pemain"], a["jenis"], a.get("target")
        if j == "pendapatan":
            s["koin"][p] += 1
        elif j == "bantuan":
            s["koin"][p] += 2
        elif j == "pajak":
            s["koin"][p] += 3
        elif j == "rampas":
            ambil = min(2, s["koin"][t])
            s["koin"][t] -= ambil
            s["koin"][p] += ambil
            self._log(s, f"{n[p]} merampas {ambil} koin dari {n[t]}", ev)
        elif j == "bunuh":
            if self._hidup(s, t):
                s["antre"].insert(0, ("buang", t))
        elif j == "tukar":
            ambil = [s["dek"].pop() for _ in range(min(2, len(s["dek"])))]
            tangan = [k["r"] for k in s["kartu"][p] if not k["buka"]]
            s["tukar"] = {"pilihan": tangan + ambil, "k": len(tangan)}
            s["fase"] = "tukar"
            return True
        return False

    def _buka_kartu(self, s, p: int, i: int, ev):
        n = s["names"]
        s["kartu"][p][i]["buka"] = True
        peran = s["kartu"][p][i]["r"]
        self._log(s, f"{n[p]} kehilangan kartu {peran}", ev, pemain=n[p], peran=peran)
        if not self._hidup(s, p) and p not in s["keluar"]:
            s["keluar"].append(p)
            s["koin"][p] = 0
            ev.append({"jenis": "kd_keluar", "pemain": n[p]})

    def _giliran_berikut(self, s, ev):
        hidup = self._pemain_hidup(s)
        s["aksi"], s["blok"], s["tukar"], s["tunggu"] = None, None, None, None
        if len(hidup) <= 1:
            s["selesai"], s["fase"] = True, "selesai"
            ev.append({"jenis": "kd_akhir", "pemenang": s["names"][hidup[0]] if hidup else None})
            return
        k = len(s["names"])
        q = (s["giliran"] + 1) % k
        while not self._hidup(s, q):
            q = (q + 1) % k
        s["giliran"], s["fase"] = q, "aksi"

    def reveal(self, s):
        n = s["names"]
        return {"kartu": {n[p]: [k["r"] for k in s["kartu"][p]] for p in range(len(n))}}

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        from math import comb
        n = len(s["names"])

        def _kursi(q, nama="kursi"):
            q = as_int(q, nama)
            if not 0 <= q < n:
                raise ActionError(f"tidak ada kursi nomor {q}")
            return q

        def punya(peran):
            return self._punya(s, p, str(peran)) is not None

        def peluang_punya(q, peran):
            q, peran = _kursi(q), str(peran)
            if peran not in PERAN:
                raise ActionError("peran tidak dikenal")
            if q == p:
                return 1.0 if punya(peran) else 0.0
            terlihat = sum(1 for x in range(n) for k in s["kartu"][x] if k["buka"] and k["r"] == peran)
            terlihat += sum(1 for k in s["kartu"][p] if not k["buka"] and k["r"] == peran)
            c = max(0, 3 - terlihat)
            h = sum(1 for k in s["kartu"][q] if not k["buka"])
            u = len(s["dek"]) + sum(1 for x in range(n) if x != p for k in s["kartu"][x] if not k["buka"])
            if h == 0 or c == 0 or u <= 0:
                return 0.0
            return round(1 - comb(u - c, h) / comb(u, h), 3) if u - c >= h else 1.0

        def aksi_sekarang():
            a, b = s["aksi"], s["blok"]
            if a is None:
                return None
            return {"jenis": a["jenis"], "pelaku": a["pemain"], "target": a.get("target"), "klaim": AKSI[a["jenis"]]["klaim"],
                    "blok_oleh": b["pemain"] if b else None, "blok_klaim": b["klaim"] if b else None}

        def lawan_hidup():
            return [q for q in self._pemain_hidup(s) if q != p]

        def koin(q=None):
            return s["koin"][p if q is None else _kursi(q)]

        def kartu_hidup(q=None):
            return sum(1 for k in s["kartu"][p if q is None else _kursi(q)] if not k["buka"])

        return {"punya": punya, "peluang_punya": peluang_punya, "aksi_sekarang": aksi_sekarang, "lawan_hidup": lawan_hidup,
                "koin": koin, "kartu_hidup": kartu_hidup}
