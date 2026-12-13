"""Adu Pagar (ala Quoridor): bawa bidakmu ke sisi seberang. Tiap giliran melangkah ATAU memasang pagar untuk
menghambat lawan, asal setiap pemain masih punya jalan ke tujuannya."""
from __future__ import annotations

from collections import deque
from typing import Any

from .base import ActionError, Game, Setting, as_int

N = 9
# kursi: posisi awal & tujuan (sisi seberang)
AWAL_2 = [((8, 4), "atas"), ((0, 4), "bawah")]
AWAL_4 = [((8, 4), "atas"), ((4, 0), "kanan"), ((0, 4), "bawah"), ((4, 8), "kiri")]
TEMBOK = {2: 10, 3: 7, 4: 5}


def sampai(tujuan: str, r: int, c: int) -> bool:
    return {"atas": r == 0, "bawah": r == N - 1, "kiri": c == 0, "kanan": c == N - 1}[tujuan]


class AduPagar(Game):
    id = "pagar"
    nama = "Adu Pagar"
    ringkas = ("Balapan ke sisi seberang papan 9×9. Tiap giliran: melangkah, atau pasang pagar untuk memutar jalan lawan. "
               "Pagar tidak boleh menutup jalan siapa pun sepenuhnya.")
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 4
    bot = True
    timer = 45
    label_skor = "Menang"
    settings = [
        Setting("tembok", "Pagar tiap pemain", "int", 0, 0, 20, ket="0 = otomatis: 10 (2 pemain), 7 (3 pemain), 5 (4 pemain)."),
    ]
    aturan = """
**Tujuan:** jadi yang pertama membawa bidak ke sisi seberang papan.

Tiap giliran pilih satu:
- **Melangkah** 1 kotak (atas/bawah/kiri/kanan) asal tidak terhalang pagar. Kalau bidak lawan menghalangi, **lompati**;
  kalau di belakangnya ada pagar atau tepi papan, boleh melangkah serong ke samping bidak itu.
- **Memasang pagar** sepanjang 2 kotak (mendatar atau tegak). Pagar tidak boleh bertumpuk atau bersilangan, dan **setiap
  pemain harus tetap punya jalan** ke tujuannya.
"""
    format_aksi = """`{"jalan": [baris, kolom]}` atau `{"pagar": [baris, kolom, "h" | "v"]}` (titik kiri-atas pagar, 0–7)."""
    format_info = """```
{ "N": 9, "giliran": "Ani", "pos": {"Ani": [8, 4], "Budi": [0, 4]}, "tujuan": {"Ani": "atas", "Budi": "bawah"},
  "sisa": {"Ani": 10, "Budi": 9},                 # pagar yang masih bisa dipasang
  "pagar": [[3, 4, "h"], ...], "jarak": {"Ani": 8, "Budi": 7},   # langkah terpendek ke tujuan
  "langkah_sah": [[7, 4], [8, 3], [8, 5]] }        # hanya saat giliranmu
```"""
    lib_docs = [
        {"nama": "langkah_terbaik", "jenis": "fungsi", "tanda": "langkah_terbaik()", "ket": "Aksi melangkah yang paling memperpendek jalanmu: {\"jalan\": [b, k]}."},
        {"nama": "pagar_terbaik", "jenis": "fungsi", "tanda": "pagar_terbaik()",
         "ket": 'Pagar yang paling memperlambat lawan terdekat ke tujuan: {"aksi": {"pagar": [...]}, "tambah_lawan": 3, "tambah_saya": 0}, '
                'atau None kalau pagarmu habis / tidak ada yang berguna.'},
        {"nama": "jarak_saya", "jenis": "fungsi", "tanda": "jarak_saya()", "ket": "Langkah terpendekmu ke tujuan."},
        {"nama": "jarak_lawan", "jenis": "fungsi", "tanda": "jarak_lawan()", "ket": "Langkah terpendek lawan yang paling dekat ke tujuannya."},
    ]
    templates = [
        {"id": "pelari", "nama": "Pelari", "ket": "Tidak pernah memasang pagar: selalu melangkah lewat jalan terpendek.",
         "kode": '''
def aksi():
    return langkah_terbaik()
'''},
        {"id": "hadang", "nama": "Penghadang", "ket": "Kalau lawan lebih dekat ke tujuan, pasang pagar yang paling memutar jalannya.",
         "kode": '''
def aksi():
    pg = pagar_terbaik()
    if pg is not None and jarak_lawan() <= jarak_saya() and pg["tambah_lawan"] >= 1:
        return pg["aksi"]
    return langkah_terbaik()
'''},
        {"id": "seimbang", "nama": "Seimbang", "ket": "Pasang pagar hanya kalau untungnya jelas (lawan +2 langkah lebih banyak dari kita) atau lawan hampir sampai.",
         "kode": '''
def aksi():
    pg = pagar_terbaik()
    if pg is not None:
        untung = pg["tambah_lawan"] - pg["tambah_saya"]
        if untung >= 2 or (jarak_lawan() <= 2 and untung >= 1):
            return pg["aksi"]
    return langkah_terbaik()
'''},
    ]

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        awal = AWAL_2 if n == 2 else AWAL_4[:n]
        jatah = int(cfg["tembok"]) or TEMBOK[n]
        return {"seed": seed, "names": list(names), "cfg": cfg, "pos": [list(a[0]) for a in awal],
                "tujuan": [a[1] for a in awal], "sisa": [jatah] * n, "pagar": [], "giliran": 0, "langkah": 0,
                "pemenang": None, "terakhir": None, "selesai": False}

    # ------------------------------------------------------------ geometri
    @staticmethod
    def _terhalang(pagar: list[list], a: tuple[int, int], b: tuple[int, int]) -> bool:
        (r1, c1), (r2, c2) = a, b
        for r, c, o in pagar:
            if o == "h" and c1 == c2 and min(r1, r2) == r and abs(r1 - r2) == 1 and c1 in (c, c + 1):
                return True
            if o == "v" and r1 == r2 and min(c1, c2) == c and abs(c1 - c2) == 1 and r1 in (r, r + 1):
                return True
        return False

    def _tetangga(self, pagar, r, c):
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            rr, cc = r + dr, c + dc
            if 0 <= rr < N and 0 <= cc < N and not self._terhalang(pagar, (r, c), (rr, cc)):
                yield rr, cc

    def jarak(self, pagar, r, c, tujuan) -> int | None:
        """Langkah terpendek ke tujuan (bidak lain diabaikan); None = tidak ada jalan."""
        lihat = {(r, c)}
        q = deque([(r, c, 0)])
        while q:
            x, y, d = q.popleft()
            if sampai(tujuan, x, y):
                return d
            for nb in self._tetangga(pagar, x, y):
                if nb not in lihat:
                    lihat.add(nb)
                    q.append((*nb, d + 1))
        return None

    def langkah_sah(self, s, p) -> list[list[int]]:
        r, c = s["pos"][p]
        lain = {tuple(x) for q, x in enumerate(s["pos"]) if q != p}
        out = []
        for rr, cc in self._tetangga(s["pagar"], r, c):
            if (rr, cc) not in lain:
                out.append([rr, cc])
                continue
            dr, dc = rr - r, cc - c                       # lompat lurus, atau serong kalau terhalang
            jr, jc = rr + dr, cc + dc
            if 0 <= jr < N and 0 <= jc < N and not self._terhalang(s["pagar"], (rr, cc), (jr, jc)):
                if (jr, jc) not in lain:
                    out.append([jr, jc])
                continue
            for sr, sc in ((dc, dr), (-dc, -dr)):
                xr, xc = rr + sr, cc + sc
                if 0 <= xr < N and 0 <= xc < N and (xr, xc) not in lain and not self._terhalang(s["pagar"], (rr, cc), (xr, xc)):
                    out.append([xr, xc])
        return out

    def _bentrok(self, pagar, r, c, o) -> bool:
        for pr, pc, po in pagar:
            if (pr, pc) == (r, c):
                return True                                   # tumpuk atau bersilang di titik yang sama
            if po == o == "h" and pr == r and abs(pc - c) == 1:
                return True
            if po == o == "v" and pc == c and abs(pr - r) == 1:
                return True
        return False

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        return [] if s["selesai"] else [s["giliran"]]

    def over(self, s):
        return s["selesai"]

    def _jarak_semua(self, s) -> list[int]:
        return [self.jarak(s["pagar"], *s["pos"][p], s["tujuan"][p]) or 0 for p in range(len(s["names"]))]

    def scores(self, s):
        return [1.0 if s["pemenang"] == p else 0.0 for p in range(len(s["names"]))]

    def tiebreak(self, s):
        return [-float(d) for d in self._jarak_semua(s)]

    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        jarak = self._jarak_semua(s)
        return {
            "N": N, "langkah": s["langkah"], "giliran": None if s["selesai"] else n[s["giliran"]],
            "pos": {n[p]: x for p, x in enumerate(s["pos"])}, "tujuan": {n[p]: t for p, t in enumerate(s["tujuan"])},
            "sisa": {n[p]: x for p, x in enumerate(s["sisa"])}, "pagar": s["pagar"],
            "jarak": {n[p]: d for p, d in enumerate(jarak)}, "terakhir": s["terakhir"],
            "pemenang": n[s["pemenang"]] if s["pemenang"] is not None else None,
        }

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p]})
        if not s["selesai"] and s["giliran"] == p:
            v["langkah_sah"] = self.langkah_sah(s, p)
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if s["selesai"] or p != s["giliran"]:
            raise ActionError("Belum giliranmu.")
        if isinstance(a, dict) and "jalan" in a:
            t = a["jalan"]
            if not isinstance(t, (list, tuple)) or len(t) != 2:
                raise ActionError("Format langkah: {\"jalan\": [baris, kolom]}.")
            rc = [as_int(t[0], "baris"), as_int(t[1], "kolom")]
            if rc not in self.langkah_sah(s, p):
                raise ActionError("Tidak bisa melangkah ke sana.")
            return {"jalan": rc}
        if isinstance(a, dict) and "pagar" in a:
            t = a["pagar"]
            if not isinstance(t, (list, tuple)) or len(t) != 3 or t[2] not in ("h", "v"):
                raise ActionError("Format pagar: {\"pagar\": [baris, kolom, \"h\" atau \"v\"]}.")
            r, c, o = as_int(t[0], "baris"), as_int(t[1], "kolom"), t[2]
            if not (0 <= r < N - 1 and 0 <= c < N - 1):
                raise ActionError("Pagar harus di dalam papan.")
            if s["sisa"][p] <= 0:
                raise ActionError("Pagarmu sudah habis.")
            if self._bentrok(s["pagar"], r, c, o):
                raise ActionError("Pagar tidak boleh bertumpuk atau bersilangan.")
            uji = s["pagar"] + [[r, c, o]]
            for q in range(len(s["names"])):
                if self.jarak(uji, *s["pos"][q], s["tujuan"][q]) is None:
                    raise ActionError(f"Pagar itu menutup jalan {s['names'][q]} sepenuhnya.")
            return {"pagar": [r, c, o]}
        if isinstance(a, dict) and a.get("lewat") and not self.langkah_sah(s, p):
            return {"lewat": True}
        raise ActionError("Pilih melangkah atau memasang pagar.")

    def default(self, s, p):
        opsi = self.langkah_sah(s, p)
        if not opsi:
            return {"lewat": True}
        def nilai(rc):
            d = self.jarak(s["pagar"], rc[0], rc[1], s["tujuan"][p])
            return (99 if d is None else d, rc)
        best = min(opsi, key=nilai)
        return {"jalan": best}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        p = s["giliran"]
        a = actions[p]
        if "jalan" in a:
            s["pos"][p] = list(a["jalan"])
            s["terakhir"] = {"pemain": n[p], "jalan": a["jalan"]}
            ev.append({"jenis": "pg_jalan", "pemain": n[p], "ke": a["jalan"]})
            if sampai(s["tujuan"][p], *s["pos"][p]):
                s["pemenang"], s["selesai"] = p, True
                ev.append({"jenis": "pg_menang", "pemain": n[p]})
        elif "lewat" in a:
            ev.append({"jenis": "pg_lewat", "pemain": n[p]})
        elif "pagar" in a:
            s["pagar"].append(list(a["pagar"]))
            s["sisa"][p] -= 1
            s["terakhir"] = {"pemain": n[p], "pagar": a["pagar"]}
            ev.append({"jenis": "pg_pagar", "pemain": n[p], "pagar": a["pagar"]})
        s["langkah"] += 1
        if s["langkah"] >= 400 and not s["selesai"]:
            s["selesai"] = True
            ev.append({"jenis": "pg_batas", "langkah": s["langkah"]})
        if not s["selesai"]:
            s["giliran"] = (p + 1) % len(n)
        return ev

    # ------------------------------------------------------------ bot
    @staticmethod
    def _jarak_cepat(pagar, r, c, tujuan) -> int | None:
        tutup = set()
        for pr, pc, o in pagar:
            if o == "h":
                for cc in (pc, pc + 1):
                    tutup.add(((pr, cc), (pr + 1, cc)))
            else:
                for rr in (pr, pr + 1):
                    tutup.add(((rr, pc), (rr, pc + 1)))
        lihat = {(r, c)}
        q = deque([(r, c, 0)])
        while q:
            x, y, d = q.popleft()
            if sampai(tujuan, x, y):
                return d
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < N and 0 <= ny < N) or (nx, ny) in lihat:
                    continue
                a, b = ((x, y), (nx, ny)) if (x, y) < (nx, ny) else ((nx, ny), (x, y))
                if (a, b) in tutup:
                    continue
                lihat.add((nx, ny))
                q.append((nx, ny, d + 1))
        return None

    def pagar_terbaik(self, s, p) -> dict[str, Any] | None:
        if s["sisa"][p] <= 0:
            return None
        n = len(s["names"])
        jarak = [self._jarak_cepat(s["pagar"], *s["pos"][q], s["tujuan"][q]) for q in range(n)]
        lawan = [q for q in range(n) if q != p]
        sasaran = min(lawan, key=lambda q: (jarak[q] if jarak[q] is not None else 99, q))
        r0, c0 = s["pos"][sasaran]
        calon = {(r, c, o) for r in range(max(0, r0 - 3), min(N - 1, r0 + 3)) for c in range(max(0, c0 - 3), min(N - 1, c0 + 3)) for o in "hv"}
        terbaik = None
        for r, c, o in sorted(calon):
            if self._bentrok(s["pagar"], r, c, o):
                continue
            uji = s["pagar"] + [[r, c, o]]
            baru = [self._jarak_cepat(uji, *s["pos"][q], s["tujuan"][q]) for q in range(n)]
            if any(x is None for x in baru):
                continue
            tambah_lawan = baru[sasaran] - jarak[sasaran]
            tambah_saya = baru[p] - jarak[p]
            kunci = (tambah_lawan - tambah_saya, tambah_lawan, -r, -c)
            if tambah_lawan > 0 and (terbaik is None or kunci > terbaik[0]):
                terbaik = (kunci, {"aksi": {"pagar": [r, c, o]}, "tambah_lawan": tambah_lawan, "tambah_saya": tambah_saya})
        return terbaik[1] if terbaik else None

    def bot_library(self, s, p, obs):
        def langkah_terbaik():
            return self.default(s, p)

        def pagar_terbaik():
            return self.pagar_terbaik(s, p) if s["giliran"] == p else None

        def jarak_saya():
            return self._jarak_cepat(s["pagar"], *s["pos"][p], s["tujuan"][p])

        def jarak_lawan():
            return min(self._jarak_cepat(s["pagar"], *s["pos"][q], s["tujuan"][q]) or 0 for q in range(len(s["names"])) if q != p)

        return {"langkah_terbaik": langkah_terbaik, "pagar_terbaik": pagar_terbaik, "jarak_saya": jarak_saya, "jarak_lawan": jarak_lawan}
