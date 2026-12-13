"""Diplomasi Nusantara (ala Diplomacy): kerajaan-kerajaan Nusantara menulis perintah pasukan & armada secara serentak.
Tidak ada dadu: kekuatan hanya dari dukungan. Negosiasi, beraliansi, dan berkhianat (lewat Discord)!

Penyederhanaan dari aturan Diplomacy: tidak ada konvoi (pasukan menyeberang lewat selat), unit yang terusir langsung bubar."""
from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

# ID:Nama:jenis(darat/pantai/laut):pusat(1/0):x:y
_PROV = """
ACE:Aceh:pantai:1:5:8 MED:Medan:pantai:1:13:13 MIN:Minangkabau:pantai:1:10:23 JAM:Jambi:pantai:0:20:21
BKL:Bengkulu:pantai:0:14:32 PLB:Palembang:pantai:1:24:29 LMP:Lampung:pantai:1:22:39 BTN:Banten:pantai:1:27:45
SND:Sunda:pantai:0:30:53 DMK:Demak:pantai:1:37:42 MTR:Mataram:pantai:1:40:52 TRW:Trowulan:pantai:1:49:51
SBY:Surabaya:pantai:1:47:42 BLB:Blambangan:pantai:0:56:47 BAL:Bali:pantai:1:63:51 LOM:Lombok:pantai:0:69:52
SMB:Sumbawa:pantai:0:75:53 PNT:Pontianak:pantai:1:38:19 BRN:Brunei:pantai:1:47:6 PDL:Pedalaman:darat:0:46:17
KUT:Kutai:pantai:1:57:18 BJR:Banjar:pantai:1:50:27 MND:Manado:pantai:1:74:12 TRJ:Toraja:darat:0:67:25
BON:Bone:pantai:1:73:33 GOW:Gowa:pantai:1:64:38 TRN:Ternate:pantai:1:82:14 TDR:Tidore:pantai:1:85:22
AMB:Ambon:pantai:1:83:33 BND:Banda:pantai:1:89:41 PAP:Papua:pantai:1:95:28 SHB:Samudra_Hindia_Barat:laut:0:6:52
SMK:Selat_Malaka:laut:0:21:9 LNT:Laut_Natuna:laut:0:32:9 LJW:Laut_Jawa:laut:0:39:34
SHS:Samudra_Hindia_Selatan:laut:0:46:61 SMS:Selat_Makassar:laut:0:59:27 LSL:Laut_Sulawesi:laut:0:63:8
LFL:Laut_Flores:laut:0:73:44 LBD:Laut_Banda:laut:0:82:45 LMK:Laut_Maluku:laut:0:77:24 LAF:Laut_Arafura:laut:0:92:50
LPS:Samudra_Pasifik:laut:0:93:7
"""
# A-B:jenis  (k = darat & laut menyusuri pantai, d = darat saja, s = selat (keduanya), l = laut saja)
_SISI = """
ACE-MED:k ACE-MIN:d MED-MIN:d MED-JAM:k MIN-JAM:d MIN-BKL:k JAM-BKL:d JAM-PLB:k BKL-PLB:d BKL-LMP:k PLB-LMP:k
LMP-BTN:s BTN-SND:d BTN-DMK:k SND-DMK:d SND-MTR:k DMK-MTR:d DMK-SBY:k DMK-TRW:d MTR-TRW:k TRW-SBY:d TRW-BLB:k
SBY-BLB:k BLB-BAL:s BAL-LOM:s LOM-SMB:s PNT-BRN:k PNT-PDL:d PNT-BJR:k BRN-PDL:d BRN-KUT:k PDL-KUT:d PDL-BJR:d
KUT-BJR:k PLB-PNT:s SBY-BJR:s BJR-GOW:s SMB-GOW:s MND-TRJ:d MND-BON:k TRJ-GOW:d TRJ-BON:d GOW-BON:k MND-TRN:s TRN-TDR:s TDR-AMB:s AMB-BND:s BND-PAP:s
SHB-ACE:l SHB-MIN:l SHB-BKL:l SHB-LMP:l SMK-ACE:l SMK-MED:l SMK-JAM:l LNT-JAM:l LNT-PLB:l LNT-PNT:l LNT-BRN:l
LJW-PLB:l LJW-LMP:l LJW-BTN:l LJW-DMK:l LJW-SBY:l LJW-BJR:l SHS-BTN:l SHS-SND:l SHS-MTR:l SHS-TRW:l
SHS-BLB:l SHS-BAL:l SHS-LOM:l SHS-SMB:l SMS-KUT:l SMS-BJR:l SMS-GOW:l LSL-BRN:l LSL-KUT:l LSL-MND:l LFL-BAL:l
LFL-LOM:l LFL-SMB:l LFL-GOW:l LFL-BON:l LBD-SMB:l LBD-BON:l LBD-AMB:l LBD-BND:l LMK-MND:l LMK-BON:l LMK-TRN:l
LMK-TDR:l LMK-AMB:l LAF-BND:l LAF-PAP:l LPS-TRN:l LPS-TDR:l LPS-PAP:l
SHB-SHS:l SMK-LNT:l LNT-LJW:l LNT-LSL:l LJW-SMS:l LJW-LFL:l SMS-LSL:l SMS-LFL:l LSL-LMK:l
LSL-LPS:l LFL-LBD:l LBD-LMK:l LBD-LAF:l LMK-LPS:l
"""
PROV: dict[str, dict[str, Any]] = {}
for _t in _PROV.split():
    _i, _n, _j, _p, _x, _y = _t.split(":")
    PROV[_i] = {"nama": _n.replace("_", " "), "jenis": _j, "pusat": _p == "1", "x": int(_x), "y": int(_y)}
