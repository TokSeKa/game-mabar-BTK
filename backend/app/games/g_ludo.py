"""Ludo & Ular Tangga: dua game papan klasik dalam satu game (seperti Domino yang punya Gaple & Draw).

Ludo memakai papan silang 4 lengan (2–4 pemain) atau papan heksagon 6 lengan (5–6 pemain). Geometri papan:
lengan k punya 3 kolom × 6 baris; lintasan per lengan 13 petak (kolom 0 keluar, ujung luar tengah, kolom 2 masuk),
indeks global ``13k + j``. Start lengan k di ``13k + 8``, bintang 8 petak setelahnya, lajur rumah di kolom tengah.
Ular Tangga memakai papan 10×10 dengan ular & tangga acak dari seed (atau papan tetap). Dadu dari seed match.
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

# pemetaan kursi → lengan papan
LENGAN = {
    4: {2: [0, 2], 3: [0, 1, 2], 4: [0, 1, 2, 3]},
    6: {2: [0, 3], 3: [0, 2, 4], 4: [0, 1, 3, 4], 5: [0, 1, 2, 3, 4], 6: [0, 1, 2, 3, 4, 5]},
}
# papan Ular Tangga tetap (memenuhi semua syarat generator)
TANGGA_TETAP = [[3, 22], [8, 30], [20, 41], [28, 55], [36, 57], [51, 72], [63, 81], [71, 92]]
ULAR_TETAP = [[17, 7], [34, 12], [47, 26], [54, 35], [66, 45], [87, 24], [95, 75], [99, 78]]


def baris(x: int) -> int:
    return (x - 1) // 10


def papan_ular_acak(r) -> tuple[list[list[int]], list[list[int]]]:
    """8 ular + 8 tangga acak: tanpa ujung di 1/100, semua ujung berbeda (jadi tidak berantai), beda minimal 1 baris."""
    while True:
        dipakai: set[int] = set()
        ular: list[list[int]] = []
        tangga: list[list[int]] = []
        gagal = False
        for jenis in ["tangga"] * 8 + ["ular"] * 8:
            for _ in range(200):
                a, b = r.randint(2, 99), r.randint(2, 99)
                lo, hi = min(a, b), max(a, b)
                if baris(lo) == baris(hi) or lo in dipakai or hi in dipakai or hi - lo > 45:
                    continue
                dipakai |= {lo, hi}
                (tangga.append([lo, hi]) if jenis == "tangga" else ular.append([hi, lo]))
                break
            else:
                gagal = True
                break
        if not gagal:
            return sorted(ular), sorted(tangga)


class Ludo(Game):
    id = "ludo"
    nama = "Ludo & Ular Tangga"
    ringkas = "Ludo klasik (papan silang 4 atau heksagon 6 lengan, aturan Ludo King) dan Ular Tangga dengan papan acak. 2–6 pemain, boleh bot."
    kategori = "giliran"
    min_pemain = 2
    max_pemain = 6
    hint_aksi = '"lempar" saat fase lempar, {"gerak": nomor_bidak} saat fase gerak'
    timer = 20
    label_skor = "Kemajuan"
    settings = [
        Setting("mode", "Mode", "pilihan", "ludo", pilihan=[["ludo", "Ludo"], ["ular", "Ular Tangga"]]),
        Setting("papan", "Papan Ludo", "pilihan", "otomatis", jika={"mode": "ludo"},
                pilihan=[["otomatis", "Otomatis (silang 4 lengan untuk 2–4 pemain, heksagon untuk 5–6)"],
                         ["enam", "Selalu heksagon 6 lengan"]]),
        Setting("bidak", "Bidak per pemain", "int", 4, 2, 4, jika={"mode": "ludo"}),
        Setting("enam_lagi", "Dapat 6 → lempar lagi", "bool", True, grup="aturan", jika={"mode": "ludo"}),
        Setting("tiga_enam", "Tiga kali 6 berturut-turut → giliran hangus", "bool", True, grup="aturan", jika={"mode": "ludo"}),
        Setting("aman", "Petak aman (start + bintang)", "bool", True, grup="aturan", jika={"mode": "ludo"}),
        Setting("pas", "Masuk rumah harus pas", "bool", True, grup="aturan", jika={"mode": "ludo"}),
        Setting("makan_lagi", "Makan bidak lawan → lempar lagi", "bool", True, grup="aturan", jika={"mode": "ludo"}),
        Setting("rumah_lagi", "Bidak masuk rumah → lempar lagi", "bool", True, grup="aturan", jika={"mode": "ludo"}),
        Setting("sampai_habis", "Lanjut sampai semua pemain selesai", "bool", False, grup="aturan", jika={"mode": "ludo"},
                ket="Bawaan: game selesai begitu ada juara 1, sisanya diurutkan dari kemajuan bidak."),
        Setting("lempar_otomatis", "Dadu dilempar otomatis", "bool", False, grup="aturan", jika={"mode": "ludo"},
                ket="Tanpa tombol Lempar: dadu langsung dilempar di awal giliran."),
        Setting("papan_ular", "Papan Ular Tangga", "pilihan", "acak", jika={"mode": "ular"},
                pilihan=[["acak", "Acak tiap game"], ["tetap", "Papan tetap"]]),
        Setting("pas100", "Petak 100 harus pas", "bool", True, grup="aturan", jika={"mode": "ular"},
                ket="Kalau lemparan melewati 100, bidak tidak bergerak."),
        Setting("enam_lagi_ular", "Dapat 6 → lempar lagi", "bool", False, grup="aturan", jika={"mode": "ular"}),
    ]
    presets = [
        {"id": "santai", "nama": "Santai", "ket": "Masuk rumah tidak harus pas dan tidak ada hukuman tiga kali 6.",
         "nilai": {"pas": False, "tiga_enam": False}},
        {"id": "kilat", "nama": "Kilat", "ket": "Dadu dilempar otomatis.", "nilai": {"lempar_otomatis": True}},
    ]
    aturan = """
