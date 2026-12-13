"""Panjat Pinang (gaya Can't Stop) bertema 17 Agustusan: lempar 4 dadu, pasangkan jadi dua jumlah, panjat tiang 2–12.

Maksimal 3 penanda sementara per giliran. Lanjut melempar untuk naik lebih tinggi, atau berhenti untuk mengamankan posisi. Kalau
lemparan tidak bisa dipakai sama sekali, semua kemajuan giliran itu jatuh. Penanda yang sampai di puncak dan diamankan = tiang
dikuasai (hadiahnya milikmu, bidak lawan di tiang itu turun). Kuasai 3 tiang untuk menang. Keacakan dadu lewat rng(state).
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, rng

TINGGI = {2: 3, 3: 5, 4: 7, 5: 9, 6: 11, 7: 13, 8: 11, 9: 9, 10: 7, 11: 5, 12: 3}
HADIAH = {2: "🚲", 3: "📺", 4: "🐐", 5: "🎁", 6: "🍗", 7: "🏆", 8: "⚽", 9: "🎒", 10: "🧺", 11: "🪁", 12: "🍫"}
KOLOM = list(range(2, 13))
MAKS_GILIRAN = 600


def pasangan(d) -> list[tuple[int, int]]:
    return [(d[0] + d[1], d[2] + d[3]), (d[0] + d[2], d[1] + d[3]), (d[0] + d[3], d[1] + d[2])]


class PanjatPinang(Game):
    id = "pinang"
    nama = "Panjat Pinang"
    ringkas = "Lempar 4 dadu, panjat tiang 2–12, dan berani berhenti sebelum jatuh! Kuasai 3 tiang. Gaya Can't Stop, 2–4 orang."
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 4
    bot = True
    timer = 20
    label_skor = "Tiang"
    hint_aksi = '{"lempar": true}, {"pilih": [a, b]} atau {"pilih": [a]}, lalu {"lanjut": true} / {"berhenti": true}'
    settings = [
        Setting("pendek", "Tiang pendek (game cepat)", "bool", False, ket="Tinggi tiap tiang −2 (minimal 1)."),
    ]
    aturan = """
- 11 tiang pinang bernomor **2–12** (tinggi 3, 5, 7, 9, 11, **13**, 11, 9, 7, 5, 3). Di puncak tiap tiang ada hadiah 17-an.
- Giliranmu: **lempar 4 dadu**, lalu pasangkan menjadi dua jumlah (misalnya 1-4-3-6 bisa 5+9, 4+10, atau 7+7). Pilih satu
  pasangan: tiap jumlah memajukan penanda **sementara** (bendera putih) satu langkah di tiang itu.
- Maksimal **3 penanda sementara** per giliran. Kalau dua jumlah bisa dipakai, keduanya wajib dipakai; kalau penanda tinggal satu
  dan dua tiang butuh penanda baru, pilih salah satu.
- Setelah memilih: **Lanjut** (lempar lagi) atau **Berhenti** (penanda sementara jadi posisi tetapmu).
- Kalau lemparan tidak bisa dipakai sama sekali, kamu **jatuh**: semua kemajuan giliran itu hilang.
- Berhenti dengan penanda di **puncak** = tiang itu **dikuasai**: tertutup untuk semua, bidak pemain lain di tiang itu turun.
- Yang pertama menguasai **3 tiang** menang. Pengaturan *Tiang pendek* menurunkan tinggi tiap tiang 2 (minimal 1).
"""
    format_aksi = """- Fase `lempar` (awal giliran): `{"lempar": true}`.