SISI: dict[tuple[str, str], str] = {}
for _t in _SISI.split():
    _ab, _j = _t.split(":")
    _a, _b = _ab.split("-")
    SISI[(_a, _b)] = SISI[(_b, _a)] = _j

KERAJAAN = {  # nama: (warna, [(provinsi, jenis unit)])
    "Majapahit": ("#c0392b", [("SBY", "F"), ("TRW", "A")]),
    "Sriwijaya": ("#d68910", [("PLB", "F"), ("LMP", "A")]),
    "Gowa": ("#1f8a70", [("GOW", "F"), ("BON", "A")]),
    "Kutai": ("#7d3c98", [("KUT", "F"), ("BJR", "A")]),
    "Ternate": ("#2471a3", [("TRN", "F"), ("TDR", "A")]),
    "Aceh": ("#196f3d", [("ACE", "F"), ("MED", "A")]),
    "Mataram": ("#6e2c00", [("DMK", "F"), ("MTR", "A")]),
}
URUT_KERAJAAN = list(KERAJAAN)
TOTAL_PUSAT = sum(1 for p in PROV.values() if p["pusat"])
MUSIM = ["Musim Barat", "Musim Timur"]


def bisa_gerak(t: str, a: str, b: str) -> bool:
    j = SISI.get((a, b))
    if j is None:
        return False
    if t == "A":
        return j in ("k", "d", "s") and PROV[b]["jenis"] != "laut"
    return j in ("k", "s", "l") and PROV[b]["jenis"] != "darat"


