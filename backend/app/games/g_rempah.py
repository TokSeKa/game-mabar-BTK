"""Pulau Rempah (ala Catan): kumpulkan bahan dari pulau heksagon, bangun jalan, desa, dan kota, tukar-menukar dengan
pemain lain, dan jadi yang pertama mencapai 10 poin."""
from __future__ import annotations

import math
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

BAHAN = ["kayu", "bata", "rempah", "padi", "bijih"]
EMOJI = {"kayu": "🌲", "bata": "🧱", "rempah": "🌿", "padi": "🌾", "bijih": "⛰️", "gurun": "🏜️"}
BIAYA = {"jalan": {"kayu": 1, "bata": 1}, "desa": {"kayu": 1, "bata": 1, "rempah": 1, "padi": 1},
         "kota": {"padi": 2, "bijih": 3}, "kartu": {"rempah": 1, "padi": 1, "bijih": 1}}
STOK = {"jalan": 15, "desa": 5, "kota": 4}
KARTU = ["ksatria"] * 14 + ["poin"] * 5 + ["jalan"] * 2 + ["panen"] * 2 + ["monopoli"] * 2
NAMA_KARTU = {"ksatria": "Ksatria", "poin": "Poin kemenangan", "jalan": "Bangun 2 jalan", "panen": "Panen raya",
              "monopoli": "Monopoli"}

# ------------------------------------------------------------------ geometri papan (heksagon runcing, radius 2)
HEKS = [(q, r) for r in range(-2, 3) for q in range(-2, 3) if abs(q + r) <= 2]


def _pusat(q, r):
    return math.sqrt(3) * (q + r / 2), 1.5 * r


def _bangun_geometri():
    simpul: dict[tuple[float, float], int] = {}
    sxy: list[tuple[float, float]] = []
    heks_simpul = []
    for q, r in HEKS:
        x, y = _pusat(q, r)
        ids = []
        for k in range(6):
            a = math.radians(60 * k - 30)
            key = (round(x + math.cos(a), 3) + 0.0, round(y + math.sin(a), 3) + 0.0)
            if key not in simpul:
                simpul[key] = len(sxy)
                sxy.append(key)
            ids.append(simpul[key])
        heks_simpul.append(ids)
    sisi: dict[tuple[int, int], int] = {}
    sisi_heks: dict[int, list[int]] = {}
    for h, ids in enumerate(heks_simpul):
        for k in range(6):
            a, b = sorted((ids[k], ids[(k + 1) % 6]))
            e = sisi.setdefault((a, b), len(sisi))
            sisi_heks.setdefault(e, []).append(h)
    ujung = [None] * len(sisi)
    for (a, b), e in sisi.items():
        ujung[e] = (a, b)
    simpul_sisi: list[list[int]] = [[] for _ in sxy]
    for e, (a, b) in enumerate(ujung):
        simpul_sisi[a].append(e)
        simpul_sisi[b].append(e)
    simpul_heks: list[list[int]] = [[] for _ in sxy]
    for h, ids in enumerate(heks_simpul):
        for v in ids:
            simpul_heks[v].append(h)
    tepi = [e for e, hs in sisi_heks.items() if len(hs) == 1]

    def sudut_tengah(e):
        (x1, y1), (x2, y2) = sxy[ujung[e][0]], sxy[ujung[e][1]]
        return math.atan2((y1 + y2) / 2, (x1 + x2) / 2)
    tepi.sort(key=sudut_tengah)
    return sxy, heks_simpul, ujung, simpul_sisi, simpul_heks, tepi


SXY, HEKS_SIMPUL, UJUNG, SIMPUL_SISI, SIMPUL_HEKS, TEPI = _bangun_geometri()
TETANGGA_HEKS = [[j for j, (q2, r2) in enumerate(HEKS) if (q2 - q, r2 - r) in
                  ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))] for q, r in HEKS]


