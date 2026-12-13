"""Pencari langkah untuk bot game Susun (mode Kata dan mode Angka).

Bukan pencari lengkap ala mesin Scrabble: ia mencoba (1) kata/persamaan dari keping rak saja untuk langkah pertama, dan
(2) kata/persamaan yang menyilang SATU keping di papan. Setiap calon diperiksa ulang dengan `Susun._hitung` (aturan resmi
game), jadi semua langkah yang dikembalikan pasti sah. Tanpa keacakan: urutan pencarian tetap.
"""

from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations
from typing import Any

from .base import ActionError

N = 15
TENGAH = (7, 7)
KALI, BAGI, KURANG = "×", "÷", "-"


@lru_cache(maxsize=1)
def indeks_anagram() -> dict[str, tuple[str, ...]]:
    from .g_susun import kamus
    kbbi, turunan = kamus()
    out: dict[str, list[str]] = {}
    for w in sorted(kbbi | turunan):
        if 2 <= len(w) <= 8 and w.isalpha() and w.isascii():
            out.setdefault("".join(sorted(w)), []).append(w)
    return {k: tuple(v) for k, v in out.items()}


def _kosong(papan, r, c) -> bool:
    return not (0 <= r < N and 0 <= c < N) or papan[r][c] is None


def _sel_garis(r0, c0, dr, dc, k):
    return [(r0 + dr * i, c0 + dc * i) for i in range(k)]


def _ruang_bebas(papan, sel, silang: tuple[int, int] | None) -> bool:
    """Semua sel di papan, kosong kecuali sel silang, dan ujung-ujungnya kosong (deret tidak memanjang)."""
    for r, c in sel:
        if not (0 <= r < N and 0 <= c < N):
            return False
        if (r, c) != silang and papan[r][c] is not None:
            return False
    (r1, c1), (r2, c2) = sel[0], sel[-1]
    dr, dc = (0, 1) if r1 == r2 else (1, 0)
    return _kosong(papan, r1 - dr, c1 - dc) and _kosong(papan, r2 + dr, c2 + dc)


