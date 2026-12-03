"""Rebutan Lauk (draft ala Sushi Go): ambil satu kartu dari tangan, oper sisanya ke tetangga. Kumpulkan set lauk
yang bernilai, rebut mayoritas kerupuk, dan simpan es campur untuk akhir game. 3 ronde."""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

KARTU: dict[str, dict[str, Any]] = {
    "ayam": {"nama": "Ayam goreng", "emoji": "🍗", "ket": "lauk 3", "jumlah": 5},
    "ikan": {"nama": "Ikan bakar", "emoji": "🐟", "ket": "lauk 2", "jumlah": 10},
    "telur": {"nama": "Telur ceplok", "emoji": "🍳", "ket": "lauk 1", "jumlah": 5},
    "sambal": {"nama": "Sambal", "emoji": "🌶️", "ket": "lauk berikutnya ×3", "jumlah": 6},
    "tempe": {"nama": "Tempe", "emoji": "🟫", "ket": "2 tempe = 5", "jumlah": 14},
    "sate": {"nama": "Sate", "emoji": "🍢", "ket": "3 sate = 10", "jumlah": 14},
    "bakwan": {"nama": "Bakwan", "emoji": "🥟", "ket": "1/3/6/10/15", "jumlah": 14},
    "kerupuk1": {"nama": "Kerupuk", "emoji": "🍘", "ket": "×1 (mayoritas)", "jumlah": 6, "ikon": 1},
    "kerupuk2": {"nama": "Kerupuk", "emoji": "🍘", "ket": "×2 (mayoritas)", "jumlah": 12, "ikon": 2},
    "kerupuk3": {"nama": "Kerupuk", "emoji": "🍘", "ket": "×3 (mayoritas)", "jumlah": 8, "ikon": 3},
    "es": {"nama": "Es campur", "emoji": "🍧", "ket": "dihitung di akhir game", "jumlah": 10},
}
LAUK = {"ayam": 3, "ikan": 2, "telur": 1}
BAKWAN = [0, 1, 3, 6, 10, 15]


