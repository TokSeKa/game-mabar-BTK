"""Congklak (dakon): permainan biji tradisional untuk 2 pemain.

Papan 16 lubang: 7 lubang kecil per pemain dan 1 lumbung (rumah) masing-masing, tiap lubang kecil berisi 7 biji. Ambil semua biji
dari satu lubang milikmu, sebar satu per satu ke arah lumbungmu, terus ke lubang lawan (lumbung lawan dilewati). Biji terakhir
di lumbung sendiri → main lagi; di lubang berisi → ambil semua dan lanjut menyebar (berantai); di lubang kosong milikmu →
tembak: biji itu plus isi lubang di seberangnya masuk lumbung; di lubang kosong milik lawan → giliran selesai.
Tanpa keacakan.
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int

N = 7                      # lubang kecil per pemain
UKURAN = 2 * N + 2         # 0..6 milik P0, 7 = lumbung P0, 8..14 milik P1, 15 = lumbung P1
BATAS_SEBAR = 10_000       # pengaman putaran berantai


def lumbung(p: int) -> int:
    return N if p == 0 else UKURAN - 1


def lubang_milik(p: int) -> range:
    return range(0, N) if p == 0 else range(N + 1, 2 * N + 1)


def seberang(i: int) -> int:
    return 2 * N - i


def simulasi(papan: list[int], p: int, i: int, berantai: bool, tembak: bool) -> tuple[list[int], bool, list[dict[str, Any]]]:
    """Jalankan satu langkah dari lubang i. Hasil: (papan baru, main_lagi, catatan). Catatan terakhir berisi "jejak":
    urutan indeks lubang yang dilewati (untuk animasi)."""
    b = list(papan)
    lawan_lumbung = lumbung(1 - p)
    biji, b[i] = b[i], 0
    pos = i
    gerak = 0
    jejak: list[int] = []
    catat: list[dict[str, Any]] = []
    while True:
        while biji > 0:
            pos = (pos + 1) % UKURAN
            if pos == lawan_lumbung:
                continue
            b[pos] += 1
            biji -= 1
            gerak += 1
            if len(jejak) < 400:
                jejak.append(pos)
        if pos == lumbung(p):
            catat.append({"akhir": "lumbung", "jejak": jejak})
            return b, True, catat
        if b[pos] > 1 and berantai and gerak < BATAS_SEBAR:
            catat.append({"akhir": "berantai", "lubang": pos, "biji": b[pos]})
            biji, b[pos] = b[pos], 0
            continue
        if b[pos] == 1 and pos in lubang_milik(p) and tembak and b[seberang(pos)] > 0:
            s = seberang(pos)
            ambil = b[s] + 1
            b[lumbung(p)] += ambil
            b[pos], b[s] = 0, 0
            catat.append({"akhir": "tembak", "lubang": pos, "biji": ambil, "jejak": jejak})
            return b, False, catat
        catat.append({"akhir": "mati", "lubang": pos, "jejak": jejak})
        return b, False, catat


class Congklak(Game):
    id = "congklak"
    nama = "Congklak"
    ringkas = "Permainan biji tradisional: sebar biji, main terus, tembak lubang lawan, kumpulkan biji terbanyak di lumbung. 2 orang."
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 2
    bot = True
    bot_langkah = 400_000             # template Sulit memakai minimax kedalaman 4
    timer = 30
    label_skor = "Biji"
    hint_aksi = '{"lubang": 0..6} (lubang kecil milikmu, dihitung dari kiri layarmu)'
    settings = [
        Setting("ronde", "Jumlah ronde", "int", 1, 1, 3, ket="Pemain pertama bergantian tiap ronde; biji semua ronde dijumlah."),
        Setting("biji", "Biji per lubang", "int", 7, 3, 10, grup="aturan"),
        Setting("berantai", "Main terus (berantai)", "bool", True, grup="aturan",
                ket="Biji terakhir jatuh di lubang berisi → ambil semua dan lanjut menyebar (aturan congklak). Mati = gaya mancala."),
        Setting("tembak", "Tembak", "bool", True, grup="aturan",
                ket="Biji terakhir di lubang kosong milikmu mengambil isi lubang seberang (kalau berisi)."),
    ]
    aturan = """
