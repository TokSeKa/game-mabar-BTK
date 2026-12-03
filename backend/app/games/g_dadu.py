"""Dadu Bohong (Liar's Dice / Perudo): semua menyembunyikan dadunya, lalu bergiliran menawar "ada minimal N dadu angka F
di meja". Pemain berikutnya menaikkan tawaran atau menuduh BOHONG. Yang kalah tuduhan kehilangan satu dadu."""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng


class DaduBohong(Game):
    id = "dadu"
    nama = "Dadu Bohong"
    ringkas = ("Semua menyembunyikan dadu. Tawar berani (\"ada tujuh dadu angka 5 di meja!\") atau tuduh lawan bohong. "
               "Kalah tuduhan = kehilangan dadu. Yang terakhir masih punya dadu menang.")
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 8
    bot = False
    timer = 45
    jeda_pada, jeda_hasil = ("dd_buka",), 5.0
    label_skor = "Peringkat"
    settings = [
        Setting("dadu", "Dadu tiap pemain", "int", 5, 2, 6),
        Setting("joker", "Angka 1 = joker", "bool", True, grup="aturan",
                ket="Dadu angka 1 ikut dihitung sebagai angka apa pun yang ditawar. Menawar angka 1 cukup setengah jumlahnya "
                    "(dibulatkan ke atas); kembali dari angka 1 harus 2× + 1. Tawaran pembuka tidak boleh angka 1."),
        Setting("tepat", "Boleh menebak TEPAT", "bool", True, grup="aturan",
                ket="Selain menuduh bohong, boleh bilang tawaran terakhir TEPAT. Benar: dadumu bertambah 1 (maks. jumlah "
                    "awal). Salah: dadumu berkurang 1."),
        Setting("lihat_jumlah", "Tampilkan jumlah dadu tiap pemain", "bool", True, grup="informasi"),
    ]
    aturan = """
**Tujuan:** jadi pemain terakhir yang masih punya dadu.

1. Tiap ronde semua dadu dikocok. Kamu hanya melihat dadumu sendiri.
2. Bergiliran menawar: **"ada minimal N dadu angka F di meja"** (semua dadu semua pemain). Tawaran berikutnya harus lebih
   tinggi: jumlah lebih banyak, atau jumlah sama dengan angka lebih besar.
3. Daripada menaikkan, kamu boleh menuduh **BOHONG!** Semua dadu dibuka: kalau jumlahnya kurang dari tawaran, penawar
   kehilangan 1 dadu; kalau cukup, penuduh yang kehilangan 1 dadu.
4. **Joker** (bawaan): angka 1 ikut dihitung sebagai angka apa pun.
5. **TEPAT** (bawaan): tebak jumlahnya pas. Benar = dadumu bertambah 1, salah = berkurang 1.
6. Yang kalah memulai ronde berikutnya. Dadu habis = keluar.
"""
    format_aksi = """`{"tawar": [jumlah, angka]}`, `"bohong"`, atau `"tepat"`."""

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg, "jml": [int(cfg["dadu"])] * n,
                             "ronde": 0, "langkah": 0, "keluar": [], "riwayat": [], "selesai": False}
        self._ronde_baru(s, rng(s, "mulai").randrange(n))
        return s

    def _hidup(self, s) -> list[int]:
        return [p for p, j in enumerate(s["jml"]) if j > 0]

    def _ronde_baru(self, s, mulai: int):
        s["ronde"] += 1
        r = rng(s, "lempar", s["ronde"])
        s["lempar"] = [sorted(r.randint(1, 6) for _ in range(j)) for j in s["jml"]]
        s["tawaran"] = []                  # [(pemain, jumlah, angka)]
        hidup = self._hidup(s)
        while mulai not in hidup:
            mulai = (mulai + 1) % len(s["names"])
        s["giliran"] = mulai

    def _berikut(self, s, p: int) -> int:
        n = len(s["names"])
        q = (p + 1) % n
        while s["jml"][q] == 0:
            q = (q + 1) % n
        return q

    # ------------------------------------------------------------ aturan tawar
    def _boleh(self, s, q: int, f: int) -> str | None:
        joker = s["cfg"]["joker"]
        total = sum(s["jml"])
        if not 1 <= f <= 6:
            return "Angka dadu harus 1–6."
        if not 1 <= q <= total:
            return f"Jumlah harus 1–{total} (semua dadu di meja)."
        if not s["tawaran"]:
            if joker and f == 1:
                return "Tawaran pembuka tidak boleh angka 1 (joker)."
            return None
        _, pq, pf = s["tawaran"][-1]
        if not joker or (pf != 1 and f != 1):
            ok = q > pq or (q == pq and f > pf)
            return None if ok else f"Harus lebih tinggi dari {pq}× angka {pf}: jumlah lebih banyak, atau jumlah sama dengan angka lebih besar."
        if pf != 1:                                   # pindah ke angka 1: cukup setengah
            need = (pq + 1) // 2
            return None if q >= need else f"Menawar angka 1 minimal {need}× (setengah dari {pq}, dibulatkan ke atas)."
        if f == 1:
            return None if q > pq else f"Tawaran angka 1 berikutnya minimal {pq + 1}×."
        need = pq * 2 + 1                             # kembali dari angka 1
        return None if q >= need else f"Kembali dari angka 1 minimal {need}× (2 × {pq} + 1)."

    def _hitung(self, s, f: int) -> int:
        joker = s["cfg"]["joker"]
        return sum(1 for dd in s["lempar"] for d in dd if d == f or (joker and f != 1 and d == 1))

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        return [] if s["selesai"] else [s["giliran"]]

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        n = len(s["names"])
        out = [0.0] * n
        for k, p in enumerate(s["keluar"]):
            out[p] = float(k)
        for p in self._hidup(s):
            out[p] = float(n - 1)
        return out

    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        semua = viewer == "semua" or s["selesai"]
        v: dict[str, Any] = {
            "ronde": s["ronde"], "langkah": s["langkah"], "giliran": None if s["selesai"] else n[s["giliran"]],
            "total": sum(s["jml"]), "joker": s["cfg"]["joker"], "tepat": s["cfg"]["tepat"],
            "tawaran": [{"pemain": n[p], "jumlah": q, "angka": f} for p, q, f in s["tawaran"]],
            "keluar": [n[p] for p in s["keluar"]], "riwayat": s["riwayat"][-8:], "maks": s["cfg"]["dadu"],
            "jumlah": {n[p]: j for p, j in enumerate(s["jml"])} if (s["cfg"]["lihat_jumlah"] or semua) else None,
            "hidup": [n[p] for p in self._hidup(s)],
        }
        if semua:
            v["dadu"] = {n[p]: d for p, d in enumerate(s["lempar"]) if d}
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p], "dadu_saya": s["lempar"][p], "jumlah_saya": s["jml"][p]})
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p != s["giliran"] or s["selesai"]:
            raise ActionError("Belum giliranmu.")
        if a in ("bohong", "tepat"):
            if not s["tawaran"]:
                raise ActionError("Belum ada tawaran. Buka dengan tawaran dulu.")
            if a == "tepat" and not s["cfg"]["tepat"]:
                raise ActionError("Tebakan TEPAT dimatikan di room ini.")
            return a
        if not isinstance(a, dict) or not isinstance(a.get("tawar"), (list, tuple)) or len(a["tawar"]) != 2:
            raise ActionError("Tawaran harus berbentuk {\"tawar\": [jumlah, angka]}.")
        q, f = as_int(a["tawar"][0], "jumlah"), as_int(a["tawar"][1], "angka")
        salah = self._boleh(s, q, f)
        if salah:
            raise ActionError(salah)
        return {"tawar": [q, f]}

    def default(self, s, p):
        if not s["tawaran"]:
            return {"tawar": [1, 2]}
        return "bohong"

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        p = s["giliran"]
        a = actions[p]
        if isinstance(a, dict):
            q, f = a["tawar"]
            s["tawaran"].append((p, q, f))
            ev.append({"jenis": "dd_tawar", "pemain": n[p], "jumlah": q, "angka": f})
            s["giliran"] = self._berikut(s, p)
        else:
            self._buka(s, p, a, ev)
        s["langkah"] += 1
        return ev

    def _buka(self, s, p, jenis, ev):
        n = s["names"]
        bp, q, f = s["tawaran"][-1]
        ada = self._hitung(s, f)
        if jenis == "bohong":
            kalah = p if ada >= q else bp
            ubah = {kalah: -1}
        else:
            ubah = {p: 1 if ada == q else -1}
            if ubah[p] > 0 and s["jml"][p] >= s["cfg"]["dadu"]:
                ubah[p] = 0
        rec = {"ronde": s["ronde"], "cara": jenis, "oleh": n[p], "penawar": n[bp], "jumlah": q, "angka": f, "ada": ada,
               "dadu": {n[x]: d for x, d in enumerate(s["lempar"]) if d}, "ubah": {n[x]: d for x, d in ubah.items()}}
        s["riwayat"].append(rec)
        ev.append({"jenis": "dd_buka", **rec})
        mulai = p
        for x, d in ubah.items():
            s["jml"][x] = max(0, s["jml"][x] + d)
            if d < 0:
                mulai = x
            if s["jml"][x] == 0:
                s["keluar"].append(x)
                ev.append({"jenis": "dd_keluar", "pemain": n[x]})
        hidup = self._hidup(s)
        if len(hidup) <= 1:
            s["selesai"] = True
            ev.append({"jenis": "dd_akhir", "pemenang": n[hidup[0]] if hidup else None})
            return
        self._ronde_baru(s, mulai)