class PulauRempah(Game):
    id = "rempah"
    nama = "Pulau Rempah"
    ringkas = ("Bangun desa & kota di pulau heksagon, kumpulkan kayu, bata, rempah, padi, dan bijih, lalu tukar-menukar "
               "dengan pemain lain. Yang pertama mencapai 10 poin menang.")
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 4
    bot = True
    timer = 90
    label_skor = "Poin"
    settings = [
        Setting("target", "Poin untuk menang", "int", 10, 5, 15),
    ]
    aturan = """
**Tujuan:** pertama mencapai **10 poin**. Desa 1 poin, kota 2, jalan terpanjang (5+) 2, pasukan terbesar (3+ ksatria) 2,
kartu poin 1.

**Awal:** tiap pemain memasang 2 desa + 2 jalan (urutan maju lalu mundur). Desa kedua langsung memberi bahan dari heksagon
di sekitarnya. Desa tidak boleh bersebelahan dengan desa lain.

**Giliranmu:** lempar 2 dadu; tiap heksagon bernomor itu memberi bahan ke desa (1) dan kota (2) di sudutnya. Lalu boleh:
- **Bangun:** jalan 🌲🧱 · desa 🌲🧱🌿🌾 · kota 🌾🌾⛰️⛰️⛰️ · kartu 🌿🌾⛰️.
- **Tukar dengan bank** 4:1 (pelabuhan 3:1 atau 2:1 kalau desamu di pelabuhan).
- **Tawarkan tukar ke pemain lain** (negosiasi di Discord, lalu tawaran diterima/ditolak di sini).
- **Mainkan 1 kartu**: Ksatria (pindah perampok & curi), Bangun 2 jalan, Panen raya (ambil 2 bahan), Monopoli.

**Angka 7:** pemain dengan lebih dari 7 kartu otomatis membuang separuhnya (yang paling banyak); pelempar memindahkan
**perampok** (heksagonnya berhenti berproduksi) dan mencuri 1 kartu dari pemilik bangunan di sana.
"""
    format_aksi = """Lihat tombol di layar. Contoh: `{"desa": 12}`, `{"jalan": 30}`, `"lempar"`, `{"bangun": "kota", "di": 12}`,
`{"bank": {"beri": "kayu", "minta": "bijih"}}`, `{"tawar": {"beri": {"kayu": 1}, "minta": {"padi": 1}}}`, `"selesai"`."""
    format_info = """```
{ "fase": "setup_desa" | "setup_jalan" | "awal" | "utama" | "perampok" | "tawaran", "giliran": "Ani", "dadu": [3, 4],
  "bahan": {"kayu": 2, "bata": 1, "rempah": 0, "padi": 3, "bijih": 1}, "poin_saya": 4, "target": 10,
  "sah": {"jalan": [12, 30], "desa": [7], "kota": [3]},       # tempat yang boleh dibangun (saat giliranmu)
  "kartu_saya": [{"k": "ksatria", "baru": false}, ...], "rasio": {"kayu": 4, ...},
  "heks": [{"bahan": "kayu", "angka": 8}, ...], "perampok": 9, "tawaran": {"oleh": "Budi", "beri": {...}, "minta": {...}} }
```"""
    lib_docs = [
        {"nama": "nilai_simpul", "jenis": "fungsi", "tanda": "nilai_simpul(v)",
         "ket": "Nilai produksi titik v: jumlah peluang angka heksagon di sekitarnya (6/8 = 5 ... 2/12 = 1) + 1 per jenis bahan berbeda."},
        {"nama": "langkah_saran", "jenis": "fungsi", "tanda": "langkah_saran(gaya)",
         "ket": 'Aksi lengkap yang disarankan untuk fase sekarang. gaya: "seimbang", "kota" (kejar kota & kartu: padi/bijih), '
                '"jelajah" (kejar desa & jalan terpanjang: kayu/bata). Termasuk tukar bank kalau satu tukaran cukup untuk membangun.'},
        {"nama": "kurang", "jenis": "fungsi", "tanda": "kurang(bangunan)", "ket": 'Bahan yang masih kurang untuk "jalan", "desa", "kota", atau "kartu": dict {bahan: jumlah}.'},
        {"nama": "desa_terbaik", "jenis": "fungsi", "tanda": "desa_terbaik()", "ket": "Titik desa sah dengan nilai produksi tertinggi, atau None."},
    ]
    _MAIN = '''
def aksi():
    if info()["fase"] == "tawaran":
        t = info()["tawaran"]
        for b, j in t["minta"].items():
            if info()["bahan"][b] < j:
                return "tolak"
        return langkah_saran(GAYA)
    return langkah_saran(GAYA)
'''
    templates = [
        {"id": "seimbang", "nama": "Pembangun", "ket": "Kota, desa di titik paling subur, jalan seperlunya, lalu kartu pembangunan. Tukar ke bank kalau sekali tukar cukup.",
         "kode": 'GAYA = "seimbang"\n' + _MAIN},
        {"id": "kota", "nama": "Kota Dulu", "ket": "Mengincar padi & bijih: kota dan kartu pembangunan (ksatria) diutamakan.",
         "kode": 'GAYA = "kota"\n' + _MAIN},
        {"id": "jelajah", "nama": "Penjelajah", "ket": "Mengincar kayu & bata: desa dan jalan panjang diutamakan.",
         "kode": 'GAYA = "jelajah"\n' + _MAIN},
    ]

    # ------------------------------------------------------------ setup
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "names": list(names), "cfg": cfg}
        r = rng(s, "papan")
        jenis = ["kayu"] * 4 + ["bata"] * 3 + ["rempah"] * 4 + ["padi"] * 4 + ["bijih"] * 3 + ["gurun"]
        r.shuffle(jenis)
        token = [2, 3, 3, 4, 4, 5, 5, 6, 6, 8, 8, 9, 9, 10, 10, 11, 11, 12]
        for _ in range(500):
            r.shuffle(token)
            angka, it = [], iter(token)
            for j in jenis:
                angka.append(None if j == "gurun" else next(it))
            merah = [h for h, a in enumerate(angka) if a in (6, 8)]
            if not any(b in TETANGGA_HEKS[a] for a in merah for b in merah):
                break
        pelabuhan_jenis = ["3:1"] * 4 + list(BAHAN)
        r.shuffle(pelabuhan_jenis)
        pelabuhan = {TEPI[round(i * len(TEPI) / 9) % len(TEPI)]: pelabuhan_jenis[i] for i in range(9)}
        kartu = list(KARTU)
        r.shuffle(kartu)
        urut = list(range(n)) + list(reversed(range(n)))
        s.update({
            "heks": [{"bahan": j, "angka": a} for j, a in zip(jenis, angka)], "perampok": jenis.index("gurun"),
            "pelabuhan": pelabuhan, "bangunan": [None] * len(SXY), "jalan": [None] * len(UJUNG),
            "kartu": [{b: 0 for b in BAHAN} for _ in range(n)], "dek": kartu, "tangan_kartu": [[] for _ in range(n)],
            "ksatria": [0] * n, "jalan_panjang": [0] * n, "pemegang_jalan": None, "pemegang_pasukan": None,
            "urut_setup": urut, "setup_k": 0, "fase": "setup_desa", "giliran": urut[0], "desa_baru": None,
            "dadu": None, "sudah_kartu": False, "gratis_jalan": 0, "tawaran": None, "langkah": 0, "lempar_ke": 0,
            "riwayat": [], "pemenang": None, "fase_sebelum": None,
        })
        return s

    # ------------------------------------------------------------ bantuan aturan
    def _jarak_aman(self, s, v) -> bool:
        if s["bangunan"][v] is not None:
            return False
        for e in SIMPUL_SISI[v]:
            a, b = UJUNG[e]
            w = b if a == v else a
            if s["bangunan"][w] is not None:
                return False
        return True

    def _boleh_jalan(self, s, p, e) -> bool:
        if s["jalan"][e] is not None:
            return False
        for v in UJUNG[e]:
            bg = s["bangunan"][v]
            if bg is not None and bg["p"] == p:
                return True
            if bg is not None and bg["p"] != p:
                continue                                     # terputus bangunan lawan
            if any(s["jalan"][f] == p for f in SIMPUL_SISI[v] if f != e):
                return True
        return False

    def _boleh_desa(self, s, p, v) -> bool:
        return self._jarak_aman(s, v) and any(s["jalan"][e] == p for e in SIMPUL_SISI[v])

    def _jumlah(self, s, p, jenis) -> int:
        return sum(1 for b in s["bangunan"] if b and b["p"] == p and b["t"] == jenis) if jenis != "jalan" \
            else sum(1 for x in s["jalan"] if x == p)

    def _mampu(self, s, p, biaya: dict[str, int]) -> bool:
        return all(s["kartu"][p][b] >= x for b, x in biaya.items())

    def _bayar(self, s, p, biaya):
        for b, x in biaya.items():
            s["kartu"][p][b] -= x

    def _rasio(self, s, p, bahan) -> int:
        terbaik = 4
        for e, jenis in s["pelabuhan"].items():
            if any((bg := s["bangunan"][v]) and bg["p"] == p for v in UJUNG[e]):
                if jenis == bahan:
                    terbaik = min(terbaik, 2)
                elif jenis == "3:1":
                    terbaik = min(terbaik, 3)
        return terbaik

    def _panjang(self, s, p) -> int:
        milik = [e for e, x in enumerate(s["jalan"]) if x == p]
        if not milik:
            return 0
        best = 0

        def dfs(v, pakai, n):
            nonlocal best
            best = max(best, n)
            bg = s["bangunan"][v]
            if n and bg is not None and bg["p"] != p:
                return
            for e in SIMPUL_SISI[v]:
                if s["jalan"][e] == p and e not in pakai:
                    a, b = UJUNG[e]
                    dfs(b if a == v else a, pakai | {e}, n + 1)
        for e in milik:
            for v in UJUNG[e]:
                dfs(v, frozenset(), 0)
        return best

    def _cek_jalan_terpanjang(self, s, ev):
        n = len(s["names"])
        s["jalan_panjang"] = [self._panjang(s, p) for p in range(n)]
        lama = s["pemegang_jalan"]
        maks = max(s["jalan_panjang"])
        if maks < 5:
            baru = None
        elif lama is not None and s["jalan_panjang"][lama] == maks:
            baru = lama
        else:
            top = [p for p in range(n) if s["jalan_panjang"][p] == maks]
            baru = top[0] if len(top) == 1 else None
        if baru != lama:
            s["pemegang_jalan"] = baru
            if baru is not None:
                self._log(s, ev, f"{s['names'][baru]} memegang JALAN TERPANJANG ({maks})")

    def poin(self, s, p, rahasia=True) -> int:
        x = sum(1 if b["t"] == "desa" else 2 for b in s["bangunan"] if b and b["p"] == p)
        x += 2 if s["pemegang_jalan"] == p else 0
        x += 2 if s["pemegang_pasukan"] == p else 0
        if rahasia:
            x += sum(1 for k in s["tangan_kartu"][p] if k["k"] == "poin")
        return x

    # ------------------------------------------------------------ giliran
    def pending(self, s):
        if s["pemenang"] is not None:
            return []
        if s["fase"] == "tawaran":
            return [q for q in range(len(s["names"])) if q != s["giliran"]]
        return [s["giliran"]]

    def over(self, s):
        return s["pemenang"] is not None

    def scores(self, s):
        return [float(self.poin(s, p)) for p in range(len(s["names"]))]

    def _log(self, s, ev, teks, **data):
        s["riwayat"].append(teks)
        ev.append({"jenis": "pr_info", "teks": teks, **data})

    # ------------------------------------------------------------ tampilan
    def _sah(self, s, p) -> dict[str, list[int]]:
        f = s["fase"]
        if f == "setup_desa":
            return {"desa": [v for v in range(len(SXY)) if self._jarak_aman(s, v)]}
        if f == "setup_jalan":
            return {"jalan": [e for e in SIMPUL_SISI[s["desa_baru"]] if s["jalan"][e] is None]}
        if f == "utama":
            return {"jalan": [e for e in range(len(UJUNG)) if self._boleh_jalan(s, p, e)],
                    "desa": [v for v in range(len(SXY)) if self._boleh_desa(s, p, v)],
                    "kota": [v for v, b in enumerate(s["bangunan"]) if b and b["p"] == p and b["t"] == "desa"]}
        if f == "perampok":
            return {"heks": [h for h in range(len(HEKS)) if h != s["perampok"]]}
        return {}

    def _view(self, s, viewer) -> dict[str, Any]:
        n = s["names"]
        semua = viewer == "semua" or s["pemenang"] is not None
        v: dict[str, Any] = {
            "heks": [{"x": round(_pusat(*HEKS[h])[0], 3), "y": round(_pusat(*HEKS[h])[1], 3), **s["heks"][h]} for h in range(len(HEKS))],
            "simpul": [{"x": x, "y": y} for x, y in SXY], "sisi": UJUNG, "perampok": s["perampok"],
            "pelabuhan": {str(e): j for e, j in s["pelabuhan"].items()},
            "bangunan": [{"p": n[b["p"]], "t": b["t"]} if b else None for b in s["bangunan"]],
            "jalan": [n[x] if x is not None else None for x in s["jalan"]],
            "fase": s["fase"], "giliran": n[s["giliran"]], "dadu": s["dadu"], "langkah": s["langkah"],
            "target": s["cfg"]["target"], "riwayat": s["riwayat"][-25:],
            "pemain": [{"nama": n[p], "poin": self.poin(s, p, semua), "kartu": sum(s["kartu"][p].values()),
                        "kartu_dev": len(s["tangan_kartu"][p]), "ksatria": s["ksatria"][p], "jalan_panjang": s["jalan_panjang"][p],
                        "jalan_terpanjang": s["pemegang_jalan"] == p, "pasukan_terbesar": s["pemegang_pasukan"] == p}
                       for p in range(len(n))],
            "tawaran": None if s["tawaran"] is None else {"oleh": n[s["giliran"]], **{k: s["tawaran"][k] for k in ("beri", "minta")}},
            "pemenang": n[s["pemenang"]] if s["pemenang"] is not None else None, "biaya": BIAYA,
        }
        if semua:
            v["kartu_semua"] = {n[p]: s["kartu"][p] for p in range(len(n))}
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        v = self._view(s, p)
        v.update({"saya": p, "nama_saya": s["names"][p], "bahan": s["kartu"][p],
                  "kartu_saya": s["tangan_kartu"][p], "poin_saya": self.poin(s, p),
                  "rasio": {b: self._rasio(s, p, b) for b in BAHAN}, "gratis_jalan": s["gratis_jalan"],
                  "sudah_kartu": s["sudah_kartu"]})
        if p == s["giliran"]:
            v["sah"] = self._sah(s, p)
            if s["fase"] == "perampok":
                v["korban"] = {str(h): [s["names"][q] for q in self._korban(s, h, p)] for h in v["sah"]["heks"]}
        return v

    def _korban(self, s, h, p) -> list[int]:
        out = []
        for v in HEKS_SIMPUL[h]:
            b = s["bangunan"][v]
            if b and b["p"] != p and b["p"] not in out and sum(s["kartu"][b["p"]].values()) > 0:
                out.append(b["p"])
        return sorted(out)

    # ------------------------------------------------------------ validasi
    def _bahan_dict(self, x) -> dict[str, int]:
        if not isinstance(x, dict) or not x:
            raise ActionError("Isi bahan yang ditukar.")
        out = {}
        for b, j in x.items():
            if b not in BAHAN:
                raise ActionError(f"Bahan '{b}' tidak dikenal.")
            j = as_int(j, "jumlah")
            if j < 0:
                raise ActionError("Jumlah tidak boleh negatif.")
            if j:
                out[b] = j
        if not out:
            raise ActionError("Isi bahan yang ditukar.")
        return out

    def validate(self, s, p, a):
        if s["pemenang"] is not None or p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        f = s["fase"]
        if f == "setup_desa":
            v = as_int(a.get("desa") if isinstance(a, dict) else None, "titik desa")
            if v not in self._sah(s, p)["desa"]:
                raise ActionError("Desa harus di titik kosong yang tidak bersebelahan dengan desa lain.")
            return {"desa": v}
        if f == "setup_jalan":
            e = as_int(a.get("jalan") if isinstance(a, dict) else None, "sisi jalan")
            if e not in self._sah(s, p)["jalan"]:
                raise ActionError("Jalan harus menempel ke desa yang baru kamu pasang.")
            return {"jalan": e}
        if f == "tawaran":
            if a == "terima":
                if not self._mampu(s, p, s["tawaran"]["minta"]):
                    raise ActionError("Bahanmu tidak cukup untuk menerima tawaran ini.")
                return "terima"
            return "tolak"
        if f == "perampok":
            h = as_int(a.get("rampok") if isinstance(a, dict) else None, "heksagon")
            if not 0 <= h < len(HEKS) or h == s["perampok"]:
                raise ActionError("Pindahkan perampok ke heksagon lain.")
            calon = self._korban(s, h, p)
            k = a.get("korban")
            k = as_int(k, "korban") if k is not None else None
            if calon and k not in calon:
                raise ActionError("Pilih pemain yang dicuri.")
            return {"rampok": h, "korban": k if calon else None}
        if f == "awal":
            if a == "lempar":
                return "lempar"
            if isinstance(a, dict) and a.get("kartu") == "ksatria":
                return self._cek_kartu(s, p, a)
            raise ActionError("Lempar dadu dulu (atau mainkan Ksatria).")
        if f == "utama":
            if a == "selesai":
                return "selesai"
            if not isinstance(a, dict):
                raise ActionError("Aksi tidak dikenal.")
            if "bangun" in a:
                jenis = a["bangun"]
                if jenis not in BIAYA:
                    raise ActionError("Pilih yang dibangun: jalan, desa, kota, atau kartu.")
                gratis = jenis == "jalan" and s["gratis_jalan"] > 0
                if not gratis and not self._mampu(s, p, BIAYA[jenis]):
                    raise ActionError("Bahanmu tidak cukup.")
                if jenis == "kartu":
                    if not s["dek"]:
                        raise ActionError("Kartu pembangunan sudah habis.")
                    return {"bangun": "kartu"}
                if jenis in STOK and self._jumlah(s, p, jenis) >= STOK[jenis]:
                    raise ActionError(f"Stok {jenis}mu habis.")
                di = as_int(a.get("di"), "posisi")
                if di not in self._sah(s, p)[jenis]:
                    raise ActionError(f"Tidak bisa membangun {jenis} di situ.")
                return {"bangun": jenis, "di": di}
            if "bank" in a:
                x = a["bank"] if isinstance(a["bank"], dict) else {}
                beri, minta = x.get("beri"), x.get("minta")
                if beri not in BAHAN or minta not in BAHAN or beri == minta:
                    raise ActionError("Pilih bahan yang diberi dan diminta.")
                if s["kartu"][p][beri] < self._rasio(s, p, beri):
                    raise ActionError(f"Butuh {self._rasio(s, p, beri)} {beri}.")
                return {"bank": {"beri": beri, "minta": minta}}
            if "tawar" in a:
                x = a["tawar"] if isinstance(a["tawar"], dict) else {}
                beri, minta = self._bahan_dict(x.get("beri")), self._bahan_dict(x.get("minta"))
                if not self._mampu(s, p, beri):
                    raise ActionError("Bahanmu tidak cukup untuk tawaran itu.")
                return {"tawar": {"beri": beri, "minta": minta}}
            if "kartu" in a:
                return self._cek_kartu(s, p, a)
        raise ActionError("Aksi tidak dikenal.")

    def _cek_kartu(self, s, p, a):
        k = a.get("kartu")
        if k not in ("ksatria", "jalan", "panen", "monopoli"):
            raise ActionError("Kartu itu tidak bisa dimainkan.")
        if s["sudah_kartu"]:
            raise ActionError("Satu kartu per giliran.")
        if not any(x["k"] == k and not x["baru"] for x in s["tangan_kartu"][p]):
            raise ActionError("Kamu tidak punya kartu itu (kartu yang baru dibeli belum bisa dimainkan).")
        out: dict[str, Any] = {"kartu": k}
        if k == "panen":
            ambil = a.get("ambil")
            if not isinstance(ambil, list) or len(ambil) != 2 or any(b not in BAHAN for b in ambil):
                raise ActionError("Pilih 2 bahan.")
            out["ambil"] = list(ambil)
        if k == "monopoli":
            if a.get("bahan") not in BAHAN:
                raise ActionError("Pilih bahan yang dimonopoli.")
            out["bahan"] = a["bahan"]
        return out

    def default(self, s, p):
        f = s["fase"]
        if f == "setup_desa":
            return {"desa": self._sah(s, p)["desa"][0]}
        if f == "setup_jalan":
            return {"jalan": self._sah(s, p)["jalan"][0]}
        if f == "tawaran":
            return "tolak"
        if f == "perampok":
            for h in self._sah(s, p)["heks"]:
                calon = self._korban(s, h, p)
                return {"rampok": h, "korban": calon[0] if calon else None}
        if f == "awal":
            return "lempar"
        return "selesai"

    # ------------------------------------------------------------ jalannya game
    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        n = s["names"]
        f = s["fase"]
        p = s["giliran"]
        if f == "tawaran":
            self._tawaran(s, actions, ev)
        else:
            a = actions[p]
            if f == "setup_desa":
                s["bangunan"][a["desa"]] = {"p": p, "t": "desa"}
                s["desa_baru"] = a["desa"]
                s["fase"] = "setup_jalan"
                if s["setup_k"] >= len(n):                       # desa kedua: langsung dapat bahan
                    dapat = [s["heks"][h]["bahan"] for h in SIMPUL_HEKS[a["desa"]] if s["heks"][h]["bahan"] != "gurun"]
                    for b in dapat:
                        s["kartu"][p][b] += 1
                    self._log(s, ev, f"{n[p]} memasang desa kedua dan mendapat {' '.join(EMOJI[b] for b in dapat) or '-'}")
            elif f == "setup_jalan":
                s["jalan"][a["jalan"]] = p
                s["setup_k"] += 1
                if s["setup_k"] >= len(s["urut_setup"]):
                    s["giliran"], s["fase"] = s["urut_setup"][-1], "awal"
                    self._log(s, ev, "Persiapan selesai. Selamat membangun!")
                else:
                    s["giliran"], s["fase"] = s["urut_setup"][s["setup_k"]], "setup_desa"
            elif f == "awal":
                if a == "lempar":
                    self._lempar(s, p, ev)
                else:
                    self._main_kartu(s, p, a, ev)
            elif f == "perampok":
                self._rampok(s, p, a, ev)
            elif f == "utama":
                self._utama(s, p, a, ev)
        self._cek_menang(s, ev)
        s["langkah"] += 1
        if s["langkah"] >= 1200 and s["pemenang"] is None:
            s["pemenang"] = max(range(len(n)), key=lambda q: self.poin(s, q))
            self._log(s, ev, "Batas langkah tercapai: poin tertinggi menang.")
        return ev

    def _lempar(self, s, p, ev):
        n = s["names"]
        s["lempar_ke"] += 1
        r = rng(s, "dadu", s["lempar_ke"])
        d1, d2 = r.randint(1, 6), r.randint(1, 6)
        s["dadu"] = [d1, d2]
        total = d1 + d2
        if total == 7:
            buang = []
            for q in range(len(n)):
                jml = sum(s["kartu"][q].values())
                if jml > 7:
                    for _ in range(jml // 2):
                        b = max(BAHAN, key=lambda x: (s["kartu"][q][x], -BAHAN.index(x)))
                        s["kartu"][q][b] -= 1
                    buang.append(f"{n[q]} −{jml // 2}")
            self._log(s, ev, f"{n[p]} melempar 7!" + (f" Buang kartu: {', '.join(buang)}." if buang else "") + " Pindahkan perampok.",
                      dadu=[d1, d2])
            s["fase_sebelum"], s["fase"] = "utama", "perampok"
            return
        dapat: dict[int, dict[str, int]] = {}
        for h, hx in enumerate(s["heks"]):
            if hx["angka"] != total or h == s["perampok"]:
                continue
            for v in HEKS_SIMPUL[h]:
                b = s["bangunan"][v]
                if b:
                    jml = 2 if b["t"] == "kota" else 1
                    s["kartu"][b["p"]][hx["bahan"]] += jml
                    dapat.setdefault(b["p"], {}).setdefault(hx["bahan"], 0)
                    dapat[b["p"]][hx["bahan"]] += jml
        rinci = "; ".join(f"{n[q]} " + " ".join(f"{EMOJI[b]}{x}" for b, x in d.items()) for q, d in dapat.items())
        self._log(s, ev, f"{n[p]} melempar {total}" + (f": {rinci}" if rinci else " (tidak ada yang dapat)"), dadu=[d1, d2])
        s["fase"] = "utama"

    def _rampok(self, s, p, a, ev):
        n = s["names"]
        s["perampok"] = a["rampok"]
        teks = f"{n[p]} memindahkan perampok"
        if a["korban"] is not None:
            q = a["korban"]
            punya = [b for b in BAHAN for _ in range(s["kartu"][q][b])]
            if punya:
                b = rng(s, "curi", s["langkah"]).choice(punya)
                s["kartu"][q][b] -= 1
                s["kartu"][p][b] += 1
                teks += f" dan mencuri 1 kartu dari {n[q]}"
        self._log(s, ev, teks)
        s["fase"] = s["fase_sebelum"] or "utama"
        s["fase_sebelum"] = None

    def _main_kartu(self, s, p, a, ev):
        n = s["names"]
        k = a["kartu"]
        i = next(i for i, x in enumerate(s["tangan_kartu"][p]) if x["k"] == k and not x["baru"])
        s["tangan_kartu"][p].pop(i)
        s["sudah_kartu"] = True
        if k == "ksatria":
            s["ksatria"][p] += 1
            self._log(s, ev, f"{n[p]} memainkan Ksatria")
            lama = s["pemegang_pasukan"]
            if s["ksatria"][p] >= 3 and (lama is None or s["ksatria"][p] > s["ksatria"][lama]) and lama != p:
                s["pemegang_pasukan"] = p
                self._log(s, ev, f"{n[p]} memegang PASUKAN TERBESAR")
            s["fase_sebelum"] = s["fase"] if s["fase"] != "awal" else "awal"
            s["fase"] = "perampok"
        elif k == "jalan":
            s["gratis_jalan"] = 2
            self._log(s, ev, f"{n[p]} memainkan Bangun 2 jalan")
        elif k == "panen":
            for b in a["ambil"]:
                s["kartu"][p][b] += 1
            self._log(s, ev, f"{n[p]} memainkan Panen raya: {' '.join(EMOJI[b] for b in a['ambil'])}")
        elif k == "monopoli":
            b = a["bahan"]
            total = 0
            for q in range(len(n)):
                if q != p:
                    total += s["kartu"][q][b]
                    s["kartu"][q][b] = 0
            s["kartu"][p][b] += total
            self._log(s, ev, f"{n[p]} memainkan Monopoli {EMOJI[b]} dan mengambil {total}")

    def _utama(self, s, p, a, ev):
        n = s["names"]
        if a == "selesai":
            for x in s["tangan_kartu"][p]:
                x["baru"] = False
            k = len(n)
            s["giliran"] = (p + 1) % k
            s["fase"], s["sudah_kartu"], s["gratis_jalan"], s["dadu"] = "awal", False, 0, None
            return
        if "bangun" in a:
            jenis = a["bangun"]
            if jenis == "jalan" and s["gratis_jalan"] > 0:
                s["gratis_jalan"] -= 1
            else:
                self._bayar(s, p, BIAYA[jenis])
            if jenis == "kartu":
                kartu = s["dek"].pop()
                s["tangan_kartu"][p].append({"k": kartu, "baru": True})
                self._log(s, ev, f"{n[p]} membeli kartu pembangunan")
                return
            if jenis == "jalan":
                s["jalan"][a["di"]] = p
            elif jenis == "desa":
                s["bangunan"][a["di"]] = {"p": p, "t": "desa"}
            else:
                s["bangunan"][a["di"]] = {"p": p, "t": "kota"}
            self._log(s, ev, f"{n[p]} membangun {jenis}")
            if jenis in ("jalan", "desa"):
                self._cek_jalan_terpanjang(s, ev)
            return
        if "bank" in a:
            beri, minta = a["bank"]["beri"], a["bank"]["minta"]
            x = self._rasio(s, p, beri)
            s["kartu"][p][beri] -= x
            s["kartu"][p][minta] += 1
            self._log(s, ev, f"{n[p]} menukar {x}{EMOJI[beri]} ke bank untuk 1{EMOJI[minta]}")
            return
        if "tawar" in a:
            s["tawaran"] = dict(a["tawar"])
            s["fase"] = "tawaran"
            self._log(s, ev, f"{n[p]} menawarkan " + " ".join(f"{x}{EMOJI[b]}" for b, x in a["tawar"]["beri"].items())
                      + " untuk " + " ".join(f"{x}{EMOJI[b]}" for b, x in a["tawar"]["minta"].items()))
            return
        if "kartu" in a:
            self._main_kartu(s, p, a, ev)

    def _tawaran(self, s, actions, ev):
        n = s["names"]
        p = s["giliran"]
        k = len(n)
        t = s["tawaran"]
        mau = sorted((q for q, x in actions.items() if x == "terima"), key=lambda q: (q - p) % k)
        mau = [q for q in mau if self._mampu(s, q, t["minta"])]
        if mau and self._mampu(s, p, t["beri"]):
            q = mau[0]
            for b, x in t["beri"].items():
                s["kartu"][p][b] -= x
                s["kartu"][q][b] += x
            for b, x in t["minta"].items():
                s["kartu"][q][b] -= x
                s["kartu"][p][b] += x
            self._log(s, ev, f"{n[q]} menerima tawaran {n[p]}")
        else:
            self._log(s, ev, f"Tawaran {n[p]} tidak diterima")
        s["tawaran"], s["fase"] = None, "utama"

    def _cek_menang(self, s, ev):
        p = s["giliran"]
        if s["pemenang"] is None and s["fase"] not in ("setup_desa", "setup_jalan") and self.poin(s, p) >= s["cfg"]["target"]:
            s["pemenang"] = p
            self._log(s, ev, f"🏆 {s['names'][p]} mencapai {self.poin(s, p)} poin!")
            ev.append({"jenis": "pr_menang", "pemain": s["names"][p]})

    # ------------------------------------------------------------ bot
    _PIP = {2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 8: 5, 9: 4, 10: 3, 11: 2, 12: 1}
    _BOBOT = {"seimbang": {}, "kota": {"padi": 1.5, "bijih": 1.5}, "jelajah": {"kayu": 1.5, "bata": 1.5}}
    _URUT = {"seimbang": ["kota", "desa", "jalan", "kartu"], "kota": ["kota", "kartu", "desa", "jalan"],
             "jelajah": ["desa", "jalan", "kota", "kartu"]}

    def _nilai_simpul(self, s, v, gaya="seimbang") -> float:
        bobot = self._BOBOT.get(gaya, {})
        nilai, jenis = 0.0, set()
        for h in SIMPUL_HEKS[v]:
            x = s["heks"][h]
            if x["angka"] is None or h == s["perampok"]:
                continue
            nilai += self._PIP[x["angka"]] * bobot.get(x["bahan"], 1.0)
            jenis.add(x["bahan"])
        return round(nilai + len(jenis), 2)

    def _kurang(self, s, p, jenis) -> dict[str, int]:
        return {b: x - s["kartu"][p][b] for b, x in BIAYA[jenis].items() if s["kartu"][p][b] < x}

    def _potensi_jalan(self, s, p, e, gaya) -> float:
        terbaik = 0.0
        for v in UJUNG[e]:
            bg = s["bangunan"][v]
            if bg is not None and bg["p"] != p:
                continue
            if self._jarak_aman(s, v):
                terbaik = max(terbaik, self._nilai_simpul(s, v, gaya))
            for f in SIMPUL_SISI[v]:
                if f == e or s["jalan"][f] is not None:
                    continue
                a, b = UJUNG[f]
                w = b if a == v else a
                if self._jarak_aman(s, w):
                    terbaik = max(terbaik, self._nilai_simpul(s, w, gaya) * 0.7)
        return terbaik

    def langkah_saran(self, s, p, gaya) -> Any:
        f = s["fase"]
        n = len(s["names"])
        if f == "setup_desa":
            return {"desa": max(self._sah(s, p)["desa"], key=lambda v: (self._nilai_simpul(s, v, gaya), -v))}
        if f == "setup_jalan":
            return {"jalan": max(self._sah(s, p)["jalan"], key=lambda e: (self._potensi_jalan(s, p, e, gaya), -e))}
        if f == "tawaran":
            t = s["tawaran"]
            if not self._mampu(s, p, t["minta"]) or self.poin(s, s["giliran"], False) >= s["cfg"]["target"] - 2:
                return "tolak"
            tujuan = next((j for j in self._URUT[gaya] if self._kurang(s, p, j)), None)
            butuh = self._kurang(s, p, tujuan) if tujuan else {}
            dapat = any(b in butuh for b in t["beri"])
            surplus = all(s["kartu"][p][b] - x >= BIAYA.get(tujuan, {}).get(b, 0) for b, x in t["minta"].items())
            return "terima" if dapat and surplus else "tolak"
        if f == "perampok":
            lawan = [q for q in range(n) if q != p]
            pemimpin = max(lawan, key=lambda q: (self.poin(s, q, False), -q))
            def skor(h):
                milik = [s["bangunan"][v] for v in HEKS_SIMPUL[h] if s["bangunan"][v]]
                if any(b["p"] == p for b in milik):
                    return -99
                pip = self._PIP.get(s["heks"][h]["angka"], 0)
                return sum((2 if b["p"] == pemimpin else 1) * (2 if b["t"] == "kota" else 1) for b in milik) * pip
            h = max(self._sah(s, p)["heks"], key=lambda x: (skor(x), -x))
            calon = self._korban(s, h, p)
            korban = (pemimpin if pemimpin in calon else calon[0]) if calon else None
            return {"rampok": h, "korban": korban}
        if f == "awal":
            ksatria = any(x["k"] == "ksatria" and not x["baru"] for x in s["tangan_kartu"][p]) and not s["sudah_kartu"]
            kena = any(s["bangunan"][v] and s["bangunan"][v]["p"] == p for v in HEKS_SIMPUL[s["perampok"]])
            return {"kartu": "ksatria"} if ksatria and kena else "lempar"
        if f != "utama":
            return self.default(s, p)
        sah = self._sah(s, p)
        bisa_kartu = lambda k: not s["sudah_kartu"] and any(x["k"] == k and not x["baru"] for x in s["tangan_kartu"][p])  # noqa: E731
        if s["gratis_jalan"] > 0 and sah["jalan"]:
            return {"bangun": "jalan", "di": max(sah["jalan"], key=lambda e: (self._potensi_jalan(s, p, e, gaya), -e))}
        for jenis in self._URUT[gaya]:
            if jenis in STOK and self._jumlah(s, p, jenis) >= STOK[jenis]:
                continue
            if jenis == "kartu" and not s["dek"]:
                continue
            tempat = None
            if jenis == "desa":
                tempat = max(sah["desa"], key=lambda v: (self._nilai_simpul(s, v, gaya), -v)) if sah["desa"] else None
            elif jenis == "kota":
                tempat = max(sah["kota"], key=lambda v: (self._nilai_simpul(s, v, gaya), -v)) if sah["kota"] else None
            elif jenis == "jalan":
                if sah["desa"] or not sah["jalan"]:
                    continue                                       # sudah ada tempat desa: hemat bahan
                pilihan = [e for e in sah["jalan"] if self._potensi_jalan(s, p, e, gaya) > 0]
                if not pilihan:
                    continue
                tempat = max(pilihan, key=lambda e: (self._potensi_jalan(s, p, e, gaya), -e))
            if jenis != "kartu" and tempat is None:
                continue
            kurang = self._kurang(s, p, jenis)
            if not kurang:
                return {"bangun": jenis} if jenis == "kartu" else {"bangun": jenis, "di": tempat}
            if sum(kurang.values()) == 2 and bisa_kartu("panen"):
                ambil = [b for b, x in kurang.items() for _ in range(x)]
                return {"kartu": "panen", "ambil": ambil}
            if sum(kurang.values()) == 1:
                minta = next(iter(kurang))
                for beri in BAHAN:
                    sisa = s["kartu"][p][beri] - BIAYA[jenis].get(beri, 0)
                    if beri != minta and sisa >= self._rasio(s, p, beri):
                        return {"bank": {"beri": beri, "minta": minta}}
        if bisa_kartu("jalan") and sah["jalan"] and self._jumlah(s, p, "jalan") < STOK["jalan"] - 1:
            return {"kartu": "jalan"}
        return "selesai"

    def bot_library(self, s, p, obs):
        def nilai_simpul(v):
            v = as_int(v, "titik")
            if not 0 <= v < len(SXY):
                raise ActionError("titik tidak ada")
            return self._nilai_simpul(s, v)

        def langkah_saran(gaya="seimbang"):
            if gaya not in self._URUT:
                raise ActionError('gaya: "seimbang", "kota", atau "jelajah"')
            return self.langkah_saran(s, p, gaya)

        def kurang(jenis):
            if jenis not in BIAYA:
                raise ActionError('bangunan: "jalan", "desa", "kota", atau "kartu"')
            return self._kurang(s, p, jenis)

        def desa_terbaik():
            sah = self._sah(s, p).get("desa", []) if s["giliran"] == p else []
            return max(sah, key=lambda v: (self._nilai_simpul(s, v), -v)) if sah else None

        return {"nilai_simpul": nilai_simpul, "langkah_saran": langkah_saran, "kurang": kurang, "desa_terbaik": desa_terbaik}
