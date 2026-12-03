"""Blok Wilayah (ala Blokus): tiap pemain punya 21 keping poliomino. Keping baru harus menyentuh kepingmu sendiri
hanya di SUDUT (tidak boleh bersisian). Rebut ruang, tutup jalan lawan. Kotak terbanyak yang terpasang menang."""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, as_int

KEPING: dict[str, list[tuple[int, int]]] = {
    "I1": [(0, 0)], "I2": [(0, 0), (0, 1)], "I3": [(0, 0), (0, 1), (0, 2)], "V3": [(0, 0), (1, 0), (1, 1)],
    "I4": [(0, 0), (0, 1), (0, 2), (0, 3)], "L4": [(0, 0), (1, 0), (2, 0), (2, 1)], "T4": [(0, 0), (0, 1), (0, 2), (1, 1)],
    "O4": [(0, 0), (0, 1), (1, 0), (1, 1)], "Z4": [(0, 0), (0, 1), (1, 1), (1, 2)],
    "I5": [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4)], "L5": [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1)],
    "Y5": [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1)], "N5": [(0, 0), (0, 1), (1, 1), (1, 2), (1, 3)],
    "P5": [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0)], "U5": [(0, 0), (0, 2), (1, 0), (1, 1), (1, 2)],
    "V5": [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2)], "W5": [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2)],
    "Z5": [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2)], "T5": [(0, 0), (0, 1), (0, 2), (1, 1), (2, 1)],
    "F5": [(0, 1), (0, 2), (1, 0), (1, 1), (2, 1)], "X5": [(0, 1), (1, 0), (1, 1), (1, 2), (2, 1)],
}


def normal(sel) -> tuple[tuple[int, int], ...]:
    r0 = min(r for r, _ in sel)
    c0 = min(c for _, c in sel)
    return tuple(sorted((r - r0, c - c0) for r, c in sel))


def orientasi(sel) -> list[tuple[tuple[int, int], ...]]:
    out, x = set(), list(sel)
    for _ in range(4):
        x = [(c, -r) for r, c in x]
        out.add(normal(x))
        out.add(normal([(r, -c) for r, c in x]))
    return sorted(out)


BENTUK = {k: orientasi(v) for k, v in KEPING.items()}