- Papan: **7 lubang kecil** untukmu (baris bawah layarmu) dan 7 untuk lawan, plus **lumbung** masing-masing di ujung. Tiap lubang
  kecil berisi **7 biji** (98 biji).
- Giliranmu: ambil semua biji dari satu lubang kecilmu yang berisi, lalu sebar satu per satu ke arah lumbungmu (berlawanan arah
  jarum jam di layar): lubangmu → **lumbungmu** → lubang lawan (baris atas, dari kanan ke kiri) → kembali ke lubangmu.
  **Lumbung lawan dilewati.**
- Biji terakhir jatuh di:
  - **lumbungmu** → giliran lagi;
  - **lubang berisi** (punya siapa pun) → ambil semua biji di situ dan lanjut menyebar (**main terus**);
  - **lubang kosong milikmu** → **tembak**: biji itu dan semua biji di lubang seberang masuk lumbungmu (kalau lubang seberang
    kosong, giliran selesai dan bijinya tetap di situ);
  - **lubang kosong milik lawan** → giliran selesai.
- Ronde selesai kalau pemain yang mendapat giliran tidak punya biji di sisinya; sisa biji lawan masuk lumbung lawan. Bawaan
  1 ronde (bisa 2–3, pemain pertama bergantian). Biji terbanyak menang; seri = peringkat sama.
