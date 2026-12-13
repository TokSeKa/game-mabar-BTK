"""Jinakkan Bom (gaya Bomb Busters): game kerja sama memotong kabel.

Tiap pemain memegang rak kabel bernomor (urut naik) yang hanya bisa dilihatnya sendiri. Tunjuk kabel teman dan sebut nilai
yang kamu punya: benar → kedua kabel terpotong; salah → detonator maju dan nilai kabel itu terbuka sebagai token info.
Menang kalau semua kabel biru & kuning terpotong; kalah kalau detonator penuh atau kabel merah terpotong. Semua keacakan
(isi & pembagian kabel) dari seed.
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

TINGKAT = {  # kuning, merah, batas kesalahan
    "latihan": (0, 0, 8), "normal": (2, 1, 6), "sulit": (4, 2, 5), "neraka": (4, 3, 4),
}


def label(nilai: float, warna: str) -> str:
    if warna == "biru":
        return str(int(nilai))
    return f"{int(nilai)},{1 if warna == 'kuning' else 5}"


class JinakkanBom(Game):
    id = "bom"
    nama = "Jinakkan Bom"
    ringkas = "Kerja sama memotong kabel tanpa melihat rak teman. Salah tebak = detonator maju, kabel merah = meledak. Gaya Bomb Busters, 2–5 orang."
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 5
    bot = True
    koop = True
    timer = 60
    label_skor = "Kabel terpotong"
    hint_aksi = '{"info": idx} di awal; lalu {"potong": [kursi, idx], "nilai": 1..12 atau "kuning"}, {"sendiri": nilai}, atau {"merah": true}'
    settings = [
        Setting("tingkat", "Tingkat", "pilihan", "normal", pilihan=[
            ["latihan", "Latihan (tanpa kuning & merah, 8 kesalahan)"], ["normal", "Normal (2 kuning, 1 merah, 6 kesalahan)"],
            ["sulit", "Sulit (4 kuning, 2 merah, 5 kesalahan)"], ["neraka", "Neraka (4 kuning, 3 merah, 4 kesalahan)"]]),
    ]
    aturan = """
- **Kerja sama**: semua pemain menang atau kalah bersama. Hasilnya tidak masuk liga.
- **Kabel**: biru bernilai **1–12** (masing-masing 4), ditambah kabel **kuning** (nilai x,1) dan **merah** (nilai x,5) sesuai tingkat.
  Semua kabel dibagi rata; rak tiap pemain **urut naik** dan hanya terlihat oleh pemiliknya.
- **Awal**: tiap pemain memasang **1 token info** di salah satu kabel birunya sendiri (nilainya terlihat semua orang).
- **Giliranmu** (urut kursi), pilih satu:
  - **Potong Berdua**: tunjuk kabel teman dan sebut nilai yang **kamu punya**. Kabel kuning disebut "kuning".
  - **Potong Sendiri**: kalau semua sisa kabel bernilai itu ada di rakmu.
  - **Buka Merah**: hanya kalau sisa kabelmu tinggal kabel merah.
- **Benar** → kabel teman dan kabelmu terpotong, nilainya terbuka. **Salah** → **detonator +1** dan nilai asli kabel teman itu
  terbuka sebagai token info. Menunjuk **kabel merah** → bom **langsung meledak**.
- **Menang**: semua kabel biru dan kuning terpotong. **Kalah**: detonator penuh atau kabel merah terpotong.
- Aturan kehormatan: **jangan menyebut nilai kabelmu sendiri** di Discord. Petunjuk hanya dari token info dan tebakan.
"""
    format_aksi = """- Awal (`fase == "info"`, semua serentak): `{"info": idx}` = token info di kabel birumu nomor idx.
