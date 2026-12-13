"""Dewan Rahasia: diadaptasi dari permainan Secret Hitler (Goat, Wolf & Cabbage, lisensi CC BY-NC-SA 4.0) dengan tema
netral. Warga Jujur melawan Sindikat yang dipimpin Bos Sindikat yang menyamar. Adaptasi ini juga CC BY-NC-SA 4.0."""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, as_int, rng

JUJUR, SINDIKAT, BOS = "jujur", "sindikat", "bos"
BERSIH, KORUP = "bersih", "korup"
NAMA_PERAN = {JUJUR: "Warga Jujur", SINDIKAT: "Sindikat", BOS: "Bos Sindikat"}
KOMPOSISI = {5: (3, 1), 6: (4, 1), 7: (4, 2), 8: (5, 2), 9: (5, 3), 10: (6, 3)}     # (jujur, sindikat) + 1 bos
KUASA = {  # kuasa ketua setelah kebijakan korup ke-1..5
    "kecil": [None, None, "intip", "penjara", "penjara"],
    "sedang": [None, "selidik", "tunjuk", "penjara", "penjara"],
    "besar": ["selidik", "selidik", "tunjuk", "penjara", "penjara"],
}
NAMA_KUASA = {"intip": "Intip 3 kartu teratas", "selidik": "Selidiki kesetiaan", "tunjuk": "Tunjuk ketua berikutnya",
              "penjara": "Penjarakan pemain"}


