"""Rel Nusantara (gaya Ticket to Ride): kumpulkan kartu gerbong berwarna, klaim jalur kereta antarkota di peta Sumatra–Jawa–
Bali, sambungkan kota di tiket tujuan rahasia. 2–5 pemain, boleh bot.

Peta & tiket di data/rel_peta.json (dibangkitkan `bangun_rel.py` di vault, dengan pengecek tumpang-tindih "masalah: 0").
Kartu dikocok lewat rng(state). Kartu tangan dan tiket pemain lain tersembunyi (hanya jumlahnya); tiket dibuka di akhir.
"""

from __future__ import annotations

import heapq
import json
from collections import deque
from functools import lru_cache
from pathlib import Path
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

DATA = Path(__file__).parent / "data" / "rel_peta.json"
WARNA = ["merah", "oranye", "kuning", "hijau", "biru", "ungu", "hitam", "putih"]
LOKO = "loko"
POIN = {1: 1, 2: 2, 3: 4, 4: 7, 5: 10, 6: 15}
BONUS_TERPANJANG = 10
BATAS_GILIRAN = 1500


@lru_cache(maxsize=1)
def peta() -> dict[str, Any]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def jalur_list() -> list[dict[str, Any]]:
    return peta()["jalur"]


def tiket_list() -> list[dict[str, Any]]:
    return peta()["tiket"]


def tersambung(milik: list[int], a: str, b: str) -> bool:
    """Apakah kota a dan b tersambung lewat jalur-jalur ``milik`` (BFS)."""
    adj: dict[str, list[str]] = {}
    for jid in milik:
        j = jalur_list()[jid]
        adj.setdefault(j["a"], []).append(j["b"])
        adj.setdefault(j["b"], []).append(j["a"])
    lihat, q = {a}, deque([a])
    while q:
        u = q.popleft()
        if u == b:
            return True
        for v in adj.get(u, []):
            if v not in lihat:
                lihat.add(v)
                q.append(v)
    return False


def rute_terpanjang(milik: list[int]) -> int:
    """Panjang lintasan terpanjang tanpa memakai jalur yang sama dua kali (DFS; graf kecil)."""
    adj: dict[str, list[tuple[str, int, int]]] = {}
    for jid in milik:
        j = jalur_list()[jid]
        adj.setdefault(j["a"], []).append((j["b"], jid, j["panjang"]))
        adj.setdefault(j["b"], []).append((j["a"], jid, j["panjang"]))
    terbaik = 0

    def dfs(u: str, dipakai: set[int], panjang: int) -> None:
        nonlocal terbaik
        terbaik = max(terbaik, panjang)
        for v, jid, p in adj.get(u, []):
            if jid not in dipakai:
                dipakai.add(jid)
                dfs(v, dipakai, panjang + p)
                dipakai.remove(jid)
    for u in adj:
        dfs(u, set(), 0)
    return terbaik