class RebutanLauk(Game):
    id = "lauk"
    nama = "Rebutan Lauk"
    ringkas = ("Draft kartu makanan: ambil satu, oper sisanya. Kumpulkan set sate & tempe, sambal buat lauk ×3, rebut "
               "mayoritas kerupuk, dan ambil kartu yang dibutuhkan lawan!")
    kategori = "simultan"
    min_pemain = 2
    max_pemain = 8
    bot = False
    timer = 30
    jeda_pada, jeda_hasil = ("lk_ronde",), 6.0
    label_skor = "Poin"
    settings = [
        Setting("ronde", "Jumlah ronde", "int", 3, 1, 5),
        Setting("lihat_tangan", "Lihat isi tangan yang akan datang", "bool", False, grup="informasi",
                ket="Kartu di tangan pemain sebelahmu (yang akan dioper kepadamu) ikut terlihat."),
    ]
    aturan = """
**Tiap giliran** semua pemain diam-diam mengambil **1 kartu** dari tangannya, lalu tangan dioper ke tetangga (ronde
ganjil ke kanan, genap ke kiri). Ronde selesai saat tangan habis; game 3 ronde.

**Nilai kartu**
- 🍗 Ayam 3 · 🐟 Ikan 2 · 🍳 Telur 1. 🌶️ **Sambal**: lauk berikutnya yang kamu ambil bernilai ×3.
- 🟫 **Tempe**: tiap 2 = 5 poin. 🍢 **Sate**: tiap 3 = 10 poin. 🥟 **Bakwan**: 1/2/3/4/5+ kartu = 1/3/6/10/15.
- 🍘 **Kerupuk** (×1–×3): tiap ronde, jumlah ikon terbanyak +6, terbanyak kedua +3 (seri dibagi).
- 🍧 **Es campur** disimpan sampai akhir game: terbanyak +6, paling sedikit −6 (seri dibagi; tanpa minus kalau 2 pemain).
"""
    format_aksi = """`{"ambil": nomor_kartu_di_tangan}`"""

    # ------------------------------------------------------------ setup
    def _tangan_awal(self, n: int) -> int:
        return {2: 10, 3: 9, 4: 8, 5: 7}.get(n, 6)

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg, "langkah": 0, "ronde": 0,
                             "skor": [0] * n, "es": [0] * n, "riwayat": [], "selesai": False}
        satu = sum(x["jumlah"] for x in KARTU.values())
        perlu = n * self._tangan_awal(n) * int(cfg["ronde"])
        kali = -(-perlu // satu)                      # dek digandakan kalau kartu satu set tidak cukup
        dek = [t for t, x in KARTU.items() for _ in range(x["jumlah"] * kali)]
        rng(s, "dek").shuffle(dek)
        s["dek"] = [{"id": i, "t": t} for i, t in enumerate(dek)]
        self._ronde_baru(s)
        return s

    def _ronde_baru(self, s):
        s["ronde"] += 1
        n = len(s["names"])
        k = self._tangan_awal(n)
        s["tangan"] = [[s["dek"].pop() for _ in range(k)] for _ in range(n)]
        s["meja"] = [[] for _ in range(n)]

    def _arah(self, s) -> int:
        return 1 if s["ronde"] % 2 == 1 else -1

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        return [] if s["selesai"] else list(range(len(s["names"])))

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    def tiebreak(self, s):
        return [float(x) for x in s["es"]]

    # ------------------------------------------------------------ nilai
    @staticmethod
    def nilai_meja(meja: list[str]) -> dict[str, int]:
        sambal, lauk = 0, 0
        for t in meja:
            if t == "sambal":
                sambal += 1
            elif t in LAUK:
                x = LAUK[t]
                if sambal:
                    x, sambal = x * 3, sambal - 1
                lauk += x
        c = {t: meja.count(t) for t in ("tempe", "sate", "bakwan")}
        return {"lauk": lauk, "tempe": c["tempe"] // 2 * 5, "sate": c["sate"] // 3 * 10, "bakwan": BAKWAN[min(c["bakwan"], 5)]}

    @staticmethod
    def mayoritas(nilai: list[int], besar: int, kedua: int, minus: int | None = None) -> list[int]:
        """Bonus terbanyak (+besar), terbanyak kedua (+kedua, hanya kalau terbanyak tidak seri), paling sedikit (minus)."""
        out = [0] * len(nilai)
        ada = sorted({x for x in nilai if x > 0}, reverse=True) if minus is None else sorted(set(nilai), reverse=True)
        if not ada:
            return out
        top = [p for p, x in enumerate(nilai) if x == ada[0]]
        for p in top:
            out[p] += besar // len(top)
        if len(top) == 1 and len(ada) > 1 and kedua:
            dua = [p for p, x in enumerate(nilai) if x == ada[1]]
            for p in dua:
                out[p] += kedua // len(dua)
        if minus is not None and len(ada) > 1:
            bawah = [p for p, x in enumerate(nilai) if x == ada[-1]]
            for p in bawah:
                out[p] -= minus // len(bawah)
        return out

    # ------------------------------------------------------------ tampilan
    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        v: dict[str, Any] = {
            "ronde": s["ronde"], "ronde_total": s["cfg"]["ronde"], "langkah": s["langkah"], "arah": self._arah(s),
            "meja": {n[p]: [c["t"] for c in m] for p, m in enumerate(s["meja"])},
            "tangan_jumlah": {n[p]: len(h) for p, h in enumerate(s["tangan"])},
            "skor": {n[p]: x for p, x in enumerate(s["skor"])}, "es": {n[p]: x for p, x in enumerate(s["es"])},
            "riwayat": s["riwayat"], "kartu": KARTU, "selesai": s["selesai"],
        }
        if viewer == "semua":
            v["tangan"] = {n[p]: [c["t"] for c in h] for p, h in enumerate(s["tangan"])}
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p], "tangan_saya": [c["t"] for c in s["tangan"][p]]})
        if s["cfg"]["lihat_tangan"]:
            dari = (p - self._arah(s)) % len(s["names"])
            v["tangan_datang"] = {"dari": s["names"][dari], "kartu": [c["t"] for c in s["tangan"][dari]]}
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if s["selesai"]:
            raise ActionError("Game sudah selesai.")
        i = as_int(a.get("ambil") if isinstance(a, dict) else a, "nomor kartu")
        if not 0 <= i < len(s["tangan"][p]):
            raise ActionError("Pilih salah satu kartu di tanganmu.")
        return {"ambil": i}

    def default(self, s, p):
        return {"ambil": 0}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = len(s["names"])
        for p in range(n):
            i = actions[p]["ambil"]
            s["meja"][p].append(s["tangan"][p].pop(i))
        ev.append({"jenis": "lk_ambil", "ambil": {s["names"][p]: s["meja"][p][-1]["t"] for p in range(n)}})
        d = self._arah(s)
        s["tangan"] = [s["tangan"][(p - d) % n] for p in range(n)]
        if not s["tangan"][0]:
            self._akhir_ronde(s, ev)
        s["langkah"] += 1
        return ev

    def _akhir_ronde(self, s, ev):
        names = s["names"]
        n = len(names)
        meja = [[c["t"] for c in m] for m in s["meja"]]
        rinci = [self.nilai_meja(m) for m in meja]
        ikon = [sum(KARTU[t].get("ikon", 0) for t in m) for m in meja]
        bonus = self.mayoritas(ikon, 6, 3)
        hasil = {}
        for p in range(n):
            rinci[p]["kerupuk"] = bonus[p]
            s["es"][p] += meja[p].count("es")
            tot = sum(rinci[p].values())
            s["skor"][p] += tot
            hasil[names[p]] = {**rinci[p], "total": tot}
        rec: dict[str, Any] = {"ronde": s["ronde"], "hasil": hasil, "meja": {names[p]: meja[p] for p in range(n)}}
        if s["ronde"] >= s["cfg"]["ronde"]:
            es = self.mayoritas(s["es"], 6, 0, None if n == 2 else 6)
            for p in range(n):
                s["skor"][p] += es[p]
            rec["es"] = {names[p]: es[p] for p in range(n)}
            s["selesai"] = True
        s["riwayat"].append(rec)
        ev.append({"jenis": "lk_ronde", **rec})
        if not s["selesai"]:
            self._ronde_baru(s)