class DewanRahasia(Game):
    id = "dewan"
    nama = "Dewan Rahasia"
    ringkas = ("Warga Jujur melawan Sindikat yang menyusup, dipimpin Bos yang menyamar. Pilih ketua & wakil, sahkan "
               "kebijakan, saling curiga. Diadaptasi dari Secret Hitler (CC BY-NC-SA 4.0).")
    kategori = "giliran"
    min_pemain = 5
    max_pemain = 10
    bot = True
    timer = 90
    jeda_pada, jeda_hasil = ("dw_suara", "dw_kebijakan"), 3.0
    label_skor = "Menang"
    settings = []
    aturan = """
**Peran rahasia.** Kebanyakan pemain **Warga Jujur**. Sisanya **Sindikat**, termasuk satu **Bos Sindikat**. Anggota Sindikat
saling kenal dan tahu siapa Bosnya. Bos hanya kenal anak buahnya di game 5–6 pemain.

**Tiap ronde**
1. **Ketua** (bergiliran) mencalonkan seorang **Wakil**. Ketua dan wakil terpilih terakhir tidak boleh jadi wakil.
2. Semua memilih **Ya/Tidak**. Gagal 3 kali berturut-turut: kebijakan teratas langsung disahkan.
3. Kalau terpilih: ketua mengambil 3 kartu kebijakan, membuang 1, menyerahkan 2 ke wakil; wakil membuang 1 dan
   mengesahkan sisanya. Isinya rahasia, jadi boleh berbohong soal kartu yang didapat!
4. Kebijakan **Korup** memberi ketua **kuasa** (intip kartu, selidiki kesetiaan, tunjuk ketua berikutnya, penjarakan pemain).
   Setelah 5 kebijakan korup, wakil boleh mengusulkan **veto** (ketua harus setuju).

**Menang.** Warga Jujur: 5 kebijakan **Bersih**, atau Bos dipenjara. Sindikat: 6 kebijakan **Korup**, atau Bos terpilih jadi
wakil setelah 3 kebijakan korup.

*Diadaptasi dari Secret Hitler karya Goat, Wolf & Cabbage (CC BY-NC-SA 4.0). Tidak untuk komersial.*
"""
    format_aksi = """`{"wakil": kursi}`, `"ya"`/`"tidak"`, `{"buang": nomor_kartu}`, `{"veto": true}`, `"setuju"`/`"tolak"`,
`{"sasaran": kursi}` untuk kuasa ketua, `"ok"` setelah mengintip."""
    format_info = """```
{ "fase": "calon" | "pilih" | "ketua_buang" | "wakil_buang" | "veto" | "kuasa", "ketua": "Ani", "wakil": "Budi",
  "bersih": 1, "korup": 2, "gagal": 0, "kuasa": "selidik" | "tunjuk" | "penjara" | "intip" | None,
  "peran_saya": "Warga Jujur", "kenal": {"Citra": "Bos Sindikat"}, "tangan": ["korup", "bersih", "korup"],
  "veto_bisa": false, "riwayat": ["Ketua Ani mencalonkan Budi sebagai wakil", ...] }
```"""
    lib_docs = [
        {"nama": "pihak_saya", "jenis": "fungsi", "tanda": "pihak_saya()", "ket": '"jujur", "sindikat", atau "bos".'},
        {"nama": "ketua", "jenis": "fungsi", "tanda": "ketua()", "ket": "Nomor kursi ketua sekarang."},
        {"nama": "wakil", "jenis": "fungsi", "tanda": "wakil()", "ket": "Nomor kursi calon/wakil sekarang, atau None."},
        {"nama": "boleh_wakil", "jenis": "fungsi", "tanda": "boleh_wakil()", "ket": "Kursi yang boleh dicalonkan jadi wakil."},
        {"nama": "hidup", "jenis": "fungsi", "tanda": "hidup()", "ket": "Kursi pemain yang belum dipenjara."},
        {"nama": "kawan", "jenis": "fungsi", "tanda": "kawan()",
         "ket": "Kursi yang kamu tahu sepihak denganmu (Sindikat: sesama Sindikat & Bos; Jujur: yang terbukti Jujur dari penyelidikanmu)."},
        {"nama": "lawan_pasti", "jenis": "fungsi", "tanda": "lawan_pasti()", "ket": "Kursi yang kamu tahu pasti pihak lawan."},
        {"nama": "bos", "jenis": "fungsi", "tanda": "bos()", "ket": "Kursi Bos Sindikat kalau kamu tahu, atau None."},
        {"nama": "curiga", "jenis": "fungsi", "tanda": "curiga(kursi)",
         "ket": "Skor curiga dari riwayat pemerintahan: +2 tiap kebijakan korup saat ia ketua/wakil, −1 tiap kebijakan bersih. "
                "Pihak yang kamu ketahui pasti: −100 (kawan) / +100 (lawan)."},
    ]
    _UMUM = '''
def sepihak(q):
    return q == saya() or q in kawan()


def jujur():
    return pihak_saya() == "jujur"


def paling(daftar, terbesar):
    pilih = None
    for q in daftar:
        if pilih is None or (curiga(q) > curiga(pilih) if terbesar else curiga(q) < curiga(pilih)):
            pilih = q
    return pilih


def main(ambang, licik):
    f = info()["fase"]
    if f == "calon":
        calon = boleh_wakil()
        if not jujur():
            b = bos()
            if b is not None and b in calon and info()["korup"] >= 3:
                return {"wakil": b}
            kw = [q for q in calon if q in kawan()]
            if kw and not (licik and info()["korup"] < 2):
                return {"wakil": kw[0]}
        return {"wakil": paling(calon, False)}
    if f == "pilih":
        k, w = ketua(), wakil()
        if not jujur():
            if pihak_saya() == "sindikat" and w == bos() and info()["korup"] >= 3:
                return "ya"
            if sepihak(k) or sepihak(w):
                return "ya"
            return "ya" if info()["gagal"] >= 2 else "tidak" if (curiga(k) + curiga(w)) < 0 else "ya"
        if sepihak(k) and sepihak(w):
            return "ya"
        if info()["gagal"] >= 2:
            return "ya" if max(curiga(k), curiga(w)) < 100 else "tidak"
        return "ya" if curiga(k) <= ambang and curiga(w) <= ambang else "tidak"
    if f in ["ketua_buang", "wakil_buang"]:
        tangan = info()["tangan"]
        buang = "korup" if jujur() else "bersih"
        if licik and not jujur() and info()["korup"] < 2:
            buang = "korup"
        if f == "wakil_buang" and info()["veto_bisa"] and jujur() and tangan.count("korup") == len(tangan):
            return {"veto": True}
        for i in range(len(tangan)):
            if tangan[i] == buang:
                return {"buang": i}
        return {"buang": 0}
    if f == "veto":
        return "setuju" if jujur() and curiga(wakil()) <= ambang else "tolak"
    kuasa = info()["kuasa"]
    if kuasa == "intip":
        return "ok"
    calon = [q for q in hidup() if q != saya()]
    if kuasa == "selidik":
        calon = [q for q in calon if q not in kawan() and q not in lawan_pasti() and nama_q(q) not in info()["terselidik"]]
        if not calon:
            calon = [q for q in hidup() if q != saya() and nama_q(q) not in info()["terselidik"]]
    if jujur():
        if kuasa == "tunjuk":
            return {"sasaran": paling(calon, False)}
        return {"sasaran": paling(calon, True)}
    if kuasa == "tunjuk":
        kw = [q for q in calon if q in kawan()]
        return {"sasaran": kw[0] if kw else paling(calon, False)}
    musuh = [q for q in calon if q not in kawan()]
    return {"sasaran": paling(musuh if musuh else calon, False)}


def nama_q(q):
    return pemain()[q]
'''
    templates = [
        {"id": "setia", "nama": "Setia", "ket": "Main sesuai pihaknya: Jujur membuang kartu korup dan mencurigai pemerintahan yang mengesahkan korup; Sindikat sebaliknya.",
         "kode": _UMUM + '''
def aksi():
    return main(1, False)
'''},
        {"id": "waspada", "nama": "Waspada", "ket": "Seperti Setia, tapi Jujur hanya memilih pasangan yang sama sekali belum mencurigakan.",
         "kode": _UMUM + '''
def aksi():
    return main(0, False)
'''},
        {"id": "licik", "nama": "Licik", "ket": "Kalau jadi Sindikat, pura-pura jujur di awal (mengesahkan kebijakan bersih) supaya dipercaya.",
         "kode": _UMUM + '''
def aksi():
    return main(1, True)
'''},
    ]

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        j, k = KOMPOSISI[n]
        peran = [JUJUR] * j + [SINDIKAT] * k + [BOS]
        s0 = {"seed": seed}
        rng(s0, "peran").shuffle(peran)
        dek = [BERSIH] * 6 + [KORUP] * 11
        rng(s0, "dek", 0).shuffle(dek)
        s: dict[str, Any] = {
            "seed": seed, "names": list(names), "cfg": cfg, "peran": peran, "hidup": [True] * n, "dek": dek, "buangan": [],
            "bersih": 0, "korup": 0, "gagal": 0, "ketua": rng(s0, "ketua").randrange(n), "wakil": None,
            "batas": [None, None],            # ketua & wakil terpilih terakhir (tidak boleh jadi wakil)
            "fase": "calon", "suara": {}, "tangan": [], "kuasa": None, "kembali": None, "kocok": 0, "langkah": 0,
            "riwayat": [], "rahasia": {p: [] for p in range(n)}, "terselidik": [], "pemenang": None, "sebab": None,
            "veto_ditolak": False,
            "ukuran": "kecil" if n <= 6 else "sedang" if n <= 8 else "besar",
        }
        return s

    def _hidup(self, s) -> list[int]:
        return [p for p, h in enumerate(s["hidup"]) if h]

    def _boleh_wakil(self, s) -> list[int]:
        batas = {s["batas"][1]}
        if len(self._hidup(s)) > 5:
            batas.add(s["batas"][0])
        return [p for p in self._hidup(s) if p != s["ketua"] and p not in batas]

    def _ambil(self, s, k: int) -> list[str]:
        if len(s["dek"]) < k:
            s["dek"] += s["buangan"]
            s["buangan"] = []
            s["kocok"] += 1
            rng(s, "dek", s["kocok"]).shuffle(s["dek"])
        out, s["dek"] = s["dek"][:k], s["dek"][k:]
        return out

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        f = s["fase"]
        if f in ("calon", "ketua_buang", "veto", "kuasa"):
            return [s["ketua"]]
        if f == "pilih":
            return self._hidup(s)
        if f == "wakil_buang":
            return [s["wakil"]]
        return []

    def over(self, s):
        return s["pemenang"] is not None

    def scores(self, s):
        if not s["pemenang"]:
            return [0.0] * len(s["names"])
        menang = {JUJUR} if s["pemenang"] == JUJUR else {SINDIKAT, BOS}
        return [1.0 if r in menang else 0.0 for r in s["peran"]]

    # ------------------------------------------------------------ tampilan
    def _kenal(self, s, p) -> dict[int, str]:
        r = s["peran"][p]
        if r == SINDIKAT or (r == BOS and len(s["names"]) <= 6):
            return {q: s["peran"][q] for q in range(len(s["names"])) if q != p and s["peran"][q] in (SINDIKAT, BOS)}
        return {}

    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        selesai = s["pemenang"] is not None
        semua = viewer == "semua" or selesai
        kuasa = KUASA[s["ukuran"]]
        v: dict[str, Any] = {
            "fase": s["fase"], "langkah": s["langkah"], "bersih": s["bersih"], "korup": s["korup"], "gagal": s["gagal"],
            "ketua": n[s["ketua"]], "wakil": n[s["wakil"]] if s["wakil"] is not None else None,
            "batas": [n[x] if x is not None else None for x in s["batas"]],
            "hidup": {n[p]: h for p, h in enumerate(s["hidup"])}, "dek": len(s["dek"]), "buangan": len(s["buangan"]),
            "sudah_pilih": [n[p] for p in s["suara"]] if s["fase"] == "pilih" else [],
            "riwayat": s["riwayat"][-30:], "kuasa_papan": [NAMA_KUASA.get(x) if x else None for x in kuasa],
            "kuasa": s["kuasa"], "boleh_wakil": [n[p] for p in self._boleh_wakil(s)] if s["fase"] == "calon" else [],
            "pemenang": s["pemenang"], "sebab": s["sebab"], "veto_bisa": s["korup"] >= 5 and not s.get("veto_ditolak"),
            "terselidik": [n[p] for p in s["terselidik"]],
        }
        if semua:
            v["peran"] = {n[p]: NAMA_PERAN[r] for p, r in enumerate(s["peran"])}
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        n = s["names"]
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": n[p], "peran_saya": NAMA_PERAN[s["peran"][p]],
                  "kenal": {n[q]: NAMA_PERAN[r] for q, r in self._kenal(s, p).items()}, "rahasia": s["rahasia"][p]})
        if s["fase"] == "ketua_buang" and p == s["ketua"]:
            v["tangan"] = s["tangan"]
        if s["fase"] == "wakil_buang" and p == s["wakil"]:
            v["tangan"] = s["tangan"]
        if s["fase"] == "kuasa" and p == s["ketua"] and s["kuasa"] == "intip":
            v["intip"] = s["dek"][:3]
        return v

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if s["pemenang"] or p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        f = s["fase"]
        if f == "calon":
            t = as_int(a.get("wakil") if isinstance(a, dict) else a, "calon wakil")
            if t not in self._boleh_wakil(s):
                raise ActionError("Pemain itu tidak boleh dicalonkan jadi wakil.")
            return {"wakil": t}
        if f == "pilih":
            if a not in ("ya", "tidak"):
                raise ActionError("Pilih ya atau tidak.")
            return a
        if f in ("ketua_buang", "wakil_buang"):
            if f == "wakil_buang" and isinstance(a, dict) and a.get("veto"):
                if s["korup"] < 5:
                    raise ActionError("Veto baru bisa setelah 5 kebijakan korup.")
                if s.get("veto_ditolak"):
                    raise ActionError("Ketua sudah menolak veto: pilih kartu yang dibuang.")
                return {"veto": True}
            i = as_int(a.get("buang") if isinstance(a, dict) else a, "nomor kartu")
            if not 0 <= i < len(s["tangan"]):
                raise ActionError("Pilih salah satu kartu di tanganmu.")
            return {"buang": i}
        if f == "veto":
            if a not in ("setuju", "tolak"):
                raise ActionError("Setuju atau tolak veto?")
            return a
        if f == "kuasa":
            if s["kuasa"] == "intip":
                return "ok"
            t = as_int(a.get("sasaran") if isinstance(a, dict) else a, "sasaran")
            if t == p or not 0 <= t < len(s["names"]) or not s["hidup"][t]:
                raise ActionError("Pilih pemain lain yang masih ada.")
            if s["kuasa"] == "selidik" and t in s["terselidik"]:
                raise ActionError("Pemain itu sudah pernah diselidiki.")
            return {"sasaran": t}
        raise ActionError("Game sudah selesai.")

    def default(self, s, p):
        f = s["fase"]
        if f == "calon":
            return {"wakil": self._boleh_wakil(s)[0]}
        if f == "pilih":
            return "tidak"
        if f in ("ketua_buang", "wakil_buang"):
            return {"buang": 0}
        if f == "veto":
            return "tolak"
        if s["kuasa"] == "intip":
            return "ok"
        calon = [q for q in self._hidup(s) if q != p and not (s["kuasa"] == "selidik" and q in s["terselidik"])]
        return {"sasaran": calon[0]}

    def _log(self, s, ev, jenis: str, teks: str, **data):
        s["riwayat"].append(teks)
        ev.append({"jenis": jenis, "teks": teks, **data})

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        f = s["fase"]
        k = s["ketua"]
        if f == "calon":
            s["wakil"] = actions[k]["wakil"]
            s["suara"] = {}
            s["fase"] = "pilih"
            self._log(s, ev, "dw_calon", f"Ketua {n[k]} mencalonkan {n[s['wakil']]} sebagai wakil")
        elif f == "pilih":
            s["suara"] = dict(actions)
            ya = [n[p] for p, x in sorted(actions.items()) if x == "ya"]
            tidak = [n[p] for p, x in sorted(actions.items()) if x == "tidak"]
            lolos = len(ya) > len(tidak)
            self._log(s, ev, "dw_suara", f"Suara {len(ya)} ya – {len(tidak)} tidak: pasangan {n[k]} & {n[s['wakil']]} "
                      + ("TERPILIH" if lolos else "gagal"), ya=ya, tidak=tidak, lolos=lolos)
            s["suara"] = {}
            if lolos:
                s["gagal"] = 0
                s["batas"] = [k, s["wakil"]]
                if s["korup"] >= 3 and s["peran"][s["wakil"]] == BOS:
                    self._akhir(s, SINDIKAT, "bos_wakil", ev)
                else:
                    s["tangan"], s["veto_ditolak"] = self._ambil(s, 3), False
                    s["fase"] = "ketua_buang"
            else:
                self._gagal(s, ev)
        elif f == "ketua_buang":
            i = actions[k]["buang"]
            s["buangan"].append(s["tangan"].pop(i))
            s["fase"] = "wakil_buang"
            self._log(s, ev, "dw_info", f"Ketua {n[k]} menyerahkan 2 kartu ke wakil {n[s['wakil']]}")
        elif f == "wakil_buang":
            a = actions[s["wakil"]]
            if a.get("veto"):
                s["fase"] = "veto"
                self._log(s, ev, "dw_veto", f"Wakil {n[s['wakil']]} mengusulkan VETO")
            else:
                s["buangan"].append(s["tangan"].pop(a["buang"]))
                self._sahkan(s, s["tangan"].pop(), False, ev)
        elif f == "veto":
            if actions[k] == "setuju":
                s["buangan"] += s["tangan"]
                s["tangan"] = []
                self._log(s, ev, "dw_veto", f"Ketua {n[k]} setuju veto: kedua kartu dibuang")
                self._gagal(s, ev)
            else:
                s["veto_ditolak"] = True
                s["fase"] = "wakil_buang"
                self._log(s, ev, "dw_veto", f"Ketua {n[k]} menolak veto")
        elif f == "kuasa":
            self._kuasa(s, actions[k], ev)
        s["langkah"] += 1
        return ev

    def _gagal(self, s, ev):
        s["gagal"] += 1
        if s["gagal"] >= 3:
            s["gagal"] = 0
            s["batas"] = [None, None]
            kartu = self._ambil(s, 1)[0]
            self._log(s, ev, "dw_info", "Tiga kali gagal: kebijakan teratas langsung disahkan")
            self._sahkan(s, kartu, True, ev)
            return
        self._ketua_berikut(s)

    def _sahkan(self, s, kartu: str, kacau: bool, ev):
        if not kacau and s["wakil"] is not None:
            s.setdefault("pemerintah", []).append({"ketua": s["ketua"], "wakil": s["wakil"], "kartu": kartu})
        s["tangan"] = []
        if kartu == BERSIH:
            s["bersih"] += 1
        else:
            s["korup"] += 1
        self._log(s, ev, "dw_kebijakan", f"Kebijakan {'BERSIH' if kartu == BERSIH else 'KORUP'} disahkan "
                  f"({s['bersih']} bersih, {s['korup']} korup)", kartu=kartu, kacau=kacau)
        if s["bersih"] >= 5:
            self._akhir(s, JUJUR, "bersih", ev)
            return
        if s["korup"] >= 6:
            self._akhir(s, SINDIKAT, "korup", ev)
            return
        kuasa = KUASA[s["ukuran"]][s["korup"] - 1] if kartu == KORUP and not kacau else None
        if kuasa:
            s["kuasa"], s["fase"] = kuasa, "kuasa"
            if kuasa == "intip" and len(s["dek"]) < 3:          # kocok dulu supaya yang diintip = 3 kartu berikutnya
                s["dek"] += s["buangan"]
                s["buangan"] = []
                s["kocok"] += 1
                rng(s, "dek", s["kocok"]).shuffle(s["dek"])
            self._log(s, ev, "dw_info", f"Ketua {s['names'][s['ketua']]} mendapat kuasa: {NAMA_KUASA[kuasa]}")
            return
        self._ketua_berikut(s)

    def _kuasa(self, s, a, ev):
        n = s["names"]
        k = s["ketua"]
        jenis = s["kuasa"]
        s["kuasa"] = None
        if jenis == "intip":
            s["rahasia"][k].append("Kamu mengintip 3 kartu teratas")
            self._log(s, ev, "dw_kuasa", f"Ketua {n[k]} mengintip 3 kartu teratas")
        elif jenis == "selidik":
            t = a["sasaran"]
            s["terselidik"].append(t)
            pihak = "Jujur" if s["peran"][t] == JUJUR else "Sindikat"
            s.setdefault("selidik_hasil", {}).setdefault(str(k), {})[str(t)] = JUJUR if s["peran"][t] == JUJUR else SINDIKAT
            s["rahasia"][k].append(f"{n[t]} adalah pihak {pihak}")
            self._log(s, ev, "dw_kuasa", f"Ketua {n[k]} menyelidiki kesetiaan {n[t]}")
        elif jenis == "tunjuk":
            t = a["sasaran"]
            self._log(s, ev, "dw_kuasa", f"Ketua {n[k]} menunjuk {n[t]} sebagai ketua berikutnya")
            s["kembali"] = k
            s["ketua"], s["wakil"], s["fase"] = t, None, "calon"
            return
        elif jenis == "penjara":
            t = a["sasaran"]
            s["hidup"][t] = False
            self._log(s, ev, "dw_kuasa", f"Ketua {n[k]} memenjarakan {n[t]}")
            if s["peran"][t] == BOS:
                self._akhir(s, JUJUR, "bos_dipenjara", ev)
                return
        self._ketua_berikut(s)

    def _ketua_berikut(self, s):
        dasar = s["kembali"] if s["kembali"] is not None else s["ketua"]
        s["kembali"] = None
        k = len(s["names"])
        q = (dasar + 1) % k
        while not s["hidup"][q]:
            q = (q + 1) % k
        s["ketua"], s["wakil"], s["fase"] = q, None, "calon"

    def _akhir(self, s, pihak: str, sebab: str, ev):
        s["pemenang"], s["sebab"], s["fase"] = pihak, sebab, "selesai"
        ev.append({"jenis": "dw_akhir", "pihak": pihak, "sebab": sebab,
                   "peran": {s["names"][p]: NAMA_PERAN[r] for p, r in enumerate(s["peran"])}})

    def reveal(self, s):
        return {"peran": {s["names"][p]: NAMA_PERAN[r] for p, r in enumerate(s["peran"])}}

    # ------------------------------------------------------------ bot
    def bot_library(self, s, p, obs):
        n = len(s["names"])
        kenal = self._kenal(s, p)
        selidik = {int(k): v for k, v in s.get("selidik_hasil", {}).get(str(p), {}).items()}
        saya_jujur = s["peran"][p] == JUJUR

        def _q(q):
            q = as_int(q, "kursi")
            if not 0 <= q < n:
                raise ActionError(f"tidak ada kursi nomor {q}")
            return q

        def pihak_saya():
            return s["peran"][p]

        def kawan():
            if saya_jujur:
                return sorted(q for q, v in selidik.items() if v == JUJUR)
            return sorted(kenal)

        def lawan_pasti():
            if saya_jujur:
                return sorted(q for q, v in selidik.items() if v == SINDIKAT)
            if kenal:
                return [q for q in range(n) if q != p and q not in kenal]
            return []

        def bos():
            if s["peran"][p] == BOS:
                return p
            return next((q for q, r in kenal.items() if r == BOS), None)

        def curiga(q):
            q = _q(q)
            if q in kawan() or q == p:
                return -100
            if q in lawan_pasti():
                return 100
            skor = 0
            for g in s.get("pemerintah", []):
                if q in (g["ketua"], g["wakil"]):
                    skor += 2 if g["kartu"] == KORUP else -1
            return skor

        return {"pihak_saya": pihak_saya, "ketua": lambda: s["ketua"], "wakil": lambda: s["wakil"],
                "boleh_wakil": lambda: self._boleh_wakil(s), "hidup": lambda: self._hidup(s), "kawan": kawan,
                "lawan_pasti": lawan_pasti, "bos": bos, "curiga": curiga}
