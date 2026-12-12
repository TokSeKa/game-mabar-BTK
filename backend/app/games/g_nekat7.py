"""Nekat 7 (gaya Flip 7): kartu angka dibuka satu per satu, semua pemain memilih Ambil atau Berhenti bersamaan.

Dapat angka kembar = poin ronde hangus (kecuali punya Nyawa Kedua). Tujuh angka berbeda = bonus dan ronde langsung
selesai. Yang pertama mencapai target poin di akhir ronde menang. Semua keacakan (urutan dek, kocok ulang) dari seed.
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

PENGUBAH = ["+2", "+4", "+6", "+8", "+10", "x2"]
AKSI = ["beku", "tiga", "nyawa"]
NAMA_AKSI = {"beku": "Beku", "tiga": "Ambil Tiga", "nyawa": "Nyawa Kedua"}


def komposisi(pengubah: bool = True, aksi: bool = True) -> list[str]:
    """Isi dek lengkap: angka 0–12 (jumlah salinan = nilainya, angka 0 satu kartu), pengubah, dan kartu aksi."""
    dek = ["0"] + [str(v) for v in range(1, 13) for _ in range(v)]
    if pengubah:
        dek += PENGUBAH
    if aksi:
        dek += [a for a in AKSI for _ in range(3)]
    return dek


def angka_kartu(k: str) -> int | None:
    return int(k) if k.isdigit() else None


def poin_dari(angka: list[int], ubah: list[str]) -> int:
    v = sum(angka)
    if "x2" in ubah:
        v *= 2
    return v + sum(int(u[1:]) for u in ubah if u.startswith("+"))


class Nekat7(Game):
    id = "nekat7"
    nama = "Nekat 7"
    ringkas = "Ambil kartu atau berhenti, semua bersamaan. Angka kembar = poin ronde hangus, 7 angka berbeda = bonus. Gaya Flip 7, sampai 12 orang."
    kategori = "simultan"
    min_pemain = 2
    max_pemain = 12
    hint_aksi = '"ambil" atau "berhenti"; saat memegang kartu aksi: {"sasaran": nomor_kursi}'
    timer = 20
    jeda_pada, jeda_hasil = ("n7_ronde",), 4
    label_skor = "Poin"
    settings = [
        Setting("target", "Target poin", "pilihan", "200",
                pilihan=[["100", "100 (cepat)"], ["200", "200 (standar)"], ["300", "300 (panjang)"]], grup="aturan",
                ket="Game selesai di akhir ronde ketika ada pemain yang totalnya mencapai target."),
        Setting("bonus7", "Bonus 7 angka berbeda", "int", 15, 0, 30, grup="aturan"),
        Setting("pengubah", "Kartu pengubah (+2 … +10, ×2)", "bool", True, grup="aturan"),
        Setting("aksi", "Kartu aksi (Beku, Ambil Tiga, Nyawa Kedua)", "bool", True, grup="aturan"),
        Setting("peluang", "Tampilkan peluang hangus", "bool", False, grup="informasi",
                ket="Tiap pemain melihat persen peluang kartu berikutnya membuatnya hangus (dihitung dari kartu yang belum terlihat)."),
    ]
    presets = [
        {"id": "polos", "nama": "Polos", "ket": "Hanya kartu angka: tanpa pengubah dan kartu aksi.",
         "nilai": {"pengubah": False, "aksi": False}},
        {"id": "cepat", "nama": "Cepat", "ket": "Target 100 poin.", "nilai": {"target": "100"}},
        {"id": "belajar", "nama": "Belajar", "ket": "Peluang hangus ditampilkan, cocok untuk pemula.", "nilai": {"peluang": True}},
    ]
    aturan = """
- **Dek 94 kartu**: kartu angka **0–12** (jumlah salinan = nilainya, angka 0 hanya satu), pengubah **+2, +4, +6, +8, +10, ×2**,
  dan kartu aksi **Beku**, **Ambil Tiga**, **Nyawa Kedua** (masing-masing 3).
- Awal ronde: tiap pemain mendapat 1 kartu terbuka. Lalu tiap putaran **semua pemain yang masih aktif memilih bersamaan**:
  **Ambil** (dapat 1 kartu lagi) atau **Berhenti** (mengamankan poin ronde ini). Waktu habis = Berhenti.