**Ludo** (papan silang untuk 2–4 pemain, papan heksagon 6 lengan untuk 5–6 pemain):
- Tiap pemain punya 4 bidak di kandang. Di giliranmu tekan **Lempar**, lalu pilih bidak yang dijalankan sebanyak angka dadu.
  Kalau langkah sahnya cuma satu, bidak bergerak sendiri; kalau tidak ada langkah sah, giliran lewat.
- Bidak **keluar kandang hanya dengan 6** (ke petak start). **Dapat 6 → lempar lagi**, tapi **tiga kali 6 berturut-turut** membuat
  giliranmu hangus.
- Mendarat di petak berisi bidak lawan → **semua bidak lawan di petak itu pulang ke kandang**, dan kamu lempar lagi. Kecuali di
  **petak aman**: petak start dan petak bintang ⭐ (8 petak setelah start). Bidak sendiri boleh menumpuk.
- Setelah satu putaran, bidak masuk **lajur rumah** (warna sendiri) lalu ke **rumah** di tengah. Masuk rumah **harus pas**.
  Bidak masuk rumah → lempar lagi.
- Menang: semua bidak sampai rumah. Bawaannya game selesai begitu ada juara 1; sisanya diurutkan dari kemajuan bidak.

**Ular Tangga** (papan 10×10, ular & tangga acak tiap game):
- Lempar dadu, bidak maju otomatis. Berhenti di kaki **tangga** → naik; berhenti di kepala **ular** → turun.
- Yang pertama sampai **petak 100** menang (bawaan: harus pas; kalau lebih, bidak tidak bergerak).
"""
    format_aksi = """- `"lempar"` saat `info()["fase"] == "lempar"` (mode Ular Tangga selalu cukup `"lempar"`).
