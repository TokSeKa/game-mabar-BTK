"""Ubin Keraton (gaya Azul) dengan lima motif batik: ambil ubin dari pabrik, susun di baris pola, pasang ke dinding istana.

Dinding pola tetap: warna di baris r, kolom c = (c − r) mod 5. Ambil semua ubin satu warna dari satu pabrik (sisanya ke tengah)
atau dari tengah (yang pertama mendapat token pembuka, −1 di lantai). Akhir ronde: baris pola yang penuh memasang satu ubin ke
dinding dan memberi poin sambungan; lantai memberi minus. Game berakhir setelah ronde di mana ada yang melengkapi satu baris
dinding; bonus baris +2, kolom +7, satu motif lengkap +10. Pengocokan kantong lewat rng(state).
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, as_int, rng

MOTIF = ["kawung", "parang", "truntum", "mega", "sidomukti"]
NAMA_MOTIF = {"kawung": "Kawung", "parang": "Parang", "truntum": "Truntum", "mega": "Mega Mendung", "sidomukti": "Sidomukti"}
PABRIK = {2: 5, 3: 7, 4: 9}
LANTAI = [-1, -1, -2, -2, -2, -3, -3]
RONDE_MAKS = 30


def kolom(r: int, w: int) -> int:
    return (w + r) % 5


def poin_pasang(dinding, r: int, c: int) -> int:
    """Poin memasang ubin di (r, c) pada dinding (sebelum dipasang): sambungan mendatar + menurun."""
    h = 1
    x = c - 1
    while x >= 0 and dinding[r][x]:
        h, x = h + 1, x - 1
    x = c + 1
    while x < 5 and dinding[r][x]:
        h, x = h + 1, x + 1
    v = 1
    y = r - 1
    while y >= 0 and dinding[y][c]:
        v, y = v + 1, y - 1
    y = r + 1
    while y < 5 and dinding[y][c]:
        v, y = v + 1, y + 1
    if h > 1 and v > 1:
        return h + v
    return max(h, v)


def bonus_akhir(dinding) -> tuple[int, int, int, int]:
    baris = sum(1 for r in range(5) if all(dinding[r]))
    kol = sum(1 for c in range(5) if all(dinding[r][c] for r in range(5)))
    warna = sum(1 for w in range(5) if all(dinding[r][kolom(r, w)] for r in range(5)))
    return baris, kol, warna, baris * 2 + kol * 7 + warna * 10


class UbinKeraton(Game):
    id = "ubin"
    nama = "Ubin Keraton"
    ringkas = "Susun ubin motif batik di dinding istana: ambil dari pabrik, isi baris pola, hindari lantai. Gaya Azul, 2–4 orang."
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 4
    bot = True
    timer = 45
    label_skor = "Poin"
    hint_aksi = '{"dari": nomor_pabrik | "tengah", "warna": 0..4, "ke": 0..4 | "lantai"}'
    aturan = """
- 100 ubin dengan 5 motif batik (**Kawung, Parang, Truntum, Mega Mendung, Sidomukti**), 20 tiap motif. Tiap ronde pabrik
  (2 pemain 5, 3 pemain 7, 4 pemain 9) diisi 4 ubin acak dari kantong.
- Giliranmu: ambil **semua ubin satu motif** dari satu pabrik (sisanya pindah ke **tengah**) atau dari tengah. Yang pertama
  mengambil dari tengah juga mendapat **token pembuka** (−1 di lantai, tapi membuka ronde berikutnya).
- Taruh ubin itu di salah satu dari 5 **baris pola** (baris ke-*n* muat *n* ubin). Satu baris hanya boleh satu motif, dan motif
  itu belum boleh ada di baris dinding yang sama. Kelebihan ubin jatuh ke **lantai**. Boleh juga langsung ke lantai.
- **Akhir ronde** (pabrik & tengah kosong): tiap baris pola yang penuh memasang 1 ubin ke dinding (posisinya tetap: motif
  bergeser satu kolom tiap baris). Poin = panjang sambungan mendatar + menurun (1 kalau berdiri sendiri). Lantai: −1, −1, −2,
  −2, −2, −3, −3 (skor tidak bisa di bawah 0).
- Game berakhir setelah ronde di mana ada yang **melengkapi satu baris dinding**. Bonus: baris lengkap +2, kolom lengkap +7,
  satu motif lengkap (5 ubin) +10. Seri: lebih banyak baris dinding lengkap.