class Pencari:
    def __init__(self, game, s, p, batas_cek: int = 260):
        self.g, self.s, self.p = game, s, p
        self.papan = s["papan"]
        self.rak = s["rak"][p]
        self.batas = batas_cek
        self.cek = 0
        self.hasil: dict[str, dict[str, Any]] = {}

    # ------------------------------------------------------------ umum
    def _coba(self, items: list[tuple[int, int, int, Any]]) -> None:
        if self.cek >= self.batas:
            return
        kunci = str(sorted((r, c, t, str(x)) for r, c, t, x in items))
        if kunci in self.hasil:
            return
        self.cek += 1
        try:
            h = self.g._hitung(self.s, self.p, items)
        except ActionError:
            return
        if h["salah"]:
            return
        teks = " / ".join(d["teks"] for d in h["deret"])
        self.hasil[kunci] = {"aksi": {"pasang": [[r, c, t, h["baru"][(r, c)]["s"]] for r, c, t, _ in items]},
                             "skor": h["skor"], "keping": len(items), "teks": teks,
                             "kosong": sum(1 for _, _, t, _ in items if self._tile(t)["f"] == "?")}

    def _tile(self, tid):
        return next(t for t in self.rak if t["id"] == tid)

    def _papan_kosong(self) -> bool:
        return all(x is None for row in self.papan for x in row)

    def _silang(self) -> list[tuple[int, int]]:
        return [(r, c) for r in range(N) for c in range(N) if self.papan[r][c] is not None]

    def hasil_urut(self) -> list[dict[str, Any]]:
        return sorted(self.hasil.values(), key=lambda x: (-x["skor"], -x["keping"], x["teks"]))

    # ------------------------------------------------------------ mode kata
    def kata(self) -> list[dict[str, Any]]:
        idx = indeks_anagram()
        huruf = [t for t in self.rak if t["f"] != "?"]
        subset: dict[str, list[dict[str, Any]]] = {}
        for k in range(len(huruf), 0, -1):
            for kombi in combinations(huruf, k):
                kunci = "".join(sorted(t["f"] for t in kombi))
                subset.setdefault(kunci, list(kombi))
        urut = sorted(subset, key=lambda x: -len(x))
        if self._papan_kosong():
            for kunci in urut:
                for w in idx.get(kunci, ()):
                    for awal in range(max(0, 7 - len(w) + 1), 8):
                        sel = _sel_garis(7, awal, 0, 1, len(w))
                        if TENGAH in sel and _ruang_bebas(self.papan, sel, None):
                            self._pasang_kata(w, sel, None, subset[kunci])
                if self.cek >= self.batas:
                    break
            return self.hasil_urut()
        silang = self._silang()
        for kunci in urut:
            for (r, c) in silang:
                L = self.papan[r][c]["s"]
                for w in idx.get("".join(sorted(kunci + L)), ()):
                    for i, ch in enumerate(w):
                        if ch != L:
                            continue
                        for dr, dc in ((0, 1), (1, 0)):
                            sel = _sel_garis(r - dr * i, c - dc * i, dr, dc, len(w))
                            if _ruang_bebas(self.papan, sel, (r, c)):
                                self._pasang_kata(w, sel, (r, c), subset[kunci])
                if self.cek >= self.batas:
                    return self.hasil_urut()
        return self.hasil_urut()

    def _pasang_kata(self, w, sel, silang, keping) -> None:
        sisa = list(keping)
        items = []
        for ch, (r, c) in zip(w, sel):
            if (r, c) == silang:
                continue
            t = next((x for x in sisa if x["f"] == ch), None)
            if t is None:
                return
            sisa.remove(t)
            items.append((r, c, t["id"], None))
        if items:
            self._coba(items)

    # ------------------------------------------------------------ mode angka
    def angka(self) -> list[dict[str, Any]]:
        rak = self.rak
        bil = [t for t in rak if t["f"].isdigit()]
        op_keping = [t for t in rak if t["f"] in ("+", KURANG, KALI, BAGI, "+/-", "×/÷")]
        sama = [t for t in rak if t["f"] == "="]
        kosong = [t for t in rak if t["f"] == "?"]

        def ops_untuk(sym):
            out = [t for t in op_keping if t["f"] == sym or (t["f"] == "+/-" and sym in ("+", KURANG))
                   or (t["f"] == "×/÷" and sym in (KALI, BAGI))]
            return out + kosong

        def hitung(a, op, b):
            a, b = Fraction(int(a)), Fraction(int(b))
            if op == "+":
                return a + b
            if op == KURANG:
                return a - b
            if op == KALI:
                return a * b
            return a / b if b != 0 else None

        # persamaan "a op b = c" (dan "c = a op b") dari keping rak, plus "a = a"
        calon: list[list[tuple[str, dict[str, Any] | None]]] = []
        for a, b, c in permutations(bil, 3):
            for op in ("+", KURANG, KALI, BAGI):
                v = hitung(a["f"], op, b["f"])
                if v is None or v != int(c["f"]):
                    continue
                for t_op in ops_untuk(op)[:1]:
                    for t_eq in (sama[:1] or [x for x in kosong if x is not t_op][:1]):
                        if t_eq is t_op:
                            continue
                        calon.append([(a["f"], a), (op, t_op), (b["f"], b), ("=", t_eq), (c["f"], c)])
                        calon.append([(c["f"], c), ("=", t_eq), (a["f"], a), (op, t_op), (b["f"], b)])
        for a, b in permutations(bil, 2):
            if a["f"] == b["f"] and sama:
                calon.append([(a["f"], a), ("=", sama[0]), (b["f"], b)])
        if self._papan_kosong():
            for eq in sorted(calon, key=lambda e: -len(e)):
                for awal in range(max(0, 7 - len(eq) + 1), 8):
                    sel = _sel_garis(7, awal, 0, 1, len(eq))
                    if TENGAH in sel and _ruang_bebas(self.papan, sel, None):
                        self._pasang_eq(eq, sel, None)
                if self.cek >= self.batas:
                    break
            return self.hasil_urut()
        # menyilang satu keping papan: keping itu menggantikan salah satu suku persamaan
        for (r, c) in self._silang():
            x = self.papan[r][c]["s"]
            for eq in self._eq_silang(x, bil, ops_untuk, sama, kosong, hitung):
                for i, (sym, t) in enumerate(eq):
                    if t is not None:
                        continue
                    for dr, dc in ((0, 1), (1, 0)):
                        sel = _sel_garis(r - dr * i, c - dc * i, dr, dc, len(eq))
                        if _ruang_bebas(self.papan, sel, (r, c)):
                            self._pasang_eq(eq, sel, (r, c))
                if self.cek >= self.batas:
                    return self.hasil_urut()
        return self.hasil_urut()

    def _eq_silang(self, x, bil, ops_untuk, sama, kosong, hitung):
        """Persamaan 5 suku yang memakai simbol papan x tepat satu kali (keping None = keping papan)."""
        out = []
        angka_papan = x.isdigit()
        if angka_papan:
            for a, b in permutations(bil, 2):
                for op in ("+", KURANG, KALI, BAGI):
                    t_op = (ops_untuk(op) or [None])[0]
                    t_eq = (sama or [k for k in kosong if k is not t_op] or [None])[0]
                    if t_op is None or t_eq is None or t_eq is t_op:
                        continue
                    # x op a = b, a op x = b, a op b = x
                    v1 = hitung(x, op, a["f"])
                    if v1 is not None and v1 == int(b["f"]):
                        out.append([(x, None), (op, t_op), (a["f"], a), ("=", t_eq), (b["f"], b)])
                    v2 = hitung(a["f"], op, x)
                    if v2 is not None and v2 == int(b["f"]):
                        out.append([(a["f"], a), (op, t_op), (x, None), ("=", t_eq), (b["f"], b)])
                    v3 = hitung(a["f"], op, b["f"])
                    if v3 is not None and v3 == int(x):
                        out.append([(a["f"], a), (op, t_op), (b["f"], b), ("=", t_eq), (x, None)])
                        out.append([(x, None), ("=", t_eq), (a["f"], a), (op, t_op), (b["f"], b)])
        elif x == "=":
            for a, b, c in permutations(bil, 3):
                for op in ("+", KURANG, KALI, BAGI):
                    t_op = (ops_untuk(op) or [None])[0]
                    v = hitung(a["f"], op, b["f"])
                    if t_op is not None and v is not None and v == int(c["f"]):
                        out.append([(a["f"], a), (op, t_op), (b["f"], b), ("=", None), (c["f"], c)])
        elif x in ("+", KURANG, KALI, BAGI):
            t_eq = (sama or kosong or [None])[0]
            if t_eq is not None:
                for a, b, c in permutations(bil, 3):
                    v = hitung(a["f"], x, b["f"])
                    if v is not None and v == int(c["f"]):
                        out.append([(a["f"], a), (x, None), (b["f"], b), ("=", t_eq), (c["f"], c)])
        return out[:60]

    def _pasang_eq(self, eq, sel, silang) -> None:
        items, dipakai = [], set()
        for (sym, t), (r, c) in zip(eq, sel):
            if (r, c) == silang:
                if t is not None:
                    return
                continue
            if t is None or t["id"] in dipakai:
                return
            dipakai.add(t["id"])
            f = t["f"]
            items.append((r, c, t["id"], sym if f in ("+/-", "×/÷", "?") else None))
        if items:
            self._coba(items)


def cari(game, s, p, batas_cek: int = 260) -> list[dict[str, Any]]:
    pc = Pencari(game, s, p, batas_cek)
    return pc.kata() if s["mode"] == "kata" else pc.angka()