- **Angka kembar → hangus**: poin ronde ini 0. Kalau punya **Nyawa Kedua**, nyawa dan kartu kembar itu dibuang dan kamu selamat.
- **7 angka berbeda** → bonus (bawaan +15) dan ronde langsung selesai untuk semua. Pemain lain mengamankan poinnya, kecuali yang hangus.
- **Kartu aksi**: penerimanya memilih sasaran (pemain yang masih aktif, boleh diri sendiri).
  **Beku**: sasaran langsung berhenti dan mengamankan poinnya. **Ambil Tiga**: sasaran menerima 3 kartu beruntun (berhenti lebih
  awal kalau hangus atau mencapai 7 angka); kartu aksi yang keluar di tengahnya diselesaikan setelah ketiga kartu.
  **Nyawa Kedua**: dipegang sendiri (maksimal 1); kalau sudah punya, harus diberikan ke pemain aktif lain yang belum punya.
- **Poin ronde** = jumlah angka (×2 kalau punya ×2) + pengubah tambah. Yang pertama mencapai **target** (bawaan 200) di akhir
  ronde menang. Seri: lebih banyak ronde 7 angka, lalu lebih sedikit hangus.
- Dek tidak dikocok ulang tiap ronde; kalau habis, tumpukan buang dikocok jadi dek baru (kartu di meja tidak ikut).
"""
    format_aksi = """- Saat putaran: `"ambil"` atau `"berhenti"` (boleh juga `{"ambil": true}` / `{"ambil": false}`).