class BlokWilayah(Game):
    id = "blok"
    nama = "Blok Wilayah"
    ringkas = ("Pasang 21 keping poliomino di papan. Keping barumu harus menyentuh kepingmu sendiri hanya di sudut. "
               "Rebut ruang dan tutup jalan lawan!")
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 4
    bot = False
    timer = 60
    label_skor = "Kotak"
    settings = []
    aturan = """
**Tujuan:** pasang kotak sebanyak-banyaknya.

- Tiap pemain punya **21 keping** (1–5 kotak, total 89 kotak). Giliran bergantian memasang satu keping (boleh diputar & dibalik).
- Keping pertama harus menutupi **titik awal**-mu (sudut papan; 2 pemain: titik bertanda di papan 14×14).
- Keping berikutnya harus menyentuh kepingmu sendiri **di sudut**, dan **tidak boleh bersisian** dengan kepingmu sendiri.
  Bersisian dengan keping lawan boleh.
- Tidak bisa memasang lagi? Tekan **Selesai**: kamu berhenti sampai game usai.
- **Skor:** jumlah kotak terpasang. Bonus +15 kalau semua keping terpasang, +5 lagi kalau keping terakhirmu yang 1 kotak.
"""
    format_aksi = """`{"keping": "L5", "sel": [[baris, kolom], ...]}` (posisi kotak keping di papan) atau `"selesai"`."""

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        if n == 2:
            N, awal = 14, [(4, 4), (9, 9)]
        else:
            N, awal = 20, [(0, 0), (0, 19), (19, 19), (19, 0)][:n]
        return {"seed": seed, "names": list(names), "cfg": cfg, "N": N, "awal": [list(a) for a in awal],
                "papan": [[None] * N for _ in range(N)], "sisa": [list(KEPING) for _ in range(n)], "berhenti": [False] * n,
                "terakhir": [None] * n, "giliran": 0, "langkah": 0, "selesai": False, "baru": None}

    # ------------------------------------------------------------ aturan pasang
    def _cek(self, s, p, sel) -> str | None:
        N, papan = s["N"], s["papan"]
        pertama = len(s["sisa"][p]) == len(KEPING)
        sudut = False
        for r, c in sel:
            if not (0 <= r < N and 0 <= c < N):
                return "Keping keluar dari papan."
            if papan[r][c] is not None:
                return "Kotak itu sudah terisi."
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < N and 0 <= cc < N and papan[rr][cc] == p:
                    return "Keping tidak boleh bersisian dengan kepingmu sendiri."
            for dr, dc in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                rr, cc = r + dr, c + dc
                if 0 <= rr < N and 0 <= cc < N and papan[rr][cc] == p:
                    sudut = True
        if pertama:
            if tuple(s["awal"][p]) not in {tuple(x) for x in sel}:
                return "Keping pertama harus menutupi titik awalmu."
            return None
        return None if sudut else "Keping harus menyentuh kepingmu sendiri di sudut."

    def langkah_ada(self, s, p) -> dict[str, Any] | None:
        """Satu langkah sah (untuk aksi bawaan & cek "masih bisa main")."""
        N, papan = s["N"], s["papan"]
        if len(s["sisa"][p]) == len(KEPING):
            jangkar = [tuple(s["awal"][p])]
        else:
            jangkar = []
            for r in range(N):
                for c in range(N):
                    if papan[r][c] is not None:
                        continue
                    if any(0 <= r + dr < N and 0 <= c + dc < N and papan[r + dr][c + dc] == p
                           for dr, dc in ((1, 1), (1, -1), (-1, 1), (-1, -1))):
                        jangkar.append((r, c))
        for k in sorted(s["sisa"][p], key=lambda x: -len(KEPING[x])):
            for bentuk in BENTUK[k]:
                for ar, ac in jangkar:
                    for br, bc in bentuk:
                        sel = [(ar + r - br, ac + c - bc) for r, c in bentuk]
                        if self._cek(s, p, sel) is None:
                            return {"keping": k, "sel": [list(x) for x in sel]}
        return None

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        return [] if s["selesai"] else [s["giliran"]]

    def over(self, s):
        return s["selesai"]

    def _skor(self, s, p) -> int:
        kotak = sum(len(KEPING[k]) for k in KEPING if k not in s["sisa"][p])
        if not s["sisa"][p]:
            kotak += 15 + (5 if s["terakhir"][p] == "I1" else 0)
        return kotak

    def scores(self, s):
        return [float(self._skor(s, p)) for p in range(len(s["names"]))]

    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        return {
            "N": s["N"], "langkah": s["langkah"], "papan": s["papan"], "awal": s["awal"],
            "giliran": None if s["selesai"] else n[s["giliran"]], "sisa": {n[p]: x for p, x in enumerate(s["sisa"])},
            "berhenti": {n[p]: x for p, x in enumerate(s["berhenti"])}, "skor": {n[p]: self._skor(s, p) for p in range(len(n))},
            "keping": {k: [list(x) for x in v] for k, v in KEPING.items()}, "baru": s["baru"],
        }

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p]})
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if s["selesai"] or p != s["giliran"]:
            raise ActionError("Belum giliranmu.")
        if a == "selesai":
            return "selesai"
        if not isinstance(a, dict) or not isinstance(a.get("keping"), str) or a["keping"] not in KEPING:
            raise ActionError("Pilih keping dulu.")
        k = a["keping"]
        if k not in s["sisa"][p]:
            raise ActionError("Keping itu sudah kamu pakai.")
        sel = a.get("sel")
        if not isinstance(sel, list) or len(sel) != len(KEPING[k]):
            raise ActionError("Posisi keping tidak lengkap.")
        try:
            sel = [(as_int(x[0], "baris"), as_int(x[1], "kolom")) for x in sel]
        except (TypeError, IndexError, KeyError) as e:
            raise ActionError("Posisi keping tidak valid.") from e
        if len(set(sel)) != len(sel) or normal(sel) not in BENTUK[k]:
            raise ActionError("Bentuk keping tidak cocok.")
        salah = self._cek(s, p, sel)
        if salah:
            raise ActionError(salah)
        return {"keping": k, "sel": [list(x) for x in sel]}

    def default(self, s, p):
        return self.langkah_ada(s, p) or "selesai"

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        p = s["giliran"]
        a = actions[p]
        if a == "selesai":
            s["berhenti"][p] = True
            ev.append({"jenis": "bw_selesai", "pemain": n[p]})
        else:
            for r, c in a["sel"]:
                s["papan"][r][c] = p
            s["sisa"][p].remove(a["keping"])
            s["terakhir"][p] = a["keping"]
            s["baru"] = a["sel"]
            ev.append({"jenis": "bw_pasang", "pemain": n[p], "keping": a["keping"]})
            if not s["sisa"][p]:
                s["berhenti"][p] = True
        s["langkah"] += 1
        aktif = [q for q in range(len(n)) if not s["berhenti"][q]]
        if not aktif:
            s["selesai"] = True
            ev.append({"jenis": "bw_akhir", "skor": {n[q]: self._skor(s, q) for q in range(len(n))}})
            return ev
        q = (p + 1) % len(n)
        while s["berhenti"][q]:
            q = (q + 1) % len(n)
        s["giliran"] = q
        return ev