- Fase `pilih`: salah satu dari `pilihan_sah()`, misalnya `{"pilih": [5, 9]}`, `{"pilih": [7, 7]}`, atau `{"pilih": [6]}`.
- Fase `lanjut`: `{"lanjut": true}` (lempar lagi) atau `{"berhenti": true}`."""
    format_info = """```
{ "fase": "lempar" | "pilih" | "lanjut", "giliran": 0, "dadu": [1, 4, 3, 6] atau None,
  "tinggi": {"2": 3, ..., "12": 3}, "milik": {"7": 1, ...},           # tiang yang sudah dikuasai
  "posisi": [{"2": 0, ..., "12": 0}, ...],                              # posisi tetap tiap pemain
  "sementara": {"5": 4, "9": 2},                                         # penanda sementara pemain giliran
  "pilihan": [[5, 9], [7, 7]], "n_lempar": 2, "dikuasai": [0, 1] }
```"""
    lib_docs = [
        {"nama": "pilihan_sah", "jenis": "fungsi", "tanda": "pilihan_sah()", "ket": "Pilihan jumlah yang sah untuk lemparan sekarang, misalnya [[5, 9], [7, 7], [6]]."},
        {"nama": "penanda", "jenis": "fungsi", "tanda": "penanda()", "ket": "Penanda sementaramu: dict {tiang: tinggi}. Paling banyak 3."},
        {"nama": "langkah_giliran", "jenis": "fungsi", "tanda": "langkah_giliran()", "ket": "Jumlah langkah yang sudah kamu naiki giliran ini per tiang: dict {tiang: langkah}."},
        {"nama": "posisi", "jenis": "fungsi", "tanda": "posisi(t, p)", "ket": "Posisi tetap pemain p di tiang t (tanpa p = dirimu)."},
        {"nama": "tinggi", "jenis": "fungsi", "tanda": "tinggi(t)", "ket": "Tinggi tiang t."},
        {"nama": "milik", "jenis": "fungsi", "tanda": "milik(t)", "ket": "Nomor kursi yang menguasai tiang t, atau None."},
        {"nama": "peluang_jatuh", "jenis": "fungsi", "tanda": "peluang_jatuh()", "ket": "Peluang (0–1) lemparan berikutnya tidak bisa dipakai sama sekali, dengan penanda sekarang."},
    ]
    _PILIH = '''
def bobot(t):
    return [0, 0, 6, 5, 4, 3, 2, 1, 2, 3, 4, 5, 6][t]


def pilih_terbaik():
    terbaik, nilai_terbaik = None, -999
    pen = penanda()
    for pil in pilihan_sah():
        unik = []
        for t in pil:
            if t not in unik:
                unik.append(t)
        baru = len([t for t in unik if t not in pen])
        maju = len(pil)
        tengah = sum([7 - abs(7 - t) for t in pil])
        nilai = maju * 10 - baru * 6 + tengah
        if nilai > nilai_terbaik:
            terbaik, nilai_terbaik = pil, nilai
    return {"pilih": terbaik}
'''
    templates = [
        {"id": "aturan28", "nama": "Aturan 28", "ket": "Heuristik Rule of 28: hitung nilai langkah giliran ini (tiang pinggir lebih berharga), berhenti di ≥ 28.",
         "kode": _PILIH + '''
def aksi():
    f = info()["fase"]
    if f == "lempar":
        return {"lempar": True}
    if f == "pilih":
        return pilih_terbaik()
    skor = 0
    for t, n in langkah_giliran().items():
        skor += n * bobot(t) + 2 * bobot(t)
    for t, h in penanda().items():
        if h >= tinggi(t):
            return {"berhenti": True}
    if skor >= 28:
        return {"berhenti": True}
    return {"lanjut": True}
'''},
        {"id": "hati", "nama": "Hati-hati", "ket": "Berhenti setelah 2 lemparan sukses.", "kode": _PILIH + '''
def aksi():
    f = info()["fase"]
    if f == "lempar":
        return {"lempar": True}
    if f == "pilih":
        return pilih_terbaik()
    if info()["n_lempar"] >= 2:
        return {"berhenti": True}
    return {"lanjut": True}
'''},
        {"id": "nekat", "nama": "Nekat", "ket": "Terus melempar; berhenti hanya kalau penanda habis dan peluang jatuh > 40% (atau sampai puncak).",
         "kode": _PILIH + '''
def aksi():
    f = info()["fase"]
    if f == "lempar":
        return {"lempar": True}
    if f == "pilih":
        return pilih_terbaik()
    for t, h in penanda().items():
        if h >= tinggi(t):
            return {"berhenti": True}
    if len(penanda()) == 3 and peluang_jatuh() > 0.4:
        return {"berhenti": True}
    return {"lanjut": True}
'''},
    ]

    # ------------------------------------------------------------ mulai
    def init(self, cfg, names, seed):
        n = len(names)
        tinggi = {t: max(1, h - 2) if cfg["pendek"] else h for t, h in TINGGI.items()}
        return {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n,
                "tinggi": {str(t): h for t, h in tinggi.items()}, "posisi": [{str(t): 0 for t in KOLOM} for _ in range(n)],
                "milik": {}, "sementara": {}, "dadu": None, "pilihan": [], "fase": "lempar", "giliran": 0,
                "n_lempar": 0, "n_dadu": 0, "giliran_ke": 1, "log": [], "selesai": False, "pemenang": None}

    # ------------------------------------------------------------ inti
    def _cur(self, s, sem, t) -> int:
        return sem.get(str(t), s["posisi"][s["giliran"]][str(t)])

    def _maju(self, s, sem, t) -> bool:
        """Majukan penanda sementara di tiang t pada salinan ``sem``. False kalau tidak bisa."""
        k = str(t)
        if k in s["milik"]:
            return False
        cur = self._cur(s, sem, t)
        if cur >= s["tinggi"][k]:
            return False
        if k not in sem and len(sem) >= 3:
            return False
        sem[k] = cur + 1
        return True

    def _pilihan(self, s, dadu, sem=None) -> list[list[int]]:
        sem = s["sementara"] if sem is None else sem
        hasil: list[list[int]] = []
        for a, b in pasangan(dadu):
            uji = dict(sem)
            ok_a = self._maju(s, uji, a)
            ok_b = ok_a and self._maju(s, uji, b)
            if ok_a and ok_b:
                cal = [[min(a, b), max(a, b)]]
            else:
                cal = []
                for t in sorted({a, b}):
                    if self._maju(s, dict(sem), t):
                        cal.append([t])
            for c in cal:
                if c not in hasil:
                    hasil.append(c)
        return sorted(hasil, key=lambda c: (-len(c), c))

    def _peluang_jatuh(self, s) -> float:
        gagal = 0
        sem = s["sementara"]
        cache: dict[tuple[int, ...], bool] = {}
        for d0 in range(1, 7):
            for d1 in range(1, 7):
                for d2 in range(1, 7):
                    for d3 in range(1, 7):
                        key = tuple(sorted((d0, d1, d2, d3)))
                        if key not in cache:
                            cache[key] = not self._pilihan(s, list(key), sem)
                        gagal += cache[key]
        return gagal / 1296

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        return [] if s["selesai"] else [s["giliran"]]

    def _dikuasai(self, s) -> list[int]:
        out = [0] * s["n"]
        for p in s["milik"].values():
            out[p] += 1
        return out

    def _view(self, s):
        return {"fase": s["fase"], "giliran": s["giliran"], "dadu": list(s["dadu"]) if s["dadu"] else None,
                "tinggi": dict(s["tinggi"]), "milik": dict(s["milik"]), "posisi": [dict(x) for x in s["posisi"]],
                "sementara": dict(s["sementara"]), "pilihan": [list(c) for c in s["pilihan"]], "n_lempar": s["n_lempar"],
                "dikuasai": self._dikuasai(s), "hadiah": {str(t): h for t, h in HADIAH.items()}, "log": list(s["log"][-6:]),
                "pemenang": s["pemenang"], "kunci_giliran": f"{s['giliran_ke']}:{s['fase']}:{s['n_dadu']}"}

    def public(self, s):
        return self._view(s)

    def full_view(self, s):
        return self._view(s)

    def observe(self, s, p):
        return {**self._view(s), "saya": p, "nama_saya": s["names"][p]}

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Bukan giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        f = s["fase"]
        if f == "lempar":
            if a.get("lempar") is not True and a.get("lanjut") is not True:
                raise ActionError('Awal giliran: kirim {"lempar": true}.')
            return {"lempar": True}
        if f == "lanjut":
            if a.get("berhenti") is True:
                return {"berhenti": True}
            if a.get("lanjut") is True or a.get("lempar") is True:
                return {"lanjut": True}
            raise ActionError('Kirim {"lanjut": true} atau {"berhenti": true}.')
        pil = a.get("pilih")
        if not isinstance(pil, (list, tuple)) or not pil or not all(isinstance(x, int) and not isinstance(x, bool) for x in pil):
            raise ActionError('Kirim {"pilih": [a, b]} atau {"pilih": [a]} dari pilihan yang sah.')
        c = sorted(pil)
        if c not in s["pilihan"]:
            raise ActionError(f"Pilihan tidak sah. Yang sah: {s['pilihan']}.")
        return {"pilih": c}

    def default(self, s, p):
        f = s["fase"]
        if f == "lempar":
            return {"lempar": True}
        if f == "lanjut":
            return {"berhenti": True}
        return {"pilih": list(s["pilihan"][0])}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        p = s["giliran"]
        try:
            a = self.validate(s, p, actions.get(p))
        except ActionError:
            a = self.default(s, p)
        nm = s["names"][p]
        if "lempar" in a or "lanjut" in a:
            s["n_dadu"] += 1
            r = rng(s, "dadu", s["n_dadu"])
            s["dadu"] = [r.randint(1, 6) for _ in range(4)]
            s["pilihan"] = self._pilihan(s, s["dadu"])
            ev.append({"jenis": "pp_lempar", "p": nm, "dadu": list(s["dadu"])})
            if not s["pilihan"]:
                hilang = sorted(int(k) for k in s["sementara"])
                s["log"].append(f"{nm} jatuh! 🫠")
                ev.append({"jenis": "pp_jatuh", "p": nm, "tiang": hilang})
                self._giliran_berikut(s)
            else:
                s["fase"] = "pilih"
            return ev
        if "pilih" in a:
            for t in a["pilih"]:
                self._maju(s, s["sementara"], t)
            s["n_lempar"] += 1
            s["fase"], s["pilihan"] = "lanjut", []
            s["log"].append(f"{nm} memanjat {' + '.join(str(t) for t in a['pilih'])}")
            ev.append({"jenis": "pp_pilih", "p": nm, "pilih": list(a["pilih"])})
            return ev
        # berhenti
        klaim = []
        for k, h in s["sementara"].items():
            s["posisi"][p][k] = h
            if h >= s["tinggi"][k]:
                s["milik"][k] = p
                klaim.append(int(k))
                for q in range(s["n"]):
                    if q != p:
                        s["posisi"][q][k] = 0
        s["log"].append(f"{nm} berhenti" + (f" dan menguasai tiang {', '.join(map(str, sorted(klaim)))}" if klaim else ""))
        ev.append({"jenis": "pp_berhenti", "p": nm, "tiang": sorted(klaim)})
        if self._dikuasai(s)[p] >= 3:
            s["selesai"], s["pemenang"] = True, p
            ev.append({"jenis": "pp_menang", "p": nm})
            return ev
        self._giliran_berikut(s)
        return ev

    def _giliran_berikut(self, s):
        s["sementara"], s["dadu"], s["pilihan"], s["n_lempar"], s["fase"] = {}, s["dadu"], [], 0, "lempar"
        s["giliran"] = (s["giliran"] + 1) % s["n"]
        s["giliran_ke"] += 1
        if s["giliran_ke"] > MAKS_GILIRAN:
            s["selesai"] = True

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in self._dikuasai(s)]

    def tiebreak(self, s):
        return [sum(s["posisi"][p][k] / s["tinggi"][k] for k in s["tinggi"]) for p in range(s["n"])]

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        def _t(t):
            if isinstance(t, bool) or not isinstance(t, int) or not 2 <= t <= 12:
                raise ActionError("nomor tiang harus 2–12")
            return t

        def pilihan_sah():
            return [list(c) for c in s["pilihan"]] if s["giliran"] == p and s["fase"] == "pilih" else []

        def penanda():
            return {int(k): h for k, h in s["sementara"].items()} if s["giliran"] == p else {}

        def langkah_giliran():
            if s["giliran"] != p:
                return {}
            return {int(k): h - s["posisi"][p][k] for k, h in s["sementara"].items()}

        def posisi(t, q=None):
            q = p if q is None else q
            if isinstance(q, bool) or not isinstance(q, int) or not 0 <= q < s["n"]:
                raise ActionError(f"tidak ada kursi nomor {q}")
            return s["posisi"][q][str(_t(t))]

        def tinggi(t):
            return s["tinggi"][str(_t(t))]

        def milik(t):
            return s["milik"].get(str(_t(t)))

        def peluang_jatuh():
            return round(self._peluang_jatuh(s), 4) if s["giliran"] == p else 0.0

        return {"pilihan_sah": pilihan_sah, "penanda": penanda, "langkah_giliran": langkah_giliran, "posisi": posisi,
                "tinggi": tinggi, "milik": milik, "peluang_jatuh": peluang_jatuh}