- Saat memegang kartu aksi (`info()["fase"] == "sasaran"` dan `info()["sasaran_dari"] == saya()`): `{"sasaran": nomor_kursi}`.
  Pilihan yang sah ada di `sasaran_sah()`. Kalau hanya ada satu sasaran sah, kartu aksi dijalankan otomatis."""
    format_info = """```
{ "ronde": 3, "putaran": 2, "pembagi": 1, "target": 200, "bonus7": 15,
  "fase": "putaran" | "sasaran" | "selesai",
  "sasaran_dari": 2 atau None, "jenis_aksi": "beku" | "tiga" | "nyawa" | None, "sasaran_sah": [0, 3],
  "sisa_dek": 41, "buang": 30, "sisa_angka": {"0": 1, "1": 0, ..., "12": 9},   # isi dek (bukan urutannya)
  "pemain": [ {"nama": "Budi", "angka": [3, 7, 12], "ubah": ["+4"], "nyawa": False,
               "status": "aktif" | "berhenti" | "hangus" | "tujuh", "poin_ronde": 26, "total": 88,
               "tujuh": 0, "hangus": 1, "kembar": None}, ... ],
  "peluang": [0.18, ...] atau None (kalau opsi peluang mati),
  "riwayat": [ {"ronde": 1, "poin": [12, 0, ...], "total": [...]} ] }
```"""
    lib_docs = [
        {"nama": "fase", "jenis": "fungsi", "tanda": "fase()", "ket": '"putaran" (pilih ambil/berhenti) atau "sasaran" (pilih sasaran kartu aksi).'},
        {"nama": "peluang_hangus", "jenis": "fungsi", "tanda": "peluang_hangus(p)",
         "ket": "Peluang (0–1) kartu berikutnya membuat pemain p hangus, dari isi dek yang belum terlihat. Tanpa argumen = dirimu."},
        {"nama": "poin_ronde", "jenis": "fungsi", "tanda": "poin_ronde(p)", "ket": "Poin ronde ini milik pemain p (tanpa argumen = dirimu)."},
        {"nama": "total", "jenis": "fungsi", "tanda": "total(p)", "ket": "Total poin pemain p (tanpa argumen = dirimu)."},
        {"nama": "aktif", "jenis": "fungsi", "tanda": "aktif()", "ket": "Daftar nomor kursi yang masih aktif di ronde ini."},
        {"nama": "sasaran_sah", "jenis": "fungsi", "tanda": "sasaran_sah()", "ket": "Nomor kursi yang boleh jadi sasaran kartu aksi yang sedang kamu pegang."},
        {"nama": "jenis_aksi", "jenis": "fungsi", "tanda": "jenis_aksi()", "ket": 'Kartu aksi yang sedang kamu pegang: "beku", "tiga", "nyawa", atau None.'},
    ]
    _SASARAN = '''
def pilih_sasaran():
    sah = sasaran_sah()
    lain = [i for i in sah if i != saya()]
    if not lain:
        return {"sasaran": sah[0]}
    j = jenis_aksi()
    if j == "beku":
        terbaik = lain[0]
        for i in lain:
            if poin_ronde(i) < poin_ronde(terbaik):
                terbaik = i
        return {"sasaran": terbaik}
    if j == "tiga":
        terbaik = lain[0]
        for i in lain:
            if poin_ronde(i) > poin_ronde(terbaik):
                terbaik = i
        return {"sasaran": terbaik}
    return {"sasaran": lain[0]}
'''
    templates = [
        {"id": "hati", "nama": "Hati-hati", "ket": "Berhenti begitu poin ronde ≥ 20 atau peluang hangus ≥ 20%.", "kode": _SASARAN + '''
def aksi():
    if fase() == "sasaran":
        return pilih_sasaran()
    if poin_ronde() >= 20 or peluang_hangus() >= 0.2:
        return "berhenti"
    return "ambil"
'''},
        {"id": "nekat", "nama": "Nekat", "ket": "Terus mengambil sampai poin ronde ≥ 35 atau peluang hangus ≥ 35%.", "kode": _SASARAN + '''
def aksi():
    if fase() == "sasaran":
        return pilih_sasaran()
    if poin_ronde() >= 35 or peluang_hangus() >= 0.35:
        return "berhenti"
    return "ambil"
'''},
        {"id": "pengejar", "nama": "Pengejar", "ket": "Hati-hati saat memimpin, makin nekat kalau tertinggal ≥ 50 poin dari pemimpin.", "kode": _SASARAN + '''
def aksi():
    if fase() == "sasaran":
        return pilih_sasaran()
    pemimpin = 0
    for i in range(jumlah_pemain()):
        if i != saya() and total(i) > pemimpin:
            pemimpin = total(i)
    tertinggal = pemimpin - total()
    batas_poin, batas_peluang = 22, 0.22
    if tertinggal >= 50:
        batas_poin, batas_peluang = 40, 0.4
    if total() + poin_ronde() >= info()["target"]:
        return "berhenti"
    if poin_ronde() >= batas_poin or peluang_hangus() >= batas_peluang:
        return "berhenti"
    return "ambil"
'''},
    ]

    # ------------------------------------------------------------ util
    def _komposisi(self, cfg):
        return komposisi(cfg["pengubah"], cfg["aksi"])

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {
            "seed": seed, "cfg": dict(cfg), "names": list(names), "n": n,
            "dek": [], "buang": [], "n_kocok": 0, "ronde": 0, "putaran": 0, "pembagi": n - 1,
            "pm": [], "total": [0] * n, "tujuh": [0] * n, "hangus": [0] * n, "terbaik": [0] * n,
            "fase": "putaran", "antre": [], "riwayat": [], "selesai": False, "akhir_awal": False,
        }
        dek = self._komposisi(cfg)
        rng(s, "dek").shuffle(dek)
        s["dek"] = dek
        self._ronde_baru(s)
        return s

    def _pemain_baru(self):
        return {"angka": [], "ubah": [], "nyawa": False, "status": "aktif", "poin_ronde": 0, "kembar": None}

    def _tarik(self, s, ev):
        if not s["dek"]:
            if not s["buang"]:
                return None
            dek = list(s["buang"])
            s["buang"] = []
            rng(s, "kocok", s["n_kocok"]).shuffle(dek)
            s["n_kocok"] += 1
            s["dek"] = dek
            ev.append({"jenis": "n7_kocok", "jumlah": len(dek)})
        return s["dek"].pop()

    def _hitung(self, s, p):
        pm = s["pm"][p]
        pm["poin_ronde"] = 0 if pm["status"] == "hangus" else poin_dari(pm["angka"], pm["ubah"]) + (
            s["cfg"]["bonus7"] if pm["status"] == "tujuh" else 0)

    def _beri(self, s, p, ev, tunda: list | None = None) -> None:
        """Beri satu kartu ke pemain p. Kartu Beku/Ambil Tiga (dan Nyawa kelebihan) masuk antrean sasaran
        (atau ``tunda`` kalau sedang Ambil Tiga)."""
        pm = s["pm"][p]
        k = self._tarik(s, ev)
        nm = s["names"][p]
        if k is None:      # dek & tumpukan buang kosong (semua kartu ada di meja): pemain terpaksa berhenti
            pm["status"] = "berhenti"
            ev.append({"jenis": "n7_habis", "p": p, "nama": nm})
            return
        v = angka_kartu(k)
        if v is not None:
            if v in pm["angka"]:
                if pm["nyawa"]:
                    pm["nyawa"] = False
                    s["buang"] += ["nyawa", k]
                    ev.append({"jenis": "n7_nyawa", "p": p, "nama": nm, "kartu": k})
                else:
                    pm["status"] = "hangus"
                    pm["kembar"] = k
                    ev.append({"jenis": "n7_hangus", "p": p, "nama": nm, "kartu": k})
            else:
                pm["angka"].append(v)
                ev.append({"jenis": "n7_kartu", "p": p, "nama": nm, "kartu": k})
                if len(pm["angka"]) >= 7:
                    pm["status"] = "tujuh"
                    s["akhir_awal"] = True
                    ev.append({"jenis": "n7_tujuh", "p": p, "nama": nm, "bonus": s["cfg"]["bonus7"]})
        elif k in PENGUBAH:
            pm["ubah"].append(k)
            ev.append({"jenis": "n7_kartu", "p": p, "nama": nm, "kartu": k})
        else:
            ev.append({"jenis": "n7_kartu", "p": p, "nama": nm, "kartu": k})
            if k == "nyawa" and not pm["nyawa"]:
                pm["nyawa"] = True
            else:
                (tunda if tunda is not None else s["antre"]).append({"dari": p, "jenis": k})
        self._hitung(s, p)

    def _sah(self, s, item):
        p, j = item["dari"], item["jenis"]
        aktif = [i for i in range(s["n"]) if s["pm"][i]["status"] == "aktif"]
        if j == "nyawa":
            return [i for i in aktif if i != p and not s["pm"][i]["nyawa"]]
        return aktif

    def _proses_antre(self, s, ev) -> None:
        """Jalankan kartu aksi yang tidak perlu dipilih (sasaran tidak ada / cuma satu), lalu tentukan fase berikutnya."""
        while True:
            if s["akhir_awal"]:
                s["buang"] += [x["jenis"] for x in s["antre"]]
                s["antre"] = []
                return self._akhir_ronde(s, ev)
            if not s["antre"]:
                break
            item = s["antre"][0]
            sah = self._sah(s, item)
            if not sah:
                s["antre"].pop(0)
                s["buang"].append(item["jenis"])
                ev.append({"jenis": "n7_buang", "p": item["dari"], "nama": s["names"][item["dari"]], "kartu": item["jenis"]})
                continue
            if len(sah) == 1:
                s["antre"].pop(0)
                self._efek(s, item, sah[0], ev, otomatis=True)
                continue
            s["fase"] = "sasaran"
            return None
        if any(pm["status"] == "aktif" for pm in s["pm"]):
            s["fase"] = "putaran"
            s["putaran"] += 1
            return None
        return self._akhir_ronde(s, ev)

    def _efek(self, s, item, ke, ev, otomatis=False):
        p, j = item["dari"], item["jenis"]
        ev.append({"jenis": "n7_aksi", "dari": s["names"][p], "ke": s["names"][ke], "p": p, "q": ke, "kartu": j,
                   "otomatis": otomatis})
        if j == "nyawa":
            s["pm"][ke]["nyawa"] = True
            return
        s["buang"].append(j)
        if j == "beku":
            s["pm"][ke]["status"] = "berhenti"
            self._hitung(s, ke)
            return
        # Ambil Tiga: tiga kartu beruntun, kartu aksi yang keluar di tengahnya ditunda sampai selesai
        tunda: list[dict[str, Any]] = []
        for _ in range(3):
            if s["pm"][ke]["status"] != "aktif" or s["akhir_awal"]:
                break
            self._beri(s, ke, ev, tunda)
        if s["pm"][ke]["status"] == "hangus":
            s["buang"] += [x["jenis"] for x in tunda]          # hangus: kartu aksi yang tertunda ikut dibuang
            tunda = []
        s["antre"][0:0] = tunda

    def _ronde_baru(self, s) -> list[dict[str, Any]]:
        n = s["n"]
        for pm in s["pm"]:
            s["buang"] += [str(v) for v in pm["angka"]] + pm["ubah"] + (["nyawa"] if pm["nyawa"] else []) + (
                [pm["kembar"]] if pm["kembar"] else [])
        s["ronde"] += 1
        s["putaran"] = 0
        s["pembagi"] = (s["pembagi"] + 1) % n
        s["pm"] = [self._pemain_baru() for _ in range(n)]
        s["antre"], s["akhir_awal"] = [], False
        ev: list[dict[str, Any]] = [{"jenis": "n7_mulai", "ronde": s["ronde"], "pembagi": s["names"][s["pembagi"]]}]
        for k in range(n):
            p = (s["pembagi"] + k) % n
            if s["akhir_awal"]:
                break
            self._beri(s, p, ev)
        self._proses_antre(s, ev)
        return ev

    def _akhir_ronde(self, s, ev):
        n = s["n"]
        for p in range(n):
            self._hitung(s, p)
        poin = [s["pm"][p]["poin_ronde"] for p in range(n)]
        for p in range(n):
            s["total"][p] += poin[p]
            s["terbaik"][p] = max(s["terbaik"][p], poin[p])
            if s["pm"][p]["status"] == "hangus":
                s["hangus"][p] += 1
            if s["pm"][p]["status"] == "tujuh":
                s["tujuh"][p] += 1
        rec = {"ronde": s["ronde"], "poin": poin, "total": list(s["total"]),
               "status": [s["pm"][p]["status"] for p in range(n)]}
        s["riwayat"].append(rec)
        ev.append({"jenis": "n7_ronde", "ronde": s["ronde"],
                   "poin": {s["names"][p]: poin[p] for p in range(n)},
                   "total": {s["names"][p]: s["total"][p] for p in range(n)},
                   "status": {s["names"][p]: s["pm"][p]["status"] for p in range(n)}})
        if max(s["total"]) >= int(s["cfg"]["target"]):
            s["fase"], s["selesai"] = "selesai", True
            ev.append({"jenis": "n7_akhir", "pemenang": s["names"][self.result(s)["pemenang"]]})
            return None
        ev += self._ronde_baru(s)
        return None

    # ------------------------------------------------------------ kontrak
    def pending(self, s):
        if s["selesai"]:
            return []
        if s["fase"] == "sasaran":
            return [s["antre"][0]["dari"]]
        return [p for p in range(s["n"]) if s["pm"][p]["status"] == "aktif"]

    def _sisa(self, s) -> dict[str, int]:
        """Isi dek sekarang (komposisi − kartu di meja − tumpukan buang): urutannya tetap rahasia."""
        sisa: dict[str, int] = {}
        for k in s["dek"]:
            sisa[k] = sisa.get(k, 0) + 1
        return sisa

    def peluang_hangus(self, s, p) -> float:
        if not s["dek"]:
            return 0.0
        sisa = self._sisa(s)
        pm = s["pm"][p]
        return sum(sisa.get(str(v), 0) for v in pm["angka"]) / len(s["dek"])

    def _view(self, s, full=False):
        n = s["n"]
        sisa = self._sisa(s)
        item = s["antre"][0] if s["fase"] == "sasaran" and s["antre"] else None
        v = {
            "ronde": s["ronde"], "putaran": s["putaran"], "pembagi": s["pembagi"], "target": int(s["cfg"]["target"]),
            "bonus7": s["cfg"]["bonus7"], "fase": s["fase"],
            "sasaran_dari": item["dari"] if item else None, "jenis_aksi": item["jenis"] if item else None,
            "sasaran_sah": self._sah(s, item) if item else [],
            "antre": [{"dari": x["dari"], "jenis": x["jenis"]} for x in s["antre"]],
            "sisa_dek": len(s["dek"]), "buang": len(s["buang"]),
            "sisa_angka": {str(k): sisa.get(str(k), 0) for k in range(13)},
            "pemain": [{"nama": s["names"][p], "angka": sorted(s["pm"][p]["angka"]), "ubah": list(s["pm"][p]["ubah"]),
                        "nyawa": s["pm"][p]["nyawa"], "status": s["pm"][p]["status"],
                        "poin_ronde": s["pm"][p]["poin_ronde"], "total": s["total"][p], "tujuh": s["tujuh"][p],
                        "hangus": s["hangus"][p], "kembar": s["pm"][p]["kembar"]} for p in range(n)],
            "peluang": [round(self.peluang_hangus(s, p), 4) for p in range(n)] if s["cfg"]["peluang"] else None,
            "riwayat": [dict(r) for r in s["riwayat"][-12:]],
            "kunci_giliran": f"{s['ronde']}:{s['putaran']}:{s['fase']}:{len(s['antre'])}",
        }
        if full:
            v["urutan_dek"] = list(reversed(s["dek"]))
        return v

    def public(self, s):
        return self._view(s)

    def full_view(self, s):
        return self._view(s, full=True)

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if s["fase"] == "sasaran":
            if isinstance(a, dict) and "sasaran" in a:
                a = a["sasaran"]
            if isinstance(a, str) and a in s["names"]:
                a = s["names"].index(a)
            i = as_int(a, "sasaran")
            sah = self._sah(s, s["antre"][0])
            if i not in sah:
                raise ActionError(f"Sasaran tidak sah. Pilih salah satu kursi: {sah}")
            return {"sasaran": i}
        if isinstance(a, dict) and "ambil" in a and len(a) == 1:
            a = "ambil" if a["ambil"] is True else "berhenti" if a["ambil"] is False else a["ambil"]
        if a in ("ambil", "berhenti"):
            return a
        raise ActionError('Aksi harus "ambil" atau "berhenti".')

    def default(self, s, p):
        if s["fase"] == "sasaran":
            item = s["antre"][0]
            sah = self._sah(s, item)
            lain = [i for i in sah if i != p]
            if not lain:
                return {"sasaran": sah[0]}
            if item["jenis"] == "beku":
                return {"sasaran": min(lain, key=lambda i: (s["pm"][i]["poin_ronde"], i))}
            if item["jenis"] == "tiga":
                return {"sasaran": max(lain, key=lambda i: (s["pm"][i]["poin_ronde"], -i))}
            return {"sasaran": lain[0]}
        return "berhenti"

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        n = s["n"]
        if s["fase"] == "sasaran":
            item = s["antre"][0]
            a = actions.get(item["dari"])
            try:
                a = self.validate(s, item["dari"], a)
            except ActionError:
                a = self.default(s, item["dari"])
            s["antre"].pop(0)
            self._efek(s, item, a["sasaran"], ev)
            self._proses_antre(s, ev)
            return ev
        ambil = []
        for p in range(n):
            if s["pm"][p]["status"] != "aktif":
                continue
            a = actions.get(p, "berhenti")
            try:
                a = self.validate(s, p, a)
            except ActionError:
                a = "berhenti"
            if a == "berhenti":
                s["pm"][p]["status"] = "berhenti"
                ev.append({"jenis": "n7_berhenti", "p": p, "nama": s["names"][p], "poin": s["pm"][p]["poin_ronde"]})
            else:
                ambil.append(p)
        ambil.sort(key=lambda p: (p - s["pembagi"]) % n)
        for p in ambil:
            if s["akhir_awal"]:
                break
            self._beri(s, p, ev)
        self._proses_antre(s, ev)
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["total"]]

    def tiebreak(self, s):
        return [s["tujuh"][p] * 1000 - s["hangus"][p] for p in range(s["n"])]

    def reveal(self, s):
        return {"pemain": [{"nama": s["names"][p], "total": s["total"][p], "tujuh": s["tujuh"][p], "hangus": s["hangus"][p],
                            "terbaik": s["terbaik"][p]} for p in range(s["n"])],
                "ronde": s["ronde"]}

    def bot_library(self, s, p, obs):
        n = s["n"]

        def _kursi(q):
            if q is None:
                return p
            q = as_int(q, "nomor kursi")
            if not 0 <= q < n:
                raise ActionError(f"tidak ada kursi nomor {q}")
            return q

        def fase():
            return s["fase"]

        def peluang_hangus(q=None):
            return round(self.peluang_hangus(s, _kursi(q)), 4)

        def poin_ronde(q=None):
            return s["pm"][_kursi(q)]["poin_ronde"]

        def total(q=None):
            return s["total"][_kursi(q)]

        def aktif():
            return [i for i in range(n) if s["pm"][i]["status"] == "aktif"]

        def sasaran_sah():
            if s["fase"] != "sasaran" or s["antre"][0]["dari"] != p:
                return []
            return self._sah(s, s["antre"][0])

        def jenis_aksi():
            if s["fase"] != "sasaran" or s["antre"][0]["dari"] != p:
                return None
            return s["antre"][0]["jenis"]

        return {"fase": fase, "peluang_hangus": peluang_hangus, "poin_ronde": poin_ronde, "total": total, "aktif": aktif,
                "sasaran_sah": sasaran_sah, "jenis_aksi": jenis_aksi}