class DiplomasiNusantara(Game):
    id = "diplomasi"
    nama = "Diplomasi Nusantara"
    ringkas = ("Kerajaan-kerajaan Nusantara berebut pusat logistik. Semua menulis perintah serentak, tanpa dadu: menang "
               "hanya lewat dukungan, aliansi, dan pengkhianatan.")
    kategori = "simultan"
    min_pemain = 2
    max_pemain = 7
    bot = True
    timer = 180
    jeda_pada, jeda_hasil = ("dp_hasil",), 5.0
    label_skor = "Pusat logistik"
    settings = [
        Setting("tahun", "Batas tahun", "int", 8, 2, 30, ket="Kalau belum ada yang menguasai mayoritas pusat logistik, "
                                                             "pusat terbanyak menang."),
    ]
    aturan = f"""
**Tujuan:** kuasai **mayoritas pusat logistik** (⭐ {TOTAL_PUSAT // 2 + 1} dari {TOTAL_PUSAT}), atau terbanyak saat batas tahun.

**Unit:** pasukan (**P**) di darat & pantai, kapal/armada (**K**) di laut & pantai. Pasukan menyeberang antarpulau lewat
**selat** (garis titik-titik di peta); tidak ada konvoi.

**Tiap musim semua menulis perintah sekaligus** (tidak ada giliran):
- **Tahan** di tempat, **Gerak** ke wilayah tetangga, atau **Dukung** unit lain (yang bergerak atau bertahan).
- Kekuatan = 1 + dukungan yang sah. Yang terkuat masuk; kekuatan sama = semua terpental. Unit yang terusir **bubar**.
- Dukungan **putus** kalau unit pendukung diserang dari wilayah lain.
- Unit sendiri tidak bisa mengusir unit sendiri.

**Akhir Musim Timur:** pusat logistik jadi milik yang menempatinya. Jumlah unit disesuaikan dengan jumlah pusat: bangun unit
baru di pusat asal yang kosong, atau bubarkan unit.

*Negosiasi lewat Discord. Tidak ada janji yang mengikat!*
"""
    format_aksi = """`{"perintah": [{"u": "SBY", "o": "gerak", "ke": "LJW"}, {"u": "TRW", "o": "dukung", "a": "DMK", "ke": "MTR"}]}`,
penyesuaian: `{"bangun": [["SBY", "F"]]}` atau `{"bubar": ["TRW"]}` (di API: A = pasukan, F = kapal)."""
    format_info = """```
{ "fase": "perintah" | "bangun", "tahun": 2, "musim": "Musim Barat",
  "unit": {"SBY": {"p": "Ani", "t": "F", "kerajaan": "Majapahit"}, ...},   # A = pasukan, F = kapal
  "milik": {"SBY": "Ani", "BAL": None, ...},                               # pemilik pusat logistik
  "unit_saya": ["SBY", "TRW"], "bangun_di": ["SBY"], "sesuai": {"Ani": 1},  # +n boleh bangun, −n harus bubar
  "prov": {"SBY": {"nama": "Surabaya", "jenis": "pantai", "pusat": true}, ...} }
```"""
    lib_docs = [
        {"nama": "tujuan", "jenis": "fungsi", "tanda": "tujuan(prov)", "ket": "Wilayah yang bisa dicapai unit di `prov` dalam satu gerak."},
        {"nama": "jarak_pusat", "jenis": "fungsi", "tanda": "jarak_pusat(prov, sasaran)",
         "ket": 'Langkah terdekat unit di `prov` ke pusat logistik: sasaran "netral", "lawan", atau "bukan_milik" (netral + lawan).'},
        {"nama": "perintah_saran", "jenis": "fungsi", "tanda": "perintah_saran(gaya)",
         "ket": 'Daftar perintah lengkap untuk semua unitmu. gaya: "ekspansi" (rebut pusat terdekat), "bertahan" (jaga pusat sendiri, '
                'rebut yang netral), "serang" (kejar pusat pemain terkuat). Unit yang bergerak ke sasaran yang sama saling mendukung.'},
        {"nama": "bangun_saran", "jenis": "fungsi", "tanda": "bangun_saran()", "ket": 'Aksi penyesuaian yang disarankan: {"bangun": [...]} atau {"bubar": [...]}.'},
        {"nama": "ancaman", "jenis": "fungsi", "tanda": "ancaman(prov)", "ket": "Banyaknya unit lawan yang bisa masuk ke `prov` musim ini."},
    ]
    templates = [
        {"id": "ekspansi", "nama": "Ekspansi", "ket": "Kirim tiap unit ke pusat logistik terdekat yang belum dimiliki (netral atau lawan).",
         "kode": '''
def aksi():
    if info()["fase"] == "bangun":
        return bangun_saran()
    return {"perintah": perintah_saran("ekspansi")}
'''},
        {"id": "bertahan", "nama": "Bertahan", "ket": "Jaga pusat sendiri yang terancam, rebut pusat netral, tidak menyerang lawan duluan.",
         "kode": '''
def aksi():
    if info()["fase"] == "bangun":
        return bangun_saran()
    return {"perintah": perintah_saran("bertahan")}
'''},
        {"id": "serang", "nama": "Penyerang", "ket": "Kejar pusat logistik milik pemain terkuat (selain dirinya), dengan dukungan antarunit.",
         "kode": '''
def aksi():
    if info()["fase"] == "bangun":
        return bangun_saran()
    if info()["tahun"] == 1 and info()["musim"] == "Musim Barat":
        return {"perintah": perintah_saran("ekspansi")}
    return {"perintah": perintah_saran("serang")}
'''},
    ]

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg}
        kerajaan = URUT_KERAJAAN[:n]
        rng(s, "kerajaan").shuffle(kerajaan)
        unit: dict[str, dict[str, Any]] = {}
        milik: dict[str, int | None] = {k: None for k, v in PROV.items() if v["pusat"]}
        asal: dict[str, int] = {}
        for p, kj in enumerate(kerajaan):
            for prov, t in KERAJAAN[kj][1]:
                unit[prov] = {"p": p, "t": t}
                milik[prov] = p
                asal[prov] = p
        s.update({"kerajaan": kerajaan, "unit": unit, "milik": milik, "asal": asal, "tahun": 1, "musim": 0,
                  "fase": "perintah", "hasil": None, "riwayat": [], "langkah": 0, "selesai": False, "pemenang": None,
                  "sesuai": {}})
        return s

    # ------------------------------------------------------------ bantuan
    def _jumlah_pusat(self, s, p) -> int:
        return sum(1 for x in s["milik"].values() if x == p)

    def _unit_milik(self, s, p) -> list[str]:
        return sorted(k for k, u in s["unit"].items() if u["p"] == p)

    def _penyesuaian(self, s) -> dict[int, int]:
        out = {}
        for p in range(len(s["names"])):
            d = self._jumlah_pusat(s, p) - len(self._unit_milik(s, p))
            if d > 0:
                kosong = [k for k, x in s["asal"].items() if x == p and s["milik"][k] == p and k not in s["unit"]]
                d = min(d, len(kosong))
            if d:
                out[p] = d
        return out

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        if s["selesai"]:
            return []
        if s["fase"] == "bangun":
            return sorted(s["sesuai"])
        return [p for p in range(len(s["names"])) if self._unit_milik(s, p)]

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(self._jumlah_pusat(s, p)) for p in range(len(s["names"]))]

    def tiebreak(self, s):
        return [float(len(self._unit_milik(s, p))) for p in range(len(s["names"]))]

    # ------------------------------------------------------------ tampilan
    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        return {
            "prov": PROV, "sisi": [[a, b, j] for (a, b), j in SISI.items() if a < b],
            "unit": {k: {"p": n[u["p"]], "t": u["t"], "kerajaan": s["kerajaan"][u["p"]]} for k, u in s["unit"].items()},
            "milik": {k: (n[x] if x is not None else None) for k, x in s["milik"].items()},
            "kerajaan": {n[p]: {"nama": kj, "warna": KERAJAAN[kj][0], "pusat": self._jumlah_pusat(s, p),
                                "unit": len(self._unit_milik(s, p))} for p, kj in enumerate(s["kerajaan"])},
            "tahun": s["tahun"], "musim": MUSIM[s["musim"]], "fase": s["fase"], "langkah": s["langkah"],
            "hasil": s["hasil"], "riwayat": s["riwayat"][-20:], "target": TOTAL_PUSAT // 2 + 1, "total_pusat": TOTAL_PUSAT,
            "batas_tahun": s["cfg"]["tahun"], "pemenang": [n[p] for p in s["pemenang"]] if s["pemenang"] else None,
            "sesuai": {n[p]: d for p, d in s["sesuai"].items()},
        }

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p], "kerajaan_saya": s["kerajaan"][p],
                  "unit_saya": self._unit_milik(s, p)})
        if s["fase"] == "bangun" and p in s["sesuai"]:
            v["bangun_di"] = [k for k, x in s["asal"].items() if x == p and s["milik"][k] == p and k not in s["unit"]]
        return v

    # ------------------------------------------------------------ validasi
    def validate(self, s, p, a):
        if s["selesai"] or p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa objek.")
        if s["fase"] == "bangun":
            d = s["sesuai"][p]
            if d > 0:
                daftar = a.get("bangun") or []
                if not isinstance(daftar, list) or len(daftar) > d:
                    raise ActionError(f"Kamu boleh membangun paling banyak {d} unit.")
                boleh = set(self.observe(s, p)["bangun_di"])
                out, pakai = [], set()
                for x in daftar:
                    if not isinstance(x, (list, tuple)) or len(x) != 2 or x[0] not in boleh or x[0] in pakai or x[1] not in ("A", "F"):
                        raise ActionError("Bangun di pusat asalmu yang kosong: [provinsi, \"A\" atau \"F\"].")
                    if x[1] == "F" and PROV[x[0]]["jenis"] == "darat":
                        raise ActionError("Armada tidak bisa dibangun di daratan.")
                    pakai.add(x[0])
                    out.append([x[0], x[1]])
                return {"bangun": out}
            daftar = a.get("bubar") or []
            milik = set(self._unit_milik(s, p))
            if not isinstance(daftar, list) or len(set(daftar)) != -d or not set(daftar) <= milik:
                raise ActionError(f"Pilih tepat {-d} unitmu untuk dibubarkan.")
            return {"bubar": sorted(daftar)}
        daftar = a.get("perintah") or []
        if not isinstance(daftar, list):
            raise ActionError("Format perintah salah.")
        milik = set(self._unit_milik(s, p))
        out: dict[str, dict[str, Any]] = {}
        for x in daftar:
            if not isinstance(x, dict) or x.get("u") not in milik:
                raise ActionError("Perintah harus untuk unitmu sendiri.")
            u, o = x["u"], x.get("o")
            t = s["unit"][u]["t"]
            if o == "tahan":
                out[u] = {"o": "tahan"}
            elif o == "gerak":
                ke = x.get("ke")
                if not isinstance(ke, str) or not bisa_gerak(t, u, ke):
                    raise ActionError(f"{PROV[u]['nama']}: unit itu tidak bisa bergerak ke {PROV.get(ke, {}).get('nama', ke)}.")
                out[u] = {"o": "gerak", "ke": ke}
            elif o == "dukung":
                sa, ke = x.get("a"), x.get("ke")
                if not isinstance(sa, str) or sa not in s["unit"] or sa == u:
                    raise ActionError(f"{PROV[u]['nama']}: pilih unit yang didukung.")
                tuju = ke if ke else sa
                if not isinstance(tuju, str) or tuju not in PROV or not bisa_gerak(t, u, tuju):
                    raise ActionError(f"{PROV[u]['nama']}: hanya bisa mendukung ke wilayah yang bisa dicapainya sendiri.")
                if ke and not bisa_gerak(s["unit"][sa]["t"], sa, ke):
                    raise ActionError(f"{PROV[u]['nama']}: unit di {PROV[sa]['nama']} tidak bisa bergerak ke {PROV[ke]['nama']}.")
                out[u] = {"o": "dukung", "a": sa, "ke": ke or None}
            else:
                raise ActionError("Perintah: tahan, gerak, atau dukung.")
        return {"perintah": out}

    def default(self, s, p):
        if s["fase"] == "bangun":
            d = s["sesuai"][p]
            return {"bangun": []} if d > 0 else {"bubar": self._unit_milik(s, p)[:-d]}
        return {"perintah": {}}

    # ------------------------------------------------------------ penyelesaian (adjudikasi)
    def selesaikan(self, s, perintah: dict[str, dict[str, Any]]) -> dict[str, Any]:
        unit = s["unit"]
        order = {u: perintah.get(u, {"o": "tahan"}) for u in unit}
        gerak = {u: o["ke"] for u, o in order.items() if o["o"] == "gerak"}
        # dukungan sah: unit yang didukung benar-benar melakukan perintah itu
        dukung: dict[str, dict[str, Any]] = {}
        for u, o in order.items():
            if o["o"] != "dukung":
                continue
            sa, ke = o["a"], o["ke"]
            if sa not in unit:
                continue
            if ke is None and sa in gerak:
                continue
            if ke is not None and gerak.get(sa) != ke:
                continue
            dukung[u] = o
        # dukungan putus kalau diserang dari wilayah lain oleh kerajaan lain
        putus = set()
        for u, o in dukung.items():
            arah = o["ke"] if o["ke"] else o["a"]
            for v, ke in gerak.items():
                if ke == u and v != arah and unit[v]["p"] != unit[u]["p"]:
                    putus.add(u)
        sah = {u: o for u, o in dukung.items() if u not in putus}
        kuat = {u: 1 + sum(1 for o in sah.values() if o["a"] == u and o["ke"] == ke) for u, ke in gerak.items()}
        tahan = {u: 1 + sum(1 for o in sah.values() if o["a"] == u and o["ke"] is None) for u in unit if u not in gerak}
        hasil: dict[str, bool | None] = {u: None for u in gerak}
        berubah = True
        while berubah:
            berubah = False
            for u, ke in gerak.items():
                if hasil[u] is not None:
                    continue
                saingan = [v for v, k2 in gerak.items() if k2 == ke and v != u]
                if any(kuat[v] >= kuat[u] for v in saingan):
                    hasil[u], berubah = False, True
                    continue
                if ke not in unit:
                    hasil[u], berubah = True, True
                    continue
                penghuni = ke
                sama = unit[penghuni]["p"] == unit[u]["p"]
                if penghuni not in gerak:
                    hasil[u], berubah = (kuat[u] > tahan[penghuni] and not sama), True
                elif gerak[penghuni] == u:                                   # saling serang
                    hasil[u], berubah = (kuat[u] > kuat[penghuni] and not sama), True
                elif hasil[penghuni] is True:
                    hasil[u], berubah = True, True
                elif hasil[penghuni] is False:
                    hasil[u], berubah = (kuat[u] > 1 and not sama), True
        for u in gerak:                                                      # sisa: putaran melingkar, semua berhasil
            if hasil[u] is None:
                hasil[u] = True
        terusir = [ke for u, ke in gerak.items() if hasil[u] and ke in unit and not (ke in gerak and hasil[ke])]
        return {"order": order, "hasil": hasil, "terusir": sorted(set(terusir)), "putus": sorted(putus),
                "sah": sorted(sah), "kuat": kuat}

    # ------------------------------------------------------------ jalannya game
    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        if s["fase"] == "bangun":
            for p, a in actions.items():
                for prov, t in a.get("bangun", []):
                    s["unit"][prov] = {"p": p, "t": t}
                for prov in a.get("bubar", []):
                    s["unit"].pop(prov, None)
            s["riwayat"].append(f"Tahun {s['tahun']}: penyesuaian unit selesai")
            s["sesuai"] = {}
            self._tahun_baru(s, ev)
            s["langkah"] += 1
            return ev
        perintah: dict[str, dict[str, Any]] = {}
        for p, a in actions.items():
            perintah.update(a["perintah"])
        r = self.selesaikan(s, perintah)
        lama = dict(s["unit"])
        baru: dict[str, dict[str, Any]] = {}
        for u, x in lama.items():
            if u in r["terusir"]:
                continue
            if u in r["hasil"] and r["hasil"][u]:
                baru[r["order"][u]["ke"]] = x
            else:
                baru[u] = x
        s["unit"] = baru
        rinci = []
        for u, o in sorted(r["order"].items()):
            pemilik = n[lama[u]["p"]]
            teks = {"tahan": "tahan", "gerak": f"→ {o.get('ke')}", "dukung": f"dukung {o.get('a')}" + (f"→{o['ke']}" if o.get("ke") else "")}[o["o"]]
            ok = {"gerak": bool(r["hasil"].get(u)), "dukung": u in r["sah"], "tahan": u not in r["terusir"]}[o["o"]]
            rinci.append({"u": u, "t": lama[u]["t"], "p": pemilik, "o": o["o"], "ke": o.get("ke"), "a": o.get("a"),
                          "teks": teks, "ok": ok, "putus": u in r["putus"], "terusir": u in r["terusir"]})
        label = f"Tahun {s['tahun']}, {MUSIM[s['musim']]}"
        s["hasil"] = {"label": label, "rinci": rinci, "terusir": r["terusir"]}
        s["riwayat"].append(f"{label}: {sum(1 for x in r['hasil'].values() if x)} gerakan berhasil"
                            + (f", terusir & bubar: {', '.join(r['terusir'])}" if r["terusir"] else ""))
        ev.append({"jenis": "dp_hasil", "label": label, "terusir": r["terusir"]})
        if s["musim"] == 0:
            s["musim"] = 1
        else:
            for prov in s["milik"]:
                if prov in s["unit"]:
                    s["milik"][prov] = s["unit"][prov]["p"]
            if not self._cek_akhir(s, ev):
                s["sesuai"] = self._penyesuaian(s)
                if s["sesuai"]:
                    s["fase"] = "bangun"
                else:
                    self._tahun_baru(s, ev)
        s["langkah"] += 1
        return ev

    def _tahun_baru(self, s, ev):
        if self._cek_akhir(s, ev):
            return
        s["tahun"] += 1
        s["musim"], s["fase"] = 0, "perintah"
        if s["tahun"] > s["cfg"]["tahun"]:
            self._akhir(s, ev, "batas tahun")

    def _cek_akhir(self, s, ev) -> bool:
        target = TOTAL_PUSAT // 2 + 1
        for p in range(len(s["names"])):
            if self._jumlah_pusat(s, p) >= target:
                self._akhir(s, ev, "mayoritas")
                return True
        hidup = [p for p in range(len(s["names"])) if self._unit_milik(s, p) or self._jumlah_pusat(s, p)]
        if len(hidup) <= 1:
            self._akhir(s, ev, "tinggal satu")
            return True
        return s["selesai"]

    def _akhir(self, s, ev, sebab: str):
        if s["selesai"]:
            return
        sk = self.scores(s)
        top = max(sk)
        s["pemenang"] = [p for p, x in enumerate(sk) if x == top]
        s["selesai"], s["fase"] = True, "selesai"
        s["riwayat"].append("Game selesai: " + ", ".join(s["names"][p] for p in s["pemenang"]) + f" ({sebab})")
        ev.append({"jenis": "dp_akhir", "pemenang": [s["names"][p] for p in s["pemenang"]], "sebab": sebab})

    # ------------------------------------------------------------ bot
    def _jarak(self, tipe: str, dari: str, sasaran: set[str]) -> tuple[int | None, str | None]:
        """BFS: (jarak, langkah pertama) ke wilayah mana pun di `sasaran`."""
        if dari in sasaran:
            return 0, None
        from collections import deque
        lihat = {dari}
        q = deque()
        for b in sorted(PROV):
            if bisa_gerak(tipe, dari, b):
                lihat.add(b)
                q.append((b, 1, b))
        while q:
            x, d, awal = q.popleft()
            if x in sasaran:
                return d, awal
            for b in sorted(PROV):
                if b not in lihat and bisa_gerak(tipe, x, b):
                    lihat.add(b)
                    q.append((b, d + 1, awal))
        return None, None

    def _sasaran(self, s, p, jenis: str) -> set[str]:
        out = set()
        for k, x in s["milik"].items():
            if jenis in ("netral", "bukan_milik") and x is None:
                out.add(k)
            if jenis in ("lawan", "bukan_milik") and x is not None and x != p:
                out.add(k)
        return out

    def _ancaman(self, s, p, prov: str) -> int:
        return sum(1 for k, u in s["unit"].items() if u["p"] != p and bisa_gerak(u["t"], k, prov))

    def perintah_saran(self, s, p, gaya: str) -> list[dict[str, Any]]:
        milik_saya = self._unit_milik(s, p)
        if gaya == "serang":
            lawan = [q for q in range(len(s["names"])) if q != p]
            kuat = max(lawan, key=lambda q: (self._jumlah_pusat(s, q), -q)) if lawan else None
            sasaran = {k for k, x in s["milik"].items() if x == kuat} | self._sasaran(s, p, "netral")
        elif gaya == "bertahan":
            sasaran = self._sasaran(s, p, "netral") or self._sasaran(s, p, "lawan")
        else:
            sasaran = self._sasaran(s, p, "bukan_milik")
        rencana: dict[str, str | None] = {}
        dipakai: dict[str, str] = {}
        for u in milik_saya:
            t = s["unit"][u]["t"]
            if gaya == "bertahan" and s["milik"].get(u) == p and self._ancaman(s, p, u) > 0:
                rencana[u] = None
                continue
            # langsung ke pusat sasaran yang bersebelahan
            dekat = [b for b in sorted(PROV) if b in sasaran and bisa_gerak(t, u, b)]
            ke = None
            if dekat:
                ke = min(dekat, key=lambda b: (b in dipakai, self._ancaman(s, p, b), b))
            else:
                _, ke = self._jarak(t, u, sasaran)
            if ke is not None and s["unit"].get(ke, {}).get("p") == p and ke not in rencana:
                ke = None                                         # jangan menabrak unit sendiri yang diam
            rencana[u] = ke
            if ke:
                dipakai.setdefault(ke, u)
        perintah = []
        for u in milik_saya:
            ke = rencana[u]
            if ke is None:
                perintah.append({"u": u, "o": "tahan"})
            elif dipakai.get(ke) != u:
                # unit kedua ke sasaran yang sama: dukung unit pertama kalau bisa, kalau tidak tahan
                utama = dipakai[ke]
                if bisa_gerak(s["unit"][u]["t"], u, ke):
                    perintah.append({"u": u, "o": "dukung", "a": utama, "ke": ke})
                else:
                    perintah.append({"u": u, "o": "tahan"})
            else:
                perintah.append({"u": u, "o": "gerak", "ke": ke})
        return perintah

    def bot_library(self, s, p, obs):
        def _prov(x):
            x = str(x)
            if x not in PROV:
                raise ActionError(f"wilayah {x} tidak dikenal")
            return x

        def tujuan(prov):
            prov = _prov(prov)
            u = s["unit"].get(prov)
            if u is None:
                return []
            return [b for b in sorted(PROV) if bisa_gerak(u["t"], prov, b)]

        def jarak_pusat(prov, sasaran="bukan_milik"):
            prov = _prov(prov)
            if sasaran not in ("netral", "lawan", "bukan_milik"):
                raise ActionError('sasaran: "netral", "lawan", atau "bukan_milik"')
            u = s["unit"].get(prov)
            return self._jarak(u["t"] if u else "A", prov, self._sasaran(s, p, sasaran))[0]

        def perintah_saran(gaya="ekspansi"):
            if gaya not in ("ekspansi", "bertahan", "serang"):
                raise ActionError('gaya: "ekspansi", "bertahan", atau "serang"')
            return self.perintah_saran(s, p, gaya)

        def bangun_saran():
            d = s["sesuai"].get(p, 0)
            if d > 0:
                kosong = [k for k, x in s["asal"].items() if x == p and s["milik"][k] == p and k not in s["unit"]]
                out = []
                for i, k in enumerate(sorted(kosong)[:d]):
                    out.append([k, "F" if PROV[k]["jenis"] == "pantai" and i % 2 == 1 else "A"])
                return {"bangun": out}
            if d < 0:
                unit = self._unit_milik(s, p)
                jauh = sorted(unit, key=lambda u: -(self._jarak(s["unit"][u]["t"], u, self._sasaran(s, p, "bukan_milik"))[0] or 99))
                return {"bubar": sorted(jauh[:-d])}
            return {"bangun": []}

        def ancaman(prov):
            return self._ancaman(s, p, _prov(prov))

        return {"tujuan": tujuan, "jarak_pusat": jarak_pusat, "perintah_saran": perintah_saran, "bangun_saran": bangun_saran,
                "ancaman": ancaman}
