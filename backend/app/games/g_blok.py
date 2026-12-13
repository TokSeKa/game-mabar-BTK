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
    bot = True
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
    format_info = """```
{ "N": 20, "papan": [[None, 0, ...], ...],      # nomor kursi pemilik tiap kotak, None = kosong
  "giliran": "Ani", "sisa": {"Ani": ["I1", "I2", "L5", ...], ...}, "awal": [[0, 0], [0, 19], ...],
  "skor": {"Ani": 12, ...}, "berhenti": {"Ani": false, ...}, "keping": {"L5": [[0, 0], [1, 0], ...], ...} }
```"""
    lib_docs = [
        {"nama": "calon_langkah", "jenis": "fungsi", "tanda": "calon_langkah()",
         "ket": 'Sampai 80 langkah sah pilihan: [{"aksi": {...}, "ukuran": 5, "sudut_baru": 3, "tutup_lawan": 1, "jarak_tengah": 6.5}, ...]. '
                '"sudut_baru" = kotak sudut baru yang bisa kamu pakai nanti, "tutup_lawan" = kotak sudut lawan yang tertutup. Kosong = tidak bisa main lagi.'},
    ]
    templates = [
        {"id": "besar", "nama": "Besar Dulu", "ket": "Pasang keping terbesar dulu; kalau sama, yang membuka sudut baru paling banyak.",
         "kode": '''
def aksi():
    terbaik, nilai = None, -999
    for c in calon_langkah():
        n = c["ukuran"] * 10 + c["sudut_baru"]
        if n > nilai:
            terbaik, nilai = c, n
    return terbaik["aksi"] if terbaik else "selesai"
'''},
        {"id": "hadang", "nama": "Penghadang", "ket": "Utamakan menutup sudut lawan, tetap memilih keping besar.",
         "kode": '''
def aksi():
    terbaik, nilai = None, -999
    for c in calon_langkah():
        n = c["tutup_lawan"] * 4 + c["ukuran"] * 2 + c["sudut_baru"]
        if n > nilai:
            terbaik, nilai = c, n
    return terbaik["aksi"] if terbaik else "selesai"
'''},
        {"id": "ekspansi", "nama": "Ekspansi", "ket": "Kejar sudut baru sebanyak mungkin dan bergerak ke tengah papan.",
         "kode": '''
def aksi():
    terbaik, nilai = None, -999
    for c in calon_langkah():
        n = c["sudut_baru"] * 3 + c["ukuran"] * 2 - c["jarak_tengah"]
        if n > nilai:
            terbaik, nilai = c, n
    return terbaik["aksi"] if terbaik else "selesai"
'''},
    ]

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

    # ------------------------------------------------------------ bot
    def _jangkar(self, s, q) -> set[tuple[int, int]]:
        N, papan = s["N"], s["papan"]
        if len(s["sisa"][q]) == len(KEPING):
            a = tuple(s["awal"][q])
            return {a} if papan[a[0]][a[1]] is None else set()
        out = set()
        for r in range(N):
            for c in range(N):
                if papan[r][c] is not None:
                    continue
                if any(0 <= r + dr < N and 0 <= c + dc < N and papan[r + dr][c + dc] == q for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    continue
                if any(0 <= r + dr < N and 0 <= c + dc < N and papan[r + dr][c + dc] == q for dr, dc in ((1, 1), (1, -1), (-1, 1), (-1, -1))):
                    out.add((r, c))
        return out

    def calon(self, s, p, batas: int = 80) -> list[dict[str, Any]]:
        N, papan = s["N"], s["papan"]
        terlarang = {(r + dr, c + dc) for r in range(N) for c in range(N) if papan[r][c] == p
                     for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))}
        jangkar = self._jangkar(s, p)
        lawan = set()
        for q in range(len(s["names"])):
            if q != p and not s["berhenti"][q]:
                lawan |= self._jangkar(s, q)
        pusat = (N - 1) / 2
        lihat: set[tuple[str, tuple]] = set()
        semua = []
        for k in s["sisa"][p]:
            for bentuk in BENTUK[k]:
                for ar, ac in jangkar:
                    for br, bc in bentuk:
                        sel = [(ar + r - br, ac + c - bc) for r, c in bentuk]
                        key = (k, tuple(sorted(sel)))
                        if key in lihat:
                            continue
                        lihat.add(key)
                        if not all(0 <= r < N and 0 <= c < N and papan[r][c] is None and (r, c) not in terlarang for r, c in sel):
                            continue
                        isi = set(sel)
                        sisi = {(r + dr, c + dc) for r, c in sel for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))}
                        baru = {(r + dr, c + dc) for r, c in sel for dr, dc in ((1, 1), (1, -1), (-1, 1), (-1, -1))}
                        baru = {x for x in baru if 0 <= x[0] < N and 0 <= x[1] < N and papan[x[0]][x[1]] is None
                                and x not in isi and x not in sisi and x not in terlarang and x not in jangkar}
                        semua.append({"aksi": {"keping": k, "sel": [list(x) for x in sel]}, "ukuran": len(sel),
                                      "sudut_baru": len(baru), "tutup_lawan": len(isi & lawan),
                                      "jarak_tengah": round(sum(abs(r - pusat) + abs(c - pusat) for r, c in sel) / len(sel), 1)})
        if len(semua) <= batas:
            return semua
        pilih: dict[str, dict[str, Any]] = {}
        sepertiga = batas // 3
        for kunci in (lambda x: (x["ukuran"], x["sudut_baru"]), lambda x: (x["tutup_lawan"], x["ukuran"]),
                      lambda x: (x["sudut_baru"], x["ukuran"], -x["jarak_tengah"])):
            for x in sorted(semua, key=kunci, reverse=True)[:sepertiga + 1]:
                pilih[str(x["aksi"])] = x
        return list(pilih.values())[:batas]

    def bot_library(self, s, p, obs):
        def calon_langkah():
            return [dict(x, aksi=dict(x["aksi"])) for x in self.calon(s, p)] if s["giliran"] == p and not s["selesai"] else []

        return {"calon_langkah": calon_langkah}