- Giliranmu: `{"potong": [kursi_teman, idx], "nilai": 7}` (atau `"nilai": "kuning"`), `{"sendiri": 7}`, atau `{"merah": true}`."""
    format_info = """```
{ "fase": "info" | "main" | "selesai", "giliran": 1, "detonator": 2, "batas": 6,
  "rak": [[{"i": 0, "warna": "biru", "nilai": 3 (hanya rakmu / kabel putus), "putus": false, "info": null | 5}, ...], ...],
  "punya": [3, 5, 7, "kuning"],          # nilai kabelmu yang belum putus
  "bisa_sendiri": [7], "hanya_merah": false, "sisa": {"1": 4, ..., "kuning": 2} }
```"""
    lib_docs = [
        {"nama": "saran", "jenis": "fungsi", "tanda": "saran()", "ket": "Aksi yang disarankan (sama dengan aksi otomatis saat waktu habis)."},
        {"nama": "batas_kabel", "jenis": "fungsi", "tanda": "batas_kabel(kursi, i)",
         "ket": "[bawah, atas]: kisaran nilai kabel teman nomor i, dari kabel putus / token info terdekat di kiri dan kanannya."},
        {"nama": "calon_potong", "jenis": "fungsi", "tanda": "calon_potong()",
         "ket": 'Semua tebakan yang masuk akal: [{"aksi": {...}, "nilai": 5, "bawah": 3.0, "atas": 8.0, "lebar": 5.0, "perkiraan": 4.7, "info_cocok": False}, ...] '
                '(nilaimu di dalam kisaran kabel teman; "perkiraan" = tebakan nilai dari letak kabel di antara kabel yang sudah diketahui).'},
    ]
    templates = [
        {"id": "perkiraan", "nama": "Perkiraan", "ket": "Perkirakan nilai tiap kabel teman dari letaknya di antara kabel yang sudah diketahui, lalu sebut nilaimu yang paling dekat.",
         "kode": '''
def aksi():
    if info()["fase"] == "info" or info()["bisa_sendiri"] or info()["hanya_merah"]:
        return saran()
    terbaik, nilai = None, None
    for c in calon_potong():
        if c["info_cocok"]:
            return c["aksi"]
        kunci = (abs(c["nilai"] - c["perkiraan"]), c["lebar"])
        if nilai is None or kunci < nilai:
            terbaik, nilai = c, kunci
    return terbaik["aksi"] if terbaik else saran()
'''},
        {"id": "saran", "nama": "Ikut Saran", "ket": "Selalu memakai aksi yang disarankan: potong sendiri, buka merah, token info, lalu kisaran tersempit.",
         "kode": '''
def aksi():
    return saran()
'''},
        {"id": "pinggir", "nama": "Dari Pinggir", "ket": "Utamakan kabel paling kiri/kanan rak teman (nilainya cenderung kecil/besar), pakai nilai terkecil/terbesar milikmu.",
         "kode": '''
def aksi():
    if info()["fase"] == "info" or info()["bisa_sendiri"] or info()["hanya_merah"]:
        return saran()
    calon = calon_potong()
    for c in calon:
        if c["info_cocok"]:
            return c["aksi"]
    terbaik, nilai = None, None
    for c in calon:
        kunci = (min(c["nilai"] - c["bawah"], c["atas"] - c["nilai"]), c["lebar"])
        if nilai is None or kunci < nilai:
            terbaik, nilai = c, kunci
    return terbaik["aksi"] if terbaik else saran()
'''},
    ]

    # ------------------------------------------------------------ util
    def init(self, cfg, names, seed):
        n = len(names)
        kuning, merah, batas = TINGKAT[cfg["tingkat"]]
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n, "batas": batas,
                             "detonator": 0, "fase": "info", "giliran": 0, "menang": None, "riwayat": [], "langkah": 0}
        r = rng(s, "kabel")
        x = r.sample(range(1, 12), kuning + merah)
        kabel = [{"nilai": float(v), "warna": "biru"} for v in range(1, 13) for _ in range(4)]
        kabel += [{"nilai": v + 0.1, "warna": "kuning"} for v in x[:kuning]]
        kabel += [{"nilai": v + 0.5, "warna": "merah"} for v in x[kuning:]]
        r.shuffle(kabel)
        per = len(kabel) // n
        rak = []
        for p in range(n):
            ambil = kabel[p * per:(p + 1) * per] + (kabel[n * per:] if p == 0 else [])
            rak.append(sorted(({**k, "putus": False, "info": None} for k in ambil), key=lambda k: k["nilai"]))
        s["rak"] = rak
        return s

    @staticmethod
    def _cocok(k: dict, v: Any) -> bool:
        return (v == "kuning" and k["warna"] == "kuning") or (k["warna"] == "biru" and k["nilai"] == v)

    def _sisa(self, s, v) -> list[tuple[int, int]]:
        return [(p, i) for p in range(s["n"]) for i, k in enumerate(s["rak"][p]) if not k["putus"] and self._cocok(k, v)]

    def _punya(self, s, p) -> list[Any]:
        """Nilai yang masih kupegang (biru = int, kuning = "kuning"), urut."""
        out: list[Any] = []
        for k in s["rak"][p]:
            if k["putus"]:
                continue
            v = "kuning" if k["warna"] == "kuning" else int(k["nilai"]) if k["warna"] == "biru" else None
            if v is not None and v not in out:
                out.append(v)
        return out

    def _bisa_sendiri(self, s, p) -> list[Any]:
        out = []
        for v in self._punya(s, p):
            semua = self._sisa(s, v)
            if semua and all(q == p for q, _ in semua):
                out.append(v)
        return out

    def _hanya_merah(self, s, p) -> bool:
        sisa = [k for k in s["rak"][p] if not k["putus"]]
        return bool(sisa) and all(k["warna"] == "merah" for k in sisa)

    def _aktif(self, s, p) -> bool:
        return any(not k["putus"] for k in s["rak"][p])

    def _cek_menang(self, s) -> bool:
        return all(k["putus"] or k["warna"] == "merah" for r in s["rak"] for k in r)

    def _lanjut(self, s) -> None:
        n = s["n"]
        for d in range(1, n + 1):
            q = (s["giliran"] + d) % n
            if self._aktif(s, q):
                s["giliran"] = q
                return

    # ------------------------------------------------------------ kontrak
    def pending(self, s):
        if s["fase"] == "selesai":
            return []
        if s["fase"] == "info":
            return list(range(s["n"]))
        return [s["giliran"]]

    def batas_waktu(self, s, p):
        return 30.0 if s["fase"] == "info" else None

    def _rak_view(self, s, p, lihat: bool):
        out = []
        for i, k in enumerate(s["rak"][p]):
            buka = lihat or k["putus"]
            out.append({"i": i, "putus": k["putus"], "info": k["info"],
                        "nilai": k["nilai"] if buka else None, "warna": k["warna"] if buka else None,
                        "label": label(k["nilai"], k["warna"]) if buka else None})
        return out

    def _view(self, s, saya: Any):
        n = s["n"]
        kuning, merah, _ = TINGKAT[s["cfg"]["tingkat"]]
        sisa = {str(v): len(self._sisa(s, v)) for v in range(1, 13)}
        sisa["kuning"] = len(self._sisa(s, "kuning"))
        v: dict[str, Any] = {
            "fase": s["fase"], "giliran": s["giliran"], "detonator": s["detonator"], "batas": s["batas"],
            "menang": s["menang"], "tingkat": s["cfg"]["tingkat"], "kuning": kuning, "merah": merah,
            "sisa": sisa, "riwayat": [dict(x) for x in s["riwayat"][-10:]],
            "rak": [self._rak_view(s, p, saya == "semua" or saya == p or s["fase"] == "selesai") for p in range(n)],
            "kunci_giliran": f"{s['fase']}:{s['langkah']}:{s['giliran']}",
        }
        if isinstance(saya, int):
            v["punya"] = self._punya(s, saya)
            v["bisa_sendiri"] = self._bisa_sendiri(s, saya)
            v["hanya_merah"] = self._hanya_merah(s, saya)
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        return {**self._view(s, p), "saya": p, "nama_saya": s["names"][p]}

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        rak = s["rak"][p]
        if s["fase"] == "info":
            i = as_int(a.get("info"), "info")
            if not (0 <= i < len(rak)) or rak[i]["warna"] != "biru":
                raise ActionError("Pilih salah satu kabel birumu sendiri.")
            return {"info": i}
        if "sendiri" in a:
            v = a["sendiri"] if a["sendiri"] == "kuning" else as_int(a["sendiri"], "nilai")
            if v not in self._bisa_sendiri(s, p):
                raise ActionError("Potong Sendiri hanya kalau semua sisa kabel bernilai itu ada di rakmu.")
            return {"sendiri": v}
        if "merah" in a:
            if a["merah"] is not True or not self._hanya_merah(s, p):
                raise ActionError("Buka Merah hanya kalau sisa kabelmu tinggal kabel merah.")
            return {"merah": True}
        if "potong" in a:
            t = a["potong"]
            if not isinstance(t, (list, tuple)) or len(t) != 2:
                raise ActionError('"potong" berbentuk [kursi_teman, idx].')
            q, i = as_int(t[0], "kursi"), as_int(t[1], "idx")
            if q == p or not 0 <= q < s["n"]:
                raise ActionError("Tunjuk kabel milik teman.")
            if not 0 <= i < len(s["rak"][q]) or s["rak"][q][i]["putus"]:
                raise ActionError("Kabel itu tidak ada atau sudah terpotong.")
            v = a.get("nilai")
            v = v if v == "kuning" else as_int(v, "nilai")
            if v not in self._punya(s, p):
                raise ActionError("Sebut nilai yang kamu punya.")
            return {"potong": [q, i], "nilai": v}
        raise ActionError("Aksi tidak dikenal.")

    def default(self, s, p):
        rak = s["rak"][p]
        if s["fase"] == "info":
            return {"info": next(i for i, k in enumerate(rak) if k["warna"] == "biru")}
        sendiri = self._bisa_sendiri(s, p)
        if sendiri:
            return {"sendiri": sendiri[0]}
        if self._hanya_merah(s, p):
            return {"merah": True}
        punya = self._punya(s, p)
        # token info yang cocok dengan nilaiku
        for q in range(s["n"]):
            if q == p:
                continue
            for i, k in enumerate(s["rak"][q]):
                if not k["putus"] and k["info"] is not None and k["info"] in punya:
                    return {"potong": [q, i], "nilai": k["info"]}
        # kabel teman yang batas nilainya (dari kabel terbuka/token di kiri-kanan) paling sempit dan memuat nilaiku
        terbaik = None
        for q in range(s["n"]):
            if q == p:
                continue
            r = s["rak"][q]
            for i, k in enumerate(r):
                if k["putus"]:
                    continue
                lo, hi = 0.0, 13.0
                for j in range(i - 1, -1, -1):
                    if r[j]["putus"] or isinstance(r[j]["info"], (int, float)):
                        lo = r[j]["nilai"] if r[j]["putus"] else float(r[j]["info"]); break
                for j in range(i + 1, len(r)):
                    if r[j]["putus"] or isinstance(r[j]["info"], (int, float)):
                        hi = r[j]["nilai"] if r[j]["putus"] else float(r[j]["info"]); break
                for v in punya:
                    if v == "kuning":
                        continue
                    if lo <= v <= hi:
                        kunci = (hi - lo, v, q, i)
                        if terbaik is None or kunci < terbaik[0]:
                            terbaik = (kunci, q, i, v)
        if terbaik:
            return {"potong": [terbaik[1], terbaik[2]], "nilai": terbaik[3]}
        for q in range(s["n"]):
            if q != p:
                for i, k in enumerate(s["rak"][q]):
                    if not k["putus"]:
                        return {"potong": [q, i], "nilai": punya[0]}
        return {"merah": True}  # tidak tercapai: selalu ada aksi sah (lihat aturan)

    def _potong_milikku(self, s, p, v) -> None:
        for k in s["rak"][p]:
            if not k["putus"] and self._cocok(k, v):
                k["putus"] = True
                return

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["fase"] == "selesai":
            return ev
        s["langkah"] += 1
        nm = s["names"]
        if s["fase"] == "info":
            for p in range(s["n"]):
                try:
                    a = self.validate(s, p, actions.get(p))
                except ActionError:
                    a = self.default(s, p)
                k = s["rak"][p][a["info"]]
                k["info"] = int(k["nilai"])
                ev.append({"jenis": "bm_info", "nama": nm[p], "idx": a["info"], "nilai": k["info"]})
            s["fase"] = "main"
            return ev
        p = s["giliran"]
        try:
            a = self.validate(s, p, actions.get(p))
        except ActionError:
            a = self.default(s, p)
        if "sendiri" in a:
            v = a["sendiri"]
            for q, i in self._sisa(s, v):
                s["rak"][q][i]["putus"] = True
            ev.append({"jenis": "bm_sendiri", "nama": nm[p], "nilai": v})
            s["riwayat"].append({"nama": nm[p], "aksi": "sendiri", "nilai": v, "benar": True})
        elif "merah" in a:
            for k in s["rak"][p]:
                k["putus"] = True
            ev.append({"jenis": "bm_merah", "nama": nm[p]})
            s["riwayat"].append({"nama": nm[p], "aksi": "merah", "benar": True})
        else:
            q, i = a["potong"]
            v = a["nilai"]
            k = s["rak"][q][i]
            if k["warna"] == "merah":
                k["putus"] = True
                ev.append({"jenis": "bm_potong", "dari": nm[p], "ke": nm[q], "idx": i, "nilai": v, "benar": False,
                           "kabel": label(k["nilai"], k["warna"])})
                return self._akhir(s, ev, False, "Kabel merah terpotong!")
            benar = self._cocok(k, v)
            if benar:
                k["putus"] = True
                self._potong_milikku(s, p, v)
            else:
                s["detonator"] += 1
                k["info"] = "kuning" if k["warna"] == "kuning" else int(k["nilai"])
            ev.append({"jenis": "bm_potong", "dari": nm[p], "ke": nm[q], "idx": i, "nilai": v, "benar": benar,
                       "kabel": label(k["nilai"], k["warna"])})
            s["riwayat"].append({"nama": nm[p], "ke": nm[q], "aksi": "potong", "nilai": v, "benar": benar})
            if s["detonator"] >= s["batas"]:
                return self._akhir(s, ev, False, "Detonator penuh!")
        if self._cek_menang(s):
            return self._akhir(s, ev, True, "")
        self._lanjut(s)
        return ev

    def _akhir(self, s, ev, menang: bool, sebab: str):
        s["fase"], s["menang"] = "selesai", menang
        ev.append({"jenis": "bm_menang"} if menang else {"jenis": "bm_ledak", "sebab": sebab})
        return ev

    def over(self, s):
        return s["fase"] == "selesai"

    def menang_tim(self, s):
        return bool(s["menang"])

    def scores(self, s):
        terpotong = sum(1 for r in s["rak"] for k in r if k["putus"] and k["warna"] != "merah")
        return [float(terpotong)] * s["n"]

    def reveal(self, s):
        return {"menang": s["menang"], "detonator": s["detonator"], "batas": s["batas"],
                "rak": {s["names"][p]: [label(k["nilai"], k["warna"]) for k in s["rak"][p]] for p in range(s["n"])}}

    # ------------------------------------------------------------ bot
    def _batas(self, s, q, i) -> tuple[float, float]:
        r = s["rak"][q]
        lo, hi = 0.0, 13.0
        for j in range(i - 1, -1, -1):
            if r[j]["putus"] or isinstance(r[j]["info"], (int, float)):
                lo = r[j]["nilai"] if r[j]["putus"] else float(r[j]["info"])
                break
        for j in range(i + 1, len(r)):
            if r[j]["putus"] or isinstance(r[j]["info"], (int, float)):
                hi = r[j]["nilai"] if r[j]["putus"] else float(r[j]["info"])
                break
        return float(lo), float(hi)

    def _perkiraan(self, s, q, i) -> float:
        r = s["rak"][q]
        lo, hi = self._batas(s, q, i)
        a = i - 1
        while a >= 0 and not (r[a]["putus"] or isinstance(r[a]["info"], (int, float))):
            a -= 1
        b = i + 1
        while b < len(r) and not (r[b]["putus"] or isinstance(r[b]["info"], (int, float))):
            b += 1
        lo = max(lo, 0.5) if a < 0 else lo
        hi = min(hi, 12.5) if b >= len(r) else hi
        return round(lo + (hi - lo) * (i - a) / (b - a), 2)

    def bot_library(self, s, p, obs):
        def saran():
            return self.default(s, p)

        def batas_kabel(q, i):
            q, i = as_int(q, "kursi"), as_int(i, "nomor kabel")
            if not 0 <= q < s["n"] or not 0 <= i < len(s["rak"][q]):
                raise ActionError("kabel tidak ada")
            return list(self._batas(s, q, i))

        def calon_potong():
            if s["fase"] != "main" or s["giliran"] != p:
                return []
            punya = self._punya(s, p)
            out = []
            for q in range(s["n"]):
                if q == p:
                    continue
                for i, k in enumerate(s["rak"][q]):
                    if k["putus"]:
                        continue
                    lo, hi = self._batas(s, q, i)
                    for v in punya:
                        if v == "kuning":
                            continue
                        cocok = k["info"] is not None and k["info"] == v
                        if cocok or lo <= v <= hi:
                            out.append({"aksi": {"potong": [q, i], "nilai": v}, "nilai": v, "bawah": lo, "atas": hi, "lebar": hi - lo,
                                        "perkiraan": self._perkiraan(s, q, i), "info_cocok": cocok})
            return out

        return {"saran": saran, "batas_kabel": batas_kabel, "calon_potong": calon_potong}