class RelNusantara(Game):
    id = "rel"
    nama = "Rel Nusantara"
    ringkas = "Kumpulkan kartu gerbong, klaim jalur kereta di Sumatra–Jawa–Bali, dan sambungkan kota tujuan rahasiamu. 2–5 orang, boleh bot."
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 5
    bot = True
    timer = 45
    label_skor = "Poin"
    hint_aksi = '{"ambil": 0..4 | "tumpukan"}, {"klaim": id, "bayar": {"merah": 3, "loko": 1}}, {"tiket": true}, {"simpan": [0, 2]}'
    settings = [
        Setting("gerbong", "Gerbong per pemain", "int", 0, 0, 45, ket="0 = otomatis: 30 untuk 2–3 pemain, 25 untuk 4–5 pemain (peta ini lebih kecil dari aslinya)."),
    ]
    aturan = """
- Peta **Sumatra, Jawa, dan Bali**: 31 kota, 50 jalur (13 di antaranya ganda). Jalur feri Bakauheni–Merak dan Ketapang–Gilimanuk
  berupa jalur abu-abu biasa. Kartu gerbong 8 warna × 12 + 14 **lokomotif** (joker) = 110 kartu.
- **Awal**: tiap pemain mendapat 4 kartu dan 3 tiket tujuan rahasia, simpan minimal 2. Ada 5 kartu terbuka; kalau 3 lokomotif
  terbuka sekaligus, kelima kartu diganti.
- **Giliran**, pilih satu:
  - **ambil 2 kartu** (terbuka atau dari tumpukan). Lokomotif terbuka dihitung 2 kartu (giliran langsung selesai) dan tidak
    boleh diambil sebagai kartu kedua;
  - **klaim satu jalur**: bayar kartu sewarna sebanyak panjang jalur (lokomotif boleh menggantikan; jalur abu-abu boleh warna
    apa saja asal seragam), lalu taruh gerbong;
  - **ambil 3 tiket**, simpan minimal 1.
- Jalur ganda: jalur keduanya hanya dibuka kalau ada **4–5 pemain**, dan tidak boleh diklaim pemain yang sama.
- **Poin** jalur menurut panjang 1–6: 1, 2, 4, 7, 10, 15. Akhir game: tiket tersambung **+nilai**, tidak tersambung **−nilai**;
  rute bersambung terpanjang **+10** (seri: semua dapat).
- Begitu ada pemain dengan sisa gerbong ≤ 2, semua pemain (termasuk dia) mendapat **satu giliran terakhir**.
- Waktu habis: ambil kartu dari tumpukan; saat memilih tiket, simpan tiket bernilai terkecil sebanyak minimal.
"""
    format_aksi = """- `{"ambil": i}` (kartu terbuka 0–4) atau `{"ambil": "tumpukan"}`; giliran berlanjut ke kartu kedua (fase `ambil_kedua`).
- `{"klaim": id_jalur, "bayar": {"merah": 3, "loko": 1}}` (kunci warna + `loko`; jumlahnya harus sama dengan panjang jalur).
- `{"tiket": true}`, lalu `{"simpan": [indeks tawaran, ...]}` (minimal `simpan_min`). Di fase `awal` langsung `{"simpan": [...]}`.
- `{"lewat": true}` hanya kalau tidak ada aksi lain yang mungkin."""
    format_info = """```
{ "fase": "awal" | "main" | "ambil_kedua" | "pilih_tiket" | "selesai", "giliran": 0, "terbuka": ["merah", "loko", ...],
  "dek": 80, "buang": 3, "tiket_dek": 21, "milik": {"12": 0, ...},            # id jalur → kursi pemilik
  "pemain": [{"kartu": 6, "tiket": 2, "gerbong": 30, "skor": 4}, ...], "sisa_terakhir": null,
  "kartu": {"merah": 2, "loko": 1, ...}, "tiket": [{"id": 3, "a": "medan", "b": "padang", "nilai": 9, "selesai": false}],
  "tawaran": [{"id": ..., "a": ..., "b": ..., "nilai": ...}] | null, "simpan_min": 1 }
```
Data peta (kota, jalur: id, a, b, panjang, warna, ganda) lewat `peta()`."""
    lib_docs = [
        {"nama": "jalur_sah", "jenis": "fungsi", "tanda": "jalur_sah()",
         "ket": 'Jalur yang bisa kamu klaim sekarang, masing-masing dengan saran bayar: [{"id", "a", "b", "panjang", "warna", "bayar": {...}}].'},
        {"nama": "jalur_terpendek", "jenis": "fungsi", "tanda": "jalur_terpendek(a, b)",
         "ket": "Daftar id jalur pada rute termurah dari kota a ke b (jalurmu bernilai 0, jalur milik orang lain tidak dipakai). [] kalau tidak ada."},
        {"nama": "tiket", "jenis": "fungsi", "tanda": "tiket()", "ket": 'Tiketmu: [{"id", "a", "b", "nilai", "selesai"}].'},
        {"nama": "kartu", "jenis": "fungsi", "tanda": "kartu()", "ket": 'Kartu tanganmu: {"merah": 2, "loko": 1, ...}.'},
        {"nama": "peta", "jenis": "fungsi", "tanda": "peta()", "ket": 'Data peta: {"kota": [...], "jalur": [{"id", "a", "b", "panjang", "warna", "ganda"}]}.'},
    ]
    templates = [
        {"id": "rute", "nama": "Rute Pendek", "ket": "Kerjakan tiket terdekat: klaim jalur di rute terpendeknya; kalau belum bisa, ambil kartu warna yang dibutuhkan.",
         "kode": '''
def aksi():
    i = info()
    if i["tawaran"]:
        tw = i["tawaran"]
        urut = sorted(range(len(tw)), key=lambda k: tw[k]["nilai"])
        return {"simpan": urut[:i["simpan_min"]]}
    jalur = peta()["jalur"]
    target = []
    for t in sorted(tiket(), key=lambda t: t["nilai"]):
        if not t["selesai"]:
            rute = jalur_terpendek(t["a"], t["b"])
            if rute:
                target = rute
                break
    sah = jalur_sah()
    if i["fase"] == "main":
        for j in sah:
            if j["id"] in target:
                return {"klaim": j["id"], "bayar": j["bayar"]}
        if not target and sah:
            j = max(sah, key=lambda j: j["panjang"])
            if j["panjang"] >= 3 or i["dek"] + i["buang"] < 4:
                return {"klaim": j["id"], "bayar": j["bayar"]}
        if not target and i["tiket_dek"] > 0 and i["pemain"][saya()]["gerbong"] > 12:
            return {"tiket": True}
    butuh = []
    for jid in target:
        if jalur[jid]["warna"] != "abu":
            butuh.append(jalur[jid]["warna"])
    for k in range(len(i["terbuka"])):
        if i["terbuka"][k] in butuh:
            return {"ambil": k}
    if i["dek"] + i["buang"] > 0:
        return {"ambil": "tumpukan"}
    for k in range(len(i["terbuka"])):
        if i["terbuka"][k] != "loko" or i["fase"] == "main":
            return {"ambil": k}
    if sah and i["fase"] == "main":
        return {"klaim": sah[0]["id"], "bayar": sah[0]["bayar"]}
    return {"lewat": True}
'''},
        {"id": "panjang", "nama": "Jalur Panjang", "ket": "Kumpulkan kartu lalu klaim jalur terpanjang yang bisa dibayar (poin jalur besar), tiket tetap dikerjakan.",
         "kode": '''
def aksi():
    i = info()
    if i["tawaran"]:
        tw = i["tawaran"]
        urut = sorted(range(len(tw)), key=lambda k: -tw[k]["nilai"])
        return {"simpan": urut[:i["simpan_min"]]}
    sah = jalur_sah()
    if i["fase"] == "main" and sah:
        j = max(sah, key=lambda j: j["panjang"])
        if j["panjang"] >= 4 or i["pemain"][saya()]["gerbong"] <= 6 or i["dek"] + i["buang"] < 4:
            return {"klaim": j["id"], "bayar": j["bayar"]}
    if i["dek"] + i["buang"] > 0:
        return {"ambil": "tumpukan"}
    for k in range(len(i["terbuka"])):
        if i["terbuka"][k] != "loko" or i["fase"] == "main":
            return {"ambil": k}
    if sah and i["fase"] == "main":
        return {"klaim": sah[0]["id"], "bayar": sah[0]["bayar"]}
    return {"lewat": True}
'''},
    ]

    # ------------------------------------------------------------ mulai
    def _gerbong(self, cfg, n) -> int:
        return cfg["gerbong"] or (30 if n <= 3 else 25)

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n}
        dek = [w for w in WARNA for _ in range(12)] + [LOKO] * 14
        rng(s, "dek").shuffle(dek)
        tdek = [t["id"] for t in tiket_list()]
        rng(s, "tiket").shuffle(tdek)
        s.update(dek=dek, buang=[], terbuka=[], tdek=tdek, kocok=0, milik={}, giliran=rng(s, "mulai").randrange(n),
                 fase="awal", sisa_terakhir=None, lewat_beruntun=0, giliran_ke=0, log=[], hasil=None, selesai=False,
                 pm=[{"kartu": {w: 0 for w in WARNA + [LOKO]}, "tiket": [], "tawaran": None, "gerbong": self._gerbong(cfg, n),
                      "skor": 0, "jalur": []} for _ in range(n)])
        for p in range(n):
            for _ in range(4):
                self._tarik_ke(s, p)
            s["pm"][p]["tawaran"] = [s["tdek"].pop(0) for _ in range(min(3, len(s["tdek"])))]
        self._isi_terbuka(s)
        return s

    def _tarik(self, s) -> str | None:
        if not s["dek"] and s["buang"]:
            s["kocok"] += 1
            s["dek"], s["buang"] = s["buang"], []
            rng(s, "kocok", s["kocok"]).shuffle(s["dek"])
        return s["dek"].pop(0) if s["dek"] else None

    def _tarik_ke(self, s, p) -> str | None:
        c = self._tarik(s)
        if c:
            s["pm"][p]["kartu"][c] += 1
        return c

    def _isi_terbuka(self, s) -> None:
        for _ in range(6):                                         # pengaman: ganti paling banyak 5 kali
            while len(s["terbuka"]) < 5:
                c = self._tarik(s)
                if c is None:
                    break
                s["terbuka"].append(c)
            if s["terbuka"].count(LOKO) < 3:
                return
            if len(s["dek"]) + len(s["buang"]) < 5:                # tidak cukup kartu untuk mengganti
                return
            s["buang"].extend(s["terbuka"])
            s["terbuka"] = []

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        if s["selesai"]:
            return []
        if s["fase"] == "awal":
            return [p for p in range(s["n"]) if s["pm"][p]["tawaran"]]
        return [s["giliran"]]

    def _tiket_saya(self, s, p) -> list[dict[str, Any]]:
        return [{**tiket_list()[t], "selesai": tersambung(s["pm"][p]["jalur"], tiket_list()[t]["a"], tiket_list()[t]["b"])}
                for t in s["pm"][p]["tiket"]]

    def _view(self, s):
        return {"fase": s["fase"], "giliran": s["giliran"] if s["fase"] != "awal" and not s["selesai"] else None,
                "terbuka": list(s["terbuka"]), "dek": len(s["dek"]), "buang": len(s["buang"]), "tiket_dek": len(s["tdek"]),
                "milik": {str(k): v for k, v in s["milik"].items()},
                "pemain": [{"kartu": sum(pm["kartu"].values()), "tiket": len(pm["tiket"]), "gerbong": pm["gerbong"], "skor": pm["skor"],
                            "memilih": bool(pm["tawaran"])} for pm in s["pm"]],
                "sisa_terakhir": s["sisa_terakhir"], "log": list(s["log"][-8:]), "hasil": s["hasil"], "selesai": s["selesai"],
                "ganda_buka": s["n"] >= 4, "kunci_giliran": f"{s['giliran_ke']}:{s['fase']}"}

    def public(self, s):
        return self._view(s)

    def full_view(self, s):
        v = self._view(s)
        v["semua_tiket"] = [self._tiket_saya(s, p) for p in range(s["n"])]
        return v

    def observe(self, s, p):
        pm = s["pm"][p]
        tw = pm["tawaran"]
        return {**self._view(s), "saya": p, "nama_saya": s["names"][p], "kartu": dict(pm["kartu"]), "tiket": self._tiket_saya(s, p),
                "tawaran": [dict(tiket_list()[t]) for t in tw] if tw else None,
                "simpan_min": (2 if s["fase"] == "awal" else 1) if tw else 0}

    # ------------------------------------------------------------ aturan klaim
    def _bisa_klaim(self, s, p, jid: int) -> str | None:
        """None kalau jalur boleh diklaim (tanpa melihat kartu), selain itu alasannya."""
        if not 0 <= jid < len(jalur_list()):
            return "Jalur tidak ada."
        if jid in s["milik"]:
            return "Jalur sudah diklaim."
        g = jalur_list()[jid]["ganda"]
        if g is not None and g in s["milik"]:
            if s["n"] < 4:
                return "Jalur ganda ini hanya dibuka untuk 4–5 pemain."
            if s["milik"][g] == p:
                return "Kamu sudah memiliki jalur kembarannya."
        if s["pm"][p]["gerbong"] < jalur_list()[jid]["panjang"]:
            return "Gerbongmu tidak cukup."
        return None

    def _saran_bayar(self, s, p, jid: int) -> dict[str, int] | None:
        j = jalur_list()[jid]
        k = s["pm"][p]["kartu"]
        n = j["panjang"]
        warna = [j["warna"]] if j["warna"] != "abu" else sorted(WARNA, key=lambda w: (-k[w], WARNA.index(w)))
        for w in warna:
            pakai = min(k[w], n)
            loko = n - pakai
            if loko <= k[LOKO] and (pakai > 0 or j["warna"] != "abu" or loko == n):
                return {w: pakai, LOKO: loko} if pakai else {LOKO: loko}
        return None

    def _sah_bayar(self, s, p, jid: int, bayar: Any) -> dict[str, int]:
        if not isinstance(bayar, dict) or not bayar:
            raise ActionError('bayar harus seperti {"merah": 3, "loko": 1}.')
        b: dict[str, int] = {}
        for w, x in bayar.items():
            if w not in WARNA and w != LOKO:
                raise ActionError(f"Warna kartu tidak dikenal: {w}.")
            x = as_int(x, "jumlah kartu")
            if x < 0:
                raise ActionError("Jumlah kartu tidak boleh negatif.")
            if x:
                b[w] = x
        j = jalur_list()[jid]
        if sum(b.values()) != j["panjang"]:
            raise ActionError(f"Jalur ini butuh tepat {j['panjang']} kartu.")
        warna = [w for w in b if w != LOKO]
        if len(warna) > 1:
            raise ActionError("Bayar dengan satu warna saja (plus lokomotif).")
        if warna and j["warna"] != "abu" and warna[0] != j["warna"]:
            raise ActionError(f"Jalur ini berwarna {j['warna']}.")
        for w, x in b.items():
            if s["pm"][p]["kartu"][w] < x:
                raise ActionError(f"Kartu {w} kurang.")
        return b

    def _kartu_tersedia(self, s) -> bool:
        return bool(s["dek"] or s["buang"] or s["terbuka"])

    def _ada_aksi(self, s, p) -> bool:
        if self._kartu_tersedia(s) or s["tdek"]:
            return True
        return any(self._bisa_klaim(s, p, j["id"]) is None and self._saran_bayar(s, p, j["id"]) for j in jalur_list())

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Bukan giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus objek.")
        pm = s["pm"][p]
        if pm["tawaran"]:
            if "simpan" not in a:
                raise ActionError('Pilih tiket: {"simpan": [indeks, ...]}.')
            sim = a["simpan"]
            if not isinstance(sim, list):
                raise ActionError("simpan harus daftar indeks.")
            idx = sorted({as_int(x, "indeks tiket") for x in sim})
            if any(not 0 <= i < len(pm["tawaran"]) for i in idx):
                raise ActionError("Indeks tiket tidak ada.")
            minimal = min(2 if s["fase"] == "awal" else 1, len(pm["tawaran"]))
            if len(idx) < minimal:
                raise ActionError(f"Simpan minimal {minimal} tiket.")
            return {"simpan": idx}
        kedua = s["fase"] == "ambil_kedua"
        if "ambil" in a:
            x = a["ambil"]
            if x == "tumpukan":
                if not (s["dek"] or s["buang"]):
                    raise ActionError("Tumpukan kartu habis.")
                return {"ambil": "tumpukan"}
            i = as_int(x, "kartu terbuka")
            if not 0 <= i < len(s["terbuka"]):
                raise ActionError("Kartu terbuka 0–4.")
            if kedua and s["terbuka"][i] == LOKO:
                raise ActionError("Lokomotif terbuka tidak boleh jadi kartu kedua.")
            return {"ambil": i}
        if kedua:
            if a.get("lewat") is True and not any(c != LOKO for c in s["terbuka"]) and not (s["dek"] or s["buang"]):
                return {"lewat": True}
            raise ActionError("Ambil kartu kedua.")
        if "klaim" in a:
            jid = as_int(a["klaim"], "id jalur")
            alasan = self._bisa_klaim(s, p, jid)
            if alasan:
                raise ActionError(alasan)
            return {"klaim": jid, "bayar": self._sah_bayar(s, p, jid, a.get("bayar"))}
        if a.get("tiket") is True:
            if not s["tdek"]:
                raise ActionError("Tumpukan tiket habis.")
            return {"tiket": True}
        if a.get("lewat") is True:
            if self._ada_aksi(s, p):
                raise ActionError("Masih ada aksi yang bisa dilakukan.")
            return {"lewat": True}
        raise ActionError('Aksi: {"ambil": ...}, {"klaim": ..., "bayar": ...}, {"tiket": true}.')

    def default(self, s, p):
        pm = s["pm"][p]
        if pm["tawaran"]:
            minimal = min(2 if s["fase"] == "awal" else 1, len(pm["tawaran"]))
            urut = sorted(range(len(pm["tawaran"])), key=lambda i: (tiket_list()[pm["tawaran"][i]]["nilai"], i))
            return {"simpan": sorted(urut[:minimal])}
        if s["dek"] or s["buang"]:
            return {"ambil": "tumpukan"}
        for i, c in enumerate(s["terbuka"]):
            if c != LOKO:
                return {"ambil": i}
        if s["terbuka"] and s["fase"] == "main":
            return {"ambil": 0}
        if s["fase"] == "main":
            for j in jalur_list():
                if self._bisa_klaim(s, p, j["id"]) is None:
                    b = self._saran_bayar(s, p, j["id"])
                    if b:
                        return {"klaim": j["id"], "bayar": b}
            if s["tdek"]:
                return {"tiket": True}
        return {"lewat": True}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        if s["fase"] == "awal":
            for p in sorted(actions):
                if p not in self.pending(s):
                    continue
                try:
                    a = self.validate(s, p, actions[p])
                except ActionError:
                    a = self.default(s, p)
                self._simpan(s, p, a["simpan"], ev)
            if not self.pending(s):
                s["fase"] = "main"
                ev.append({"jenis": "rl_mulai", "p": s["names"][s["giliran"]]})
            return ev
        p = s["giliran"]
        try:
            a = self.validate(s, p, actions.get(p))
        except ActionError:
            a = self.default(s, p)
            try:
                a = self.validate(s, p, a)
            except ActionError:
                a = {"lewat": True}
        nm = s["names"][p]
        pm = s["pm"][p]
        selesai_giliran = True
        if "simpan" in a:
            self._simpan(s, p, a["simpan"], ev)
        elif "ambil" in a:
            if a["ambil"] == "tumpukan":
                c = self._tarik_ke(s, p)
                loko_terbuka = False
                s["log"].append(f"{nm} mengambil kartu tumpukan")
            else:
                c = s["terbuka"].pop(a["ambil"])
                pm["kartu"][c] += 1
                loko_terbuka = c == LOKO
                self._isi_terbuka(s)
                s["log"].append(f"{nm} mengambil {c} terbuka")
            ev.append({"jenis": "rl_ambil", "p": nm, "kartu": None if a["ambil"] == "tumpukan" else c})
            if s["fase"] == "main" and not loko_terbuka and self._kartu_tersedia(s):
                s["fase"] = "ambil_kedua"
                selesai_giliran = False
            else:
                s["fase"] = "main"
        elif "klaim" in a:
            j = jalur_list()[a["klaim"]]
            for w, x in a["bayar"].items():
                pm["kartu"][w] -= x
                s["buang"].extend([w] * x)
            s["milik"][j["id"]] = p
            pm["jalur"].append(j["id"])
            pm["gerbong"] -= j["panjang"]
            pm["skor"] += POIN[j["panjang"]]
            kota = {k["id"]: k["nama"] for k in peta()["kota"]}
            s["log"].append(f"{nm} mengklaim {kota[j['a']]}–{kota[j['b']]} (+{POIN[j['panjang']]})")
            ev.append({"jenis": "rl_klaim", "p": nm, "jalur": j["id"], "a": kota[j["a"]], "b": kota[j["b"]], "panjang": j["panjang"],
                       "poin": POIN[j["panjang"]]})
            if s["terbuka"].count(LOKO) >= 3 or len(s["terbuka"]) < 5:
                self._isi_terbuka(s)
        elif "tiket" in a:
            pm["tawaran"] = [s["tdek"].pop(0) for _ in range(min(3, len(s["tdek"])))]
            s["fase"] = "pilih_tiket"
            selesai_giliran = False
            s["log"].append(f"{nm} mengambil tiket tujuan")
            ev.append({"jenis": "rl_tiket", "p": nm, "jumlah": len(pm["tawaran"])})
        else:
            s["fase"] = "main"
            s["log"].append(f"{nm} lewat")
            ev.append({"jenis": "rl_lewat", "p": nm})
        if a.get("lewat"):
            s["lewat_beruntun"] += 1
        elif selesai_giliran:
            s["lewat_beruntun"] = 0
        if selesai_giliran:
            self._akhir_giliran(s, p, ev)
        return ev

    def _simpan(self, s, p, idx: list[int], ev) -> None:
        pm = s["pm"][p]
        tw = pm["tawaran"] or []
        simpan = [tw[i] for i in idx]
        pm["tiket"].extend(simpan)
        s["tdek"].extend(t for i, t in enumerate(tw) if i not in idx)    # dikembalikan ke bawah tumpukan
        pm["tawaran"] = None
        if s["fase"] == "pilih_tiket":
            s["fase"] = "main"
        ev.append({"jenis": "rl_simpan", "p": s["names"][p], "jumlah": len(simpan)})

    def _akhir_giliran(self, s, p, ev) -> None:
        s["fase"] = "main"
        s["giliran_ke"] += 1
        if s["sisa_terakhir"] is not None:
            s["sisa_terakhir"] -= 1
        elif s["pm"][p]["gerbong"] <= 2:
            s["sisa_terakhir"] = s["n"]
            ev.append({"jenis": "rl_terakhir", "p": s["names"][p]})
        if (s["sisa_terakhir"] is not None and s["sisa_terakhir"] <= 0) or s["lewat_beruntun"] >= s["n"] \
                or s["giliran_ke"] >= BATAS_GILIRAN:
            self._hitung_akhir(s, ev)
            return
        s["giliran"] = (p + 1) % s["n"]

    def _hitung_akhir(self, s, ev) -> None:
        n = s["n"]
        panjang = [rute_terpanjang(s["pm"][p]["jalur"]) for p in range(n)]
        terpanjang = max(panjang)
        rincian = []
        for p in range(n):
            pm = s["pm"][p]
            jalur_poin = pm["skor"]
            plus = minus = 0
            for t in self._tiket_saya(s, p):
                if t["selesai"]:
                    plus += t["nilai"]
                else:
                    minus += t["nilai"]
            bonus = BONUS_TERPANJANG if terpanjang > 0 and panjang[p] == terpanjang else 0
            pm["skor"] = jalur_poin + plus - minus + bonus
            rincian.append({"jalur": jalur_poin, "tiket_plus": plus, "tiket_minus": minus, "terpanjang": panjang[p], "bonus": bonus,
                            "total": pm["skor"], "tiket": self._tiket_saya(s, p)})
        s["hasil"] = rincian
        s["selesai"] = True
        s["fase"] = "selesai"
        ev.append({"jenis": "rl_akhir", "skor": [pm["skor"] for pm in s["pm"]]})

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(pm["skor"]) for pm in s["pm"]]

    def tiebreak(self, s):
        if not s["hasil"]:
            return [0.0] * s["n"]
        return [float(r["tiket_plus"] - r["tiket_minus"]) for r in s["hasil"]]

    def reveal(self, s):
        return {"tiket": [self._tiket_saya(s, p) for p in range(s["n"])]} if s["selesai"] else {}

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        def jalur_sah():
            if s["selesai"] or s["fase"] != "main" or s["giliran"] != p:
                return []
            out = []
            for j in jalur_list():
                if self._bisa_klaim(s, p, j["id"]) is None:
                    b = self._saran_bayar(s, p, j["id"])
                    if b:
                        out.append({"id": j["id"], "a": j["a"], "b": j["b"], "panjang": j["panjang"], "warna": j["warna"], "bayar": b})
            return out

        def jalur_terpendek(a, b):
            a, b = str(a), str(b)
            kota = {k["id"] for k in peta()["kota"]}
            if a not in kota or b not in kota:
                raise ActionError("kota tidak dikenal")
            dist = {a: 0}
            asal: dict[str, tuple[str, int]] = {}
            q = [(0, a)]
            while q:
                d, u = heapq.heappop(q)
                if d > dist[u]:
                    continue
                if u == b:
                    break
                for j in jalur_list():
                    if u not in (j["a"], j["b"]):
                        continue
                    pemilik = s["milik"].get(j["id"])
                    if pemilik is not None and pemilik != p:
                        continue
                    if pemilik is None and self._bisa_klaim(s, p, j["id"]) is not None:
                        continue
                    v = j["b"] if j["a"] == u else j["a"]
                    w = 0 if pemilik == p else j["panjang"]
                    if d + w < dist.get(v, 10**9):
                        dist[v] = d + w
                        asal[v] = (u, j["id"])
                        heapq.heappush(q, (d + w, v))
            if b not in dist:
                return []
            out, u = [], b
            while u != a:
                u, jid = asal[u]
                if s["milik"].get(jid) is None:
                    out.append(jid)
            return list(reversed(out))

        def tiket():
            return self._tiket_saya(s, p)

        def kartu():
            return dict(s["pm"][p]["kartu"])

        def peta_():
            d = peta()
            return {"kota": [dict(k) for k in d["kota"]], "jalur": [{x: j[x] for x in ("id", "a", "b", "panjang", "warna", "ganda")} for j in d["jalur"]]}

        return {"jalur_sah": jalur_sah, "jalur_terpendek": jalur_terpendek, "tiket": tiket, "kartu": kartu, "peta": peta_}