"""
    format_aksi = """`{"dari": 0..jumlah_pabrik-1 atau "tengah", "warna": 0..4, "ke": 0..4 atau "lantai"}`.
Semua langkah sah ada di `langkah_sah()` (dengan perkiraan poin dan ubin yang jatuh ke lantai)."""
    format_info = """```
{ "ronde": 2, "giliran": 0, "pabrik": [[0, 0, 3, 4], [], ...], "tengah": [1, 1, 2], "token_di_tengah": true,
  "kantong": 52, "kotak": 8,
  "papan": [ {"pola": [[warna atau None, jumlah] ×5], "dinding": [[bool ×5] ×5], "lantai": [2, "token"], "skor": 14}, ... ],
  "motif": ["kawung", "parang", "truntum", "mega", "sidomukti"] }
```
Warna dinding di baris r, kolom c = (c − r) mod 5."""
    lib_docs = [
        {"nama": "langkah_sah", "jenis": "fungsi", "tanda": "langkah_sah()",
         "ket": 'Semua langkah sah: [{"aksi": {...}, "ambil": 3, "ke_lantai": 1, "penuh": True, "poin": 2, "kolom": 4}, ...]. '
                '"poin" = perkiraan poin pasang kalau baris itu penuh di akhir ronde.'},
        {"nama": "papan", "jenis": "fungsi", "tanda": "papan(p)", "ket": "Papan pemain p (tanpa argumen = papanmu): pola, dinding, lantai, skor."},
        {"nama": "isi_kolom", "jenis": "fungsi", "tanda": "isi_kolom(c)", "ket": "Jumlah ubin di kolom c dinding milikmu."},
    ]
    templates = [
        {"id": "rapi", "nama": "Rapi", "ket": "Sesedikit mungkin ubin jatuh ke lantai, utamakan baris yang jadi penuh dan poin besar.",
         "kode": '''
def aksi():
    terbaik = None
    for l in langkah_sah():
        kunci = (l["ke_lantai"], 0 if l["penuh"] else 1, -l["poin"], -l["ambil"])
        if terbaik is None or kunci < terbaik[0]:
            terbaik = (kunci, l)
    return terbaik[1]["aksi"]
'''},
        {"id": "rakus", "nama": "Rakus", "ket": "Ambil ubin sebanyak mungkin, baru pikirkan lantai.",
         "kode": '''
def aksi():
    terbaik = None
    for l in langkah_sah():
        kunci = (-l["ambil"] + l["ke_lantai"], l["ke_lantai"])
        if terbaik is None or kunci < terbaik[0]:
            terbaik = (kunci, l)
    return terbaik[1]["aksi"]
'''},
        {"id": "kolom", "nama": "Kolom", "ket": "Kejar bonus kolom: pilih baris yang mengisi kolom dinding yang sudah paling ramai.",
         "kode": '''
def aksi():
    terbaik = None
    for l in langkah_sah():
        ramai = isi_kolom(l["kolom"]) if l["kolom"] is not None else -1
        kunci = (l["ke_lantai"] > 1, -ramai, l["ke_lantai"], -l["ambil"])
        if terbaik is None or kunci < terbaik[0]:
            terbaik = (kunci, l)
    return terbaik[1]["aksi"]
'''},
    ]

    # ------------------------------------------------------------ mulai
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n,
                             "kantong": [w for w in range(5) for _ in range(20)], "kotak": [], "pabrik": [], "tengah": [],
                             "token_di_tengah": True, "pembuka": 0, "giliran": 0, "ronde": 0, "n_kocok": 0,
                             "pm": [{"pola": [[None, 0] for _ in range(5)], "dinding": [[False] * 5 for _ in range(5)],
                                     "lantai": [], "skor": 0} for _ in range(n)],
                             "log": [], "riwayat": [], "selesai": False}
        rng(s, "kantong").shuffle(s["kantong"])
        self._ronde_baru(s, [])
        return s

    def _ambil_kantong(self, s) -> int | None:
        if not s["kantong"]:
            if not s["kotak"]:
                return None
            s["n_kocok"] += 1
            s["kantong"], s["kotak"] = s["kotak"], []
            rng(s, "kocok", s["n_kocok"]).shuffle(s["kantong"])
        return s["kantong"].pop()

    def _ronde_baru(self, s, ev):
        s["ronde"] += 1
        s["pabrik"] = []
        for _ in range(PABRIK[s["n"]]):
            isi = []
            for _ in range(4):
                w = self._ambil_kantong(s)
                if w is not None:
                    isi.append(w)
            s["pabrik"].append(sorted(isi))
        s["tengah"], s["token_di_tengah"] = [], True
        s["giliran"] = s["pembuka"]
        ev.append({"jenis": "ub_ronde", "ronde": s["ronde"]})

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        return [] if s["selesai"] else [s["giliran"]]

    def _view(self, s):
        return {"ronde": s["ronde"], "giliran": s["giliran"], "pabrik": [list(f) for f in s["pabrik"]],
                "tengah": sorted(s["tengah"]), "token_di_tengah": s["token_di_tengah"], "kantong": len(s["kantong"]),
                "kotak": len(s["kotak"]), "motif": list(MOTIF),
                "papan": [{"pola": [list(x) for x in pm["pola"]], "dinding": [list(r) for r in pm["dinding"]],
                           "lantai": list(pm["lantai"]), "skor": pm["skor"]} for pm in s["pm"]],
                "log": list(s["log"][-6:]), "riwayat": [dict(r) for r in s["riwayat"][-2:]], "selesai": s["selesai"],
                "kunci_giliran": f"{s['ronde']}:{s['giliran']}:{sum(len(f) for f in s['pabrik']) + len(s['tengah'])}"}

    def public(self, s):
        return self._view(s)

    def full_view(self, s):
        return self._view(s)

    def observe(self, s, p):
        return {**self._view(s), "saya": p, "nama_saya": s["names"][p]}

    # ------------------------------------------------------------ langkah
    def _sumber(self, s, dari) -> list[int]:
        return s["tengah"] if dari == "tengah" else s["pabrik"][dari]

    def _bisa_baris(self, pm, r: int, w: int) -> bool:
        warna, jml = pm["pola"][r]
        return (warna is None or warna == w) and jml < r + 1 and not pm["dinding"][r][kolom(r, w)]

    def _langkah(self, s, p) -> list[dict[str, Any]]:
        if s["selesai"] or s["giliran"] != p:
            return []
        pm = s["pm"][p]
        out = []
        sumber = [("tengah", s["tengah"])] + [(i, f) for i, f in enumerate(s["pabrik"])]
        for dari, isi in sumber:
            for w in sorted(set(isi)):
                k = isi.count(w)
                token = 1 if dari == "tengah" and s["token_di_tengah"] else 0
                for r in range(5):
                    if self._bisa_baris(pm, r, w):
                        muat = r + 1 - pm["pola"][r][1]
                        masuk = min(k, muat)
                        penuh = masuk == muat
                        out.append({"aksi": {"dari": dari, "warna": w, "ke": r}, "ambil": k, "ke_lantai": k - masuk + token,
                                    "penuh": penuh, "poin": poin_pasang(pm["dinding"], r, kolom(r, w)) if penuh else 0,
                                    "kolom": kolom(r, w)})
                out.append({"aksi": {"dari": dari, "warna": w, "ke": "lantai"}, "ambil": k, "ke_lantai": k + token,
                            "penuh": False, "poin": 0, "kolom": None})
        return out

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Bukan giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        dari = a.get("dari")
        if dari != "tengah":
            dari = as_int(dari, "nomor pabrik")
            if not 0 <= dari < len(s["pabrik"]):
                raise ActionError("Tidak ada pabrik itu.")
        w = as_int(a.get("warna"), "warna")
        if not 0 <= w < 5:
            raise ActionError("Warna 0–4.")
        if w not in self._sumber(s, dari):
            raise ActionError("Motif itu tidak ada di sumber yang dipilih.")
        ke = a.get("ke")
        if ke != "lantai":
            ke = as_int(ke, "baris")
            if not 0 <= ke < 5:
                raise ActionError("Baris 0–4 atau \"lantai\".")
            if not self._bisa_baris(s["pm"][p], ke, w):
                raise ActionError("Baris itu tidak bisa diisi motif ini (beda motif, sudah penuh, atau motif sudah ada di dinding).")
        return {"dari": dari, "warna": w, "ke": ke}

    def default(self, s, p):
        best = min(self._langkah(s, p), key=lambda l: (l["ke_lantai"], 0 if l["penuh"] else 1, -l["poin"], -l["ambil"]))
        return dict(best["aksi"])

    def _ke_lantai(self, s, pm, item):
        if len(pm["lantai"]) < 7:
            pm["lantai"].append(item)
        elif item != "token":
            s["kotak"].append(item)

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        p = s["giliran"]
        try:
            a = self.validate(s, p, actions.get(p))
        except ActionError:
            a = self.default(s, p)
        pm, nm = s["pm"][p], s["names"][p]
        dari, w, ke = a["dari"], a["warna"], a["ke"]
        isi = self._sumber(s, dari)
        k = isi.count(w)
        sisa = [x for x in isi if x != w]
        if dari == "tengah":
            s["tengah"] = sisa
            if s["token_di_tengah"]:
                s["token_di_tengah"] = False
                s["pembuka"] = p
                self._ke_lantai(s, pm, "token")
        else:
            s["pabrik"][dari] = []
            s["tengah"] += sisa
        jatuh = k
        if ke != "lantai":
            muat = ke + 1 - pm["pola"][ke][1]
            masuk = min(k, muat)
            pm["pola"][ke] = [w, pm["pola"][ke][1] + masuk]
            jatuh = k - masuk
        for _ in range(jatuh):
            self._ke_lantai(s, pm, w)
        sumber_txt = "tengah" if dari == "tengah" else f"pabrik {dari + 1}"
        ke_txt = "lantai" if ke == "lantai" else f"baris {ke + 1}"
        s["log"].append(f"{nm}: {k} {NAMA_MOTIF[MOTIF[w]]} dari {sumber_txt} ke {ke_txt}" + (f" ({jatuh} jatuh)" if jatuh and ke != "lantai" else ""))
        ev.append({"jenis": "ub_ambil", "p": nm, "motif": NAMA_MOTIF[MOTIF[w]], "jumlah": k, "dari": sumber_txt, "ke": ke_txt, "jatuh": jatuh})
        if not s["tengah"] and not any(s["pabrik"]):
            self._akhir_ronde(s, ev)
        else:
            s["giliran"] = (p + 1) % s["n"]
        return ev

    def _akhir_ronde(self, s, ev):
        n = s["n"]
        rekap = []
        for q in range(n):
            pm = s["pm"][q]
            dapat = 0
            for r in range(5):
                w, jml = pm["pola"][r]
                if w is not None and jml == r + 1:
                    c = kolom(r, w)
                    dapat += poin_pasang(pm["dinding"], r, c)
                    pm["dinding"][r][c] = True
                    s["kotak"] += [w] * r
                    pm["pola"][r] = [None, 0]
            minus = sum(LANTAI[i] for i in range(len(pm["lantai"])))
            s["kotak"] += [x for x in pm["lantai"] if x != "token"]
            pm["lantai"] = []
            pm["skor"] = max(0, pm["skor"] + dapat + minus)
            rekap.append({"dapat": dapat, "lantai": minus, "skor": pm["skor"]})
        s["riwayat"].append({"ronde": s["ronde"], "rekap": rekap})
        ev.append({"jenis": "ub_akhir_ronde", "ronde": s["ronde"],
                   "skor": {s["names"][q]: s["pm"][q]["skor"] for q in range(n)}})
        if any(all(row) for q in range(n) for row in s["pm"][q]["dinding"]) or s["ronde"] >= RONDE_MAKS:
            for q in range(n):
                b, k, w, tot = bonus_akhir(s["pm"][q]["dinding"])
                s["pm"][q]["skor"] += tot
                s["riwayat"][-1]["rekap"][q]["bonus"] = {"baris": b, "kolom": k, "motif": w, "total": tot}
            s["selesai"] = True
            ev.append({"jenis": "ub_selesai", "skor": {s["names"][q]: s["pm"][q]["skor"] for q in range(n)}})
            return
        self._ronde_baru(s, ev)

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(pm["skor"]) for pm in s["pm"]]

    def tiebreak(self, s):
        return [float(bonus_akhir(pm["dinding"])[0]) for pm in s["pm"]]

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        def langkah_sah():
            return [dict(l, aksi=dict(l["aksi"])) for l in self._langkah(s, p)]

        def papan(q=None):
            q = p if q is None else q
            if isinstance(q, bool) or not isinstance(q, int) or not 0 <= q < s["n"]:
                raise ActionError(f"tidak ada kursi nomor {q}")
            pm = s["pm"][q]
            return {"pola": [list(x) for x in pm["pola"]], "dinding": [list(r) for r in pm["dinding"]],
                    "lantai": list(pm["lantai"]), "skor": pm["skor"]}

        def isi_kolom(c):
            c = as_int(c, "kolom")
            if not 0 <= c < 5:
                raise ActionError("kolom 0–4")
            return sum(1 for r in range(5) if s["pm"][p]["dinding"][r][c])

        return {"langkah_sah": langkah_sah, "papan": papan, "isi_kolom": isi_kolom}