- `{"gerak": 2}` saat `info()["fase"] == "gerak"`: jalankan bidak nomor 2 (mulai dari 0). Pilihan yang sah ada di `langkah_sah()`."""
    format_info = """```
{ "mode": "ludo", "giliran": 1, "fase": "lempar" | "gerak", "dadu": 6 atau None, "enam_beruntun": 1,
  "peta": {"n": 4, "L": 52, "lengan": [0, 2], "start": [8, 34], "bintang": [16, 42], "aman": [8, 16, 34, 42]},
  "bidak": [[-1, 5, 51, 56], ...],     # posisi relatif tiap bidak: -1 kandang, 0..L-2 lintasan, L-1..L+3 lajur rumah, L+4 rumah
  "global": [[None, 13, None, None], ...],   # nomor petak lintasan global (None = kandang/lajur/rumah)
  "selesai": ["Budi"], "riwayat": [...] }
Mode Ular Tangga: "posisi": [0, 37, ...], "ular": [[kepala, ekor], ...], "tangga": [[bawah, atas], ...]
```"""
    lib_docs = [
        {"nama": "fase", "jenis": "fungsi", "tanda": "fase()", "ket": '"lempar" atau "gerak".'},
        {"nama": "dadu", "jenis": "fungsi", "tanda": "dadu()", "ket": "Angka dadu yang baru dilempar (None sebelum melempar)."},
        {"nama": "langkah_sah", "jenis": "fungsi", "tanda": "langkah_sah()",
         "ket": "Langkah yang sah: [{'bidak': b, 'dari': r, 'ke': r_baru, 'makan': jumlah_bidak_lawan, 'aman': bool, 'keluar': bool, 'rumah': bool}, ...]."},
        {"nama": "bidak", "jenis": "fungsi", "tanda": "bidak(p)", "ket": "Posisi relatif bidak pemain p (tanpa argumen = bidakmu)."},
        {"nama": "ancaman", "jenis": "fungsi", "tanda": "ancaman(r)",
         "ket": "Banyaknya bidak lawan yang berada 1–6 petak di belakang posisi relatif r milikmu (bisa memakanmu). 0 di petak aman."},
        {"nama": "panjang", "jenis": "fungsi", "tanda": "panjang()", "ket": "L = panjang lintasan (52 atau 78). Rumah di L+4."},
    ]
    templates = [
        {"id": "pemburu", "nama": "Pemburu", "ket": "Makan bidak lawan > keluar kandang > masuk petak aman > majukan bidak terdepan.", "kode": '''def aksi():
    if fase() == "lempar":
        return "lempar"
    sah = langkah_sah()
    terbaik = sah[0]
    def nilai(l):
        return (l["makan"] * 1000) + (500 if l["keluar"] else 0) + (200 if l["aman"] else 0) + l["dari"]
    for l in sah:
        if nilai(l) > nilai(terbaik):
            terbaik = l
    return {"gerak": terbaik["bidak"]}
'''},
        {"id": "aman", "nama": "Aman", "ket": "Utamakan petak aman dan menjauh dari bidak lawan di belakang.", "kode": '''def aksi():
    if fase() == "lempar":
        return "lempar"
    sah = langkah_sah()
    terbaik = sah[0]
    def nilai(l):
        v = 0
        if l["rumah"]:
            v += 900
        if l["aman"]:
            v += 400
        v -= ancaman(l["ke"]) * 300
        v += ancaman(l["dari"]) * 200 if l["dari"] >= 0 else 0
        v += l["makan"] * 250
        if l["keluar"]:
            v += 150
        return v + l["ke"]
    for l in sah:
        if nilai(l) > nilai(terbaik):
            terbaik = l
    return {"gerak": terbaik["bidak"]}
'''},
        {"id": "pelari", "nama": "Pelari", "ket": "Selalu majukan bidak terdepan (keluar kandang kalau belum ada yang jalan).", "kode": '''def aksi():
    if fase() == "lempar":
        return "lempar"
    sah = langkah_sah()
    terbaik = sah[0]
    for l in sah:
        if l["dari"] > terbaik["dari"]:
            terbaik = l
    return {"gerak": terbaik["bidak"]}
'''},
    ]

    # ------------------------------------------------------------ geometri
    @staticmethod
    def n_lengan(cfg, n_pemain) -> int:
        return 6 if (cfg.get("papan") == "enam" or n_pemain > 4) else 4

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n, "giliran": 0,
                             "fase": "lempar", "dadu": None, "enam": 0, "n_lempar": 0, "selesai_urut": [],
                             "selesai": False, "riwayat": [], "lalu": None, "langkah_no": 0}
        if cfg["mode"] == "ludo":
            nl = self.n_lengan(cfg, n)
            L = 13 * nl
            lengan = LENGAN[nl][n]
            s.update({"nl": nl, "L": L, "lengan": lengan, "start": [(13 * k + 8) % L for k in lengan],
                      "bidak": [[-1] * cfg["bidak"] for _ in range(n)]})
        else:
            if cfg["papan_ular"] == "tetap":
                ular, tangga = [list(x) for x in ULAR_TETAP], [list(x) for x in TANGGA_TETAP]
            else:
                ular, tangga = papan_ular_acak(rng(s, "papan_ular"))
            s.update({"ular": ular, "tangga": tangga, "posisi": [0] * n})
        if self._otomatis(s):
            s["_awal"] = self._jalan_otomatis(s, [])
        return s

    def _otomatis(self, s) -> bool:
        return s["cfg"]["mode"] == "ludo" and s["cfg"]["lempar_otomatis"]

    def _aman_set(self, s) -> set[int]:
        if not s["cfg"]["aman"]:
            return set()
        L = s["L"]
        return {(13 * k + 8) % L for k in range(s["nl"])} | {(13 * k + 16) % L for k in range(s["nl"])}

    def _global(self, s, p, r) -> int | None:
        L = s["L"]
        return (s["start"][p] + r) % L if 0 <= r <= L - 2 else None

    def _di(self, s, g) -> list[tuple[int, int]]:
        """Bidak (pemain, nomor) yang berada di petak lintasan global g."""
        return [(q, b) for q in range(s["n"]) for b, r in enumerate(s["bidak"][q]) if self._global(s, q, r) == g]

    def _legal(self, s, p) -> list[dict[str, Any]]:
        d = s["dadu"]
        if d is None:
            return []
        L, aman, out, dilihat = s["L"], self._aman_set(s), [], set()
        for b, r in enumerate(s["bidak"][p]):
            if r == L + 4:
                continue
            if r == -1:
                if d != 6:
                    continue
                ke = 0
            else:
                ke = r + d
                if ke > L + 4:
                    if s["cfg"]["pas"]:
                        continue
                    ke = L + 4
            if (r, ke) in dilihat:      # dua bidak di petak yang sama = langkah yang sama
                continue
            dilihat.add((r, ke))
            g = self._global(s, p, ke)
            makan = 0
            if g is not None and g not in aman:
                makan = sum(1 for q, _ in self._di(s, g) if q != p)
            out.append({"bidak": b, "dari": r, "ke": ke, "makan": makan,
                        "aman": g is None or g in aman, "keluar": r == -1, "rumah": ke == L + 4})
        return out

    # ------------------------------------------------------------ alur giliran
    def _lempar(self, s) -> int:
        d = rng(s, "dadu", s["n_lempar"]).randint(1, 6)
        s["n_lempar"] += 1
        s["dadu"] = d
        return d

    def _berikut(self, s, ev, lagi=False) -> list[dict[str, Any]]:
        """Akhiri langkah: pemain yang sama lempar lagi, atau giliran pindah ke pemain berikutnya yang belum selesai."""
        s["dadu"] = None
        if s["selesai"]:
            return ev
        p = s["giliran"]
        if not lagi or p in s["selesai_urut"]:
            s["enam"] = 0
            n = s["n"]
            for k in range(1, n + 1):
                q = (p + k) % n
                if q not in s["selesai_urut"]:
                    s["giliran"] = q
                    break
        s["fase"] = "lempar"
        return ev

    def _jalan_otomatis(self, s, ev) -> list[dict[str, Any]]:
        """Lempar otomatis: dadu langsung dilempar di awal giliran. Lewat & langkah tunggal juga otomatis, jadi
        beberapa giliran bisa berjalan beruntun sampai ada pemain yang harus memilih bidak (dibatasi 40 lemparan per
        langkah; sisanya menunggu aksi "lempar" biasa)."""
        k = 0
        while self._otomatis(s) and not s["selesai"] and s["fase"] == "lempar" and k < 40:
            self._setelah_lempar(s, ev)
            k += 1
        return ev

    def _setelah_lempar(self, s, ev) -> list[dict[str, Any]]:
        p, nm = s["giliran"], s["names"][s["giliran"]]
        d = self._lempar(s)
        cfg = s["cfg"]
        ev.append({"jenis": "ld_lempar", "p": p, "nama": nm, "dadu": d})
        if s["cfg"]["mode"] == "ular":
            return self._gerak_ular(s, p, d, ev)
        s["enam"] = s["enam"] + 1 if d == 6 else 0
        if d == 6 and cfg["tiga_enam"] and s["enam"] >= 3:
            ev.append({"jenis": "ld_tiga_enam", "p": p, "nama": nm})
            return self._berikut(s, ev)
        sah = self._legal(s, p)
        if not sah:
            ev.append({"jenis": "ld_lewat", "p": p, "nama": nm, "dadu": d})
            return self._berikut(s, ev, lagi=d == 6 and cfg["enam_lagi"])
        if len(sah) == 1:
            return self._gerak(s, p, sah[0], ev, otomatis=True)
        s["fase"] = "gerak"
        return ev

    def _gerak(self, s, p, lg, ev, otomatis=False) -> list[dict[str, Any]]:
        L, cfg, nm = s["L"], s["cfg"], s["names"][p]
        b, ke = lg["bidak"], lg["ke"]
        dari = s["bidak"][p][b]
        s["bidak"][p][b] = ke
        g = self._global(s, p, ke)
        dimakan = []
        if g is not None and g not in self._aman_set(s):
            for q, bq in self._di(s, g):
                if q != p:
                    s["bidak"][q][bq] = -1
                    dimakan.append(s["names"][q])
        s["lalu"] = {"p": p, "bidak": b, "dari": dari, "ke": ke}
        s["langkah_no"] += 1
        ev.append({"jenis": "ld_gerak", "p": p, "nama": nm, "bidak": b, "dari": dari, "ke": ke, "dadu": s["dadu"],
                   "otomatis": otomatis, "keluar": dari == -1})
        if dimakan:
            ev.append({"jenis": "ld_makan", "p": p, "nama": nm, "korban": dimakan})
        rumah = ke == L + 4
        if rumah:
            ev.append({"jenis": "ld_rumah", "p": p, "nama": nm, "bidak": b})
            if all(r == L + 4 for r in s["bidak"][p]):
                s["selesai_urut"].append(p)
                ev.append({"jenis": "ld_juara", "p": p, "nama": nm, "peringkat": len(s["selesai_urut"])})
                sisa = [q for q in range(s["n"]) if q not in s["selesai_urut"]]
                if not cfg["sampai_habis"] or len(sisa) <= 1:
                    s["selesai"] = True
                    s["fase"] = "selesai"
                    ev.append({"jenis": "ld_akhir", "pemenang": s["names"][s["selesai_urut"][0]]})
                    return ev
        lagi = (s["dadu"] == 6 and cfg["enam_lagi"]) or (bool(dimakan) and cfg["makan_lagi"]) or (rumah and cfg["rumah_lagi"])
        if lagi and s["dadu"] != 6:
            s["enam"] = 0
        return self._berikut(s, ev, lagi=lagi)

    def _gerak_ular(self, s, p, d, ev) -> list[dict[str, Any]]:
        nm, cfg = s["names"][p], s["cfg"]
        dari = s["posisi"][p]
        ke = dari + d
        if ke > 100:
            if cfg["pas100"]:
                ev.append({"jenis": "ul_mantul", "p": p, "nama": nm, "dadu": d, "posisi": dari})
                return self._berikut(s, ev, lagi=d == 6 and cfg["enam_lagi_ular"])
            ke = 100
        ev.append({"jenis": "ul_jalan", "p": p, "nama": nm, "dari": dari, "ke": ke, "dadu": d})
        akhir = ke
        for kepala, ekor in s["ular"]:
            if ke == kepala:
                akhir = ekor
                ev.append({"jenis": "ul_ular", "p": p, "nama": nm, "dari": kepala, "ke": ekor})
        for bawah, atas in s["tangga"]:
            if ke == bawah:
                akhir = atas
                ev.append({"jenis": "ul_tangga", "p": p, "nama": nm, "dari": bawah, "ke": atas})
        s["posisi"][p] = akhir
        s["lalu"] = {"p": p, "dari": dari, "ke": ke, "akhir": akhir}
        s["langkah_no"] += 1
        if akhir == 100:
            s["selesai_urut"].append(p)
            s["selesai"] = True
            s["fase"] = "selesai"
            s["dadu"] = None
            ev.append({"jenis": "ld_akhir", "pemenang": nm})
            return ev
        return self._berikut(s, ev, lagi=d == 6 and cfg["enam_lagi_ular"])

    # ------------------------------------------------------------ kontrak
    def pending(self, s):
        return [] if s["selesai"] else [s["giliran"]]

    def public(self, s):
        n = s["n"]
        v: dict[str, Any] = {"mode": s["cfg"]["mode"], "giliran": s["giliran"], "fase": s["fase"], "dadu": s["dadu"],
                             "enam_beruntun": s["enam"], "selesai": [s["names"][p] for p in s["selesai_urut"]],
                             "lalu": dict(s["lalu"]) if s["lalu"] else None,
                             "kunci_giliran": f"{s['giliran']}:{s['n_lempar']}:{s['fase']}"}
        if s["cfg"]["mode"] == "ludo":
            aman = sorted(self._aman_set(s))
            v.update({
                "peta": {"n": s["nl"], "L": s["L"], "lengan": list(s["lengan"]), "start": list(s["start"]),
                         "bintang": [(st + 8) % s["L"] for st in s["start"]],
                         "bintang_semua": [(13 * k + 16) % s["L"] for k in range(s["nl"])] if s["cfg"]["aman"] else [],
                         "aman": aman},
                "bidak": [list(x) for x in s["bidak"]],
                "global": [[self._global(s, p, r) for r in s["bidak"][p]] for p in range(n)],
                "sah": self._legal(s, s["giliran"]) if s["fase"] == "gerak" else [],
                "kemajuan": self.scores(s),
            })
        else:
            v.update({"posisi": list(s["posisi"]), "ular": [list(x) for x in s["ular"]],
                      "tangga": [list(x) for x in s["tangga"]]})
        return v

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if s["fase"] == "lempar":
            if a == "lempar" or a is True or (isinstance(a, dict) and a.get("lempar") is True and len(a) == 1):
                return "lempar"
            raise ActionError('Lempar dadu dulu: kirim "lempar".')
        if isinstance(a, dict) and "gerak" in a:
            a = a["gerak"]
        b = as_int(a, "nomor bidak")
        sah = self._legal(s, p)
        for lg in sah:
            if lg["bidak"] == b:
                return {"gerak": b}
        # bidak lain di petak yang sama dengan langkah sah = langkah yang sama
        if 0 <= b < len(s["bidak"][p]):
            for lg in sah:
                if lg["dari"] == s["bidak"][p][b]:
                    return {"gerak": lg["bidak"]}
        raise ActionError(f"Bidak itu tidak bisa jalan. Pilihan: {[lg['bidak'] for lg in sah]}")

    def default(self, s, p):
        if s["fase"] == "lempar":
            return "lempar"
        sah = self._legal(s, p)
        best = max(sah, key=lambda lg: (lg["makan"], lg["keluar"], lg["aman"], lg["dari"], -lg["bidak"]))
        return {"gerak": best["bidak"]}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = s.pop("_awal", [])
        if s["selesai"]:
            return ev
        p = s["giliran"]
        a = actions.get(p)
        try:
            a = self.validate(s, p, a)
        except ActionError:
            a = self.default(s, p)
        if a == "lempar":
            self._setelah_lempar(s, ev)
        else:
            lg = next(x for x in self._legal(s, p) if x["bidak"] == a["gerak"])
            self._gerak(s, p, lg, ev)
        return self._jalan_otomatis(s, ev)

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        if s["cfg"]["mode"] == "ular":
            return [float(x) for x in s["posisi"]]
        return [float(sum(r + 1 for r in s["bidak"][p] if r >= 0)) for p in range(s["n"])]

    def tiebreak(self, s):
        urut = s["selesai_urut"]
        return [100 - urut.index(p) if p in urut else 0 for p in range(s["n"])]

    def reveal(self, s):
        return {"selesai": [s["names"][p] for p in s["selesai_urut"]], "lemparan": s["n_lempar"]}

    def bot_library(self, s, p, obs):
        def fase():
            return s["fase"]

        def dadu():
            return s["dadu"]

        def langkah_sah():
            return [dict(x) for x in self._legal(s, p)] if s["cfg"]["mode"] == "ludo" else []

        def bidak(q=None):
            if s["cfg"]["mode"] != "ludo":
                return []
            q = p if q is None else as_int(q, "nomor kursi")
            if not 0 <= q < s["n"]:
                raise ActionError(f"tidak ada kursi nomor {q}")
            return list(s["bidak"][q])

        def ancaman(r):
            if s["cfg"]["mode"] != "ludo":
                return 0
            g = self._global(s, p, as_int(r, "posisi"))
            if g is None or g in self._aman_set(s):
                return 0
            L, k = s["L"], 0
            for q in range(s["n"]):
                if q == p:
                    continue
                for rq in s["bidak"][q]:
                    gq = self._global(s, q, rq)
                    if gq is not None and 1 <= (g - gq) % L <= 6 and rq + (g - gq) % L <= L - 2:
                        k += 1
            return k

        def panjang():
            return s.get("L", 100)

        return {"fase": fase, "dadu": dadu, "langkah_sah": langkah_sah, "bidak": bidak, "ancaman": ancaman, "panjang": panjang}