"""
    format_aksi = """`{"lubang": 0..6}`: nomor lubang kecil milikmu dari kiri ke kanan (urutan sebar). Pilihan sah ada di `langkah_sah()`."""
    format_info = """```
{ "papan": [7, 7, 7, 7, 7, 7, 7, 0, 7, 7, 7, 7, 7, 7, 7, 0],   # 0..6 P0, 7 lumbung P0, 8..14 P1, 15 lumbung P1
  "giliran": 0, "lumbung": [0, 0], "ronde": 1, "ronde_maks": 1, "total": [0, 0], "terakhir": {...} }
```
Lubang P1 nomor k ada di indeks 8 + k; seberang indeks i adalah 14 − i."""
    lib_docs = [
        {"nama": "langkah_sah", "jenis": "fungsi", "tanda": "langkah_sah()", "ket": "Nomor lubang kecil milikmu (0–6) yang berisi."},
        {"nama": "simulasi", "jenis": "fungsi", "tanda": "simulasi(k)",
         "ket": 'Hasil kalau kamu main dari lubang k, tanpa menjalankannya: {"papan": [...16...], "giliran_lagi": bool, "dapat": biji_masuk_lumbungmu}.'},
        {"nama": "simulasi_papan", "jenis": "fungsi", "tanda": "simulasi_papan(papan, kursi, k)",
         "ket": "Seperti simulasi, tapi dari papan mana pun dan untuk kursi mana pun (dipakai untuk minimax)."},
        {"nama": "langkah_dari", "jenis": "fungsi", "tanda": "langkah_dari(papan, kursi)", "ket": "Lubang yang bisa dimainkan kursi itu di papan tersebut."},
        {"nama": "isi", "jenis": "fungsi", "tanda": "isi(k, p)", "ket": "Isi lubang kecil k milik pemain p (tanpa p = milikmu)."},
    ]
    _MINIMAX = '''
def nilai(papan):
    saya_l = 7 if saya() == 0 else 15
    lawan_l = 15 if saya() == 0 else 7
    return papan[saya_l] - papan[lawan_l]


def cari(papan, kursi, dalam, alfa, beta):
    gerak = langkah_dari(papan, kursi)
    if dalam == 0 or not gerak:
        return nilai(papan)
    if kursi == saya():
        terbaik = -9999
        for k in gerak:
            h = simulasi_papan(papan, kursi, k)
            lanjut = kursi if h["giliran_lagi"] else 1 - kursi
            n = cari(h["papan"], lanjut, dalam - 1, alfa, beta)
            terbaik = max(terbaik, n)
            alfa = max(alfa, n)
            if alfa >= beta:
                break
        return terbaik
    terburuk = 9999
    for k in gerak:
        h = simulasi_papan(papan, kursi, k)
        lanjut = kursi if h["giliran_lagi"] else 1 - kursi
        n = cari(h["papan"], lanjut, dalam - 1, alfa, beta)
        terburuk = min(terburuk, n)
        beta = min(beta, n)
        if alfa >= beta:
            break
    return terburuk


def pilih(dalam):
    terbaik, nilai_terbaik = None, -99999
    papan = info()["papan"]
    for k in langkah_sah():
        h = simulasi(k)
        lanjut = saya() if h["giliran_lagi"] else 1 - saya()
        n = cari(h["papan"], lanjut, dalam - 1, -99999, 99999)
        if n > nilai_terbaik:
            terbaik, nilai_terbaik = k, n
    return {"lubang": terbaik}
'''
    templates = [
        {"id": "mudah", "nama": "Mudah", "ket": "Rakus: pilih lubang yang langsung memberi biji terbanyak (giliran lagi dihitung bonus).",
         "kode": '''
def aksi():
    terbaik, nilai = None, -999
    for k in langkah_sah():
        h = simulasi(k)
        n = h["dapat"] + (3 if h["giliran_lagi"] else 0)
        if n > nilai:
            terbaik, nilai = k, n
    return {"lubang": terbaik}
'''},
        {"id": "sedang", "nama": "Sedang", "ket": "Minimax kedalaman 2: memperhitungkan balasan terbaik lawan.",
         "kode": _MINIMAX + '''
def aksi():
    return pilih(2)
'''},
        {"id": "sulit", "nama": "Sulit", "ket": "Minimax kedalaman 4 dengan pemangkasan alfa-beta.",
         "kode": _MINIMAX + '''
def aksi():
    return pilih(4)
'''},
    ]

    # ------------------------------------------------------------ mulai
    def _papan_baru(self, cfg) -> list[int]:
        papan = [cfg["biji"]] * UKURAN
        papan[lumbung(0)] = papan[lumbung(1)] = 0
        return papan

    def init(self, cfg, names, seed):
        return {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": 2, "papan": self._papan_baru(cfg), "giliran": 0,
                "ronde": 1, "total": [0, 0], "riwayat": [], "terakhir": None, "langkah": 0, "log": [], "selesai": False}

    def _sah(self, s, p) -> list[int]:
        return [k for k, i in enumerate(lubang_milik(p)) if s["papan"][i] > 0]

    def _idx(self, p: int, k: int) -> int:
        return list(lubang_milik(p))[k]

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        return [] if s["selesai"] else [s["giliran"]]

    def _view(self, s):
        return {"papan": list(s["papan"]), "giliran": s["giliran"], "lumbung": [s["papan"][lumbung(0)], s["papan"][lumbung(1)]],
                "ronde": s["ronde"], "ronde_maks": s["cfg"]["ronde"], "total": list(s["total"]),
                "riwayat": [dict(r) for r in s["riwayat"]], "terakhir": dict(s["terakhir"]) if s["terakhir"] else None,
                "log": list(s["log"][-6:]), "selesai": s["selesai"], "kunci_giliran": f"{s['langkah']}:{s['giliran']}"}

    def public(self, s):
        return self._view(s)

    def full_view(self, s):
        return self._view(s)

    def observe(self, s, p):
        return {**self._view(s), "saya": p, "nama_saya": s["names"][p], "sah": self._sah(s, p) if s["giliran"] == p else []}

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Bukan giliranmu.")
        if isinstance(a, dict):
            a = a.get("lubang")
        k = as_int(a, "lubang")
        if k not in self._sah(s, p):
            raise ActionError("Pilih lubang kecil milikmu yang berisi (0–6).")
        return {"lubang": k}

    def default(self, s, p):
        sah = self._sah(s, p)
        best = max(sah, key=lambda k: (self._coba(s["papan"], p, k, s["cfg"])["dapat"], k))
        return {"lubang": best}

    def _coba(self, papan, p, k, cfg) -> dict[str, Any]:
        b, lagi, _ = simulasi(papan, p, self._idx(p, k), cfg["berantai"], cfg["tembak"])
        return {"papan": b, "giliran_lagi": lagi, "dapat": b[lumbung(p)] - papan[lumbung(p)]}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        p = s["giliran"]
        try:
            a = self.validate(s, p, actions.get(p))
        except ActionError:
            a = self.default(s, p)
        cfg, nm = s["cfg"], s["names"][p]
        sebelum = s["papan"][lumbung(p)]
        b, lagi, catat = simulasi(s["papan"], p, self._idx(p, a["lubang"]), cfg["berantai"], cfg["tembak"])
        s["papan"] = b
        s["langkah"] += 1
        dapat = b[lumbung(p)] - sebelum
        akhir = catat[-1]
        jejak = [x for c in catat for x in c.get("jejak", [])][:400]
        s["terakhir"] = {"p": p, "lubang": a["lubang"], "dari": self._idx(p, a["lubang"]), "akhir": akhir["akhir"], "dapat": dapat,
                         "berantai": sum(1 for c in catat if c["akhir"] == "berantai"), "jejak": jejak, "langkah": s["langkah"]}
        teks = {"lumbung": "berakhir di lumbung, giliran lagi", "tembak": f"menembak {akhir.get('biji', 0)} biji",
                "mati": "berhenti di lubang kosong"}[akhir["akhir"]]
        s["log"].append(f"{nm}: lubang {a['lubang'] + 1}, +{dapat} ({teks})")
        ev.append({"jenis": "ck_main", "p": nm, "lubang": a["lubang"] + 1, "dapat": dapat, "akhir": akhir["akhir"],
                   "berantai": s["terakhir"]["berantai"]})
        nxt = p if lagi else 1 - p
        if not self._sah(s, nxt):
            # pemain berikutnya tidak punya biji: sisa biji di lubang tiap pemain masuk lumbungnya
            for q in (0, 1):
                for i in lubang_milik(q):
                    s["papan"][lumbung(q)] += s["papan"][i]
                    s["papan"][i] = 0
            hasil = [s["papan"][lumbung(0)], s["papan"][lumbung(1)]]
            s["total"] = [s["total"][q] + hasil[q] for q in (0, 1)]
            s["riwayat"].append({"ronde": s["ronde"], "lumbung": hasil})
            ev.append({"jenis": "ck_ronde", "ronde": s["ronde"], "lumbung": hasil})
            if s["ronde"] >= cfg["ronde"]:
                s["selesai"] = True
                ev.append({"jenis": "ck_selesai", "lumbung": list(s["total"])})
            else:
                s["ronde"] += 1
                s["papan"] = self._papan_baru(cfg)
                s["giliran"] = (s["ronde"] - 1) % 2
                s["terakhir"] = None
            return ev
        s["giliran"] = nxt
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["total"]]

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        cfg = s["cfg"]

        def _papan(papan):
            if not isinstance(papan, (list, tuple)) or len(papan) != UKURAN:
                raise ActionError("papan harus daftar 16 angka")
            return [as_int(x, "isi lubang") for x in papan]

        def _kursi(q):
            q = as_int(q, "kursi")
            if q not in (0, 1):
                raise ActionError("kursi 0 atau 1")
            return q

        def langkah_sah():
            return self._sah(s, p) if s["giliran"] == p else []

        def simulasi_papan(papan, q, k):
            papan, q, k = _papan(papan), _kursi(q), as_int(k, "lubang")
            if not 0 <= k < N or papan[self._idx(q, k)] == 0:
                raise ActionError(f"lubang {k} kosong atau tidak ada")
            return self._coba(papan, q, k, cfg)

        def simulasi(k):
            return simulasi_papan(s["papan"], p, k)

        def langkah_dari(papan, q):
            papan, q = _papan(papan), _kursi(q)
            return [k for k, i in enumerate(lubang_milik(q)) if papan[i] > 0]

        def isi(k, q=None):
            q = p if q is None else _kursi(q)
            k = as_int(k, "lubang")
            if not 0 <= k < N:
                raise ActionError("lubang 0–6")
            return s["papan"][self._idx(q, k)]

        return {"langkah_sah": langkah_sah, "simulasi": simulasi, "simulasi_papan": simulasi_papan, "langkah_dari": langkah_dari,
                "isi": isi}
