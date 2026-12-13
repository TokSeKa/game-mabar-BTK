"""Ikut Arus (gaya Herd Mentality): jawab pertanyaan sama seperti kebanyakan orang.

Semua menjawab serentak; jawaban dikelompokkan otomatis, lalu juri ronde (kursi bergilir) boleh menggabung/memisah kelompok.
Kelompok terbesar yang tunggal dapat +1 per anggota. Satu-satunya orang yang jawabannya beda sendiri memegang 🐐 Kambing
Belang, dan pemegang kambing tidak bisa menang. Khusus manusia; urutan soal dari seed.
"""

from __future__ import annotations

import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

DATA = Path(__file__).parent / "data" / "arus.txt"
JAWAB_MAKS = 30
RAPIKAN_MAKS = 40       # aksi juri per ronde (pengaman)


@lru_cache(maxsize=1)
def bank_soal() -> list[str]:
    return [b.strip() for b in DATA.read_text(encoding="utf-8").splitlines() if b.strip()]


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"[^a-z0-9\s]", " ", t)
    return " ".join(t.split())


def bersih_soal(v: Any) -> str:
    out = []
    for b in str(v or "").splitlines():
        b = " ".join(b.split())
        if 5 <= len(b) <= 80 and b not in out:
            out.append(b)
        if len(out) >= 100:
            break
    return "\n".join(out)


class IkutArus(Game):
    id = "arus"
    nama = "Ikut Arus"
    ringkas = "Jawab pertanyaan sama seperti kebanyakan orang. Mayoritas dapat poin, yang beda sendiri memegang 🐐 kambing. Gaya Herd Mentality, 3–20 orang."
    kategori = "simultan"
    min_pemain = 3
    max_pemain = 20
    bot = False
    timer = 30
    label_skor = "Poin"
    jeda_pada, jeda_hasil = ("ia_hasil",), 6
    hint_aksi = '{"jawab": "teks"}; juri: {"gabung": [a, b]}, {"pisah": [kelompok, kursi]}, {"selesai": true}'
    settings = [
        Setting("target", "Poin untuk menang", "int", 8, 5, 15),
        Setting("kambing", "Kambing Belang 🐐", "bool", True, grup="aturan",
                ket="Satu-satunya orang yang jawabannya beda sendiri memegang kambing; pemegang kambing tidak bisa menang."),
        Setting("sumber", "Sumber pertanyaan", "pilihan", "bank", grup="aturan",
                pilihan=[["bank", "Bank bawaan"], ["kustom", "Pertanyaan kustom"], ["campur", "Campur"]]),
        Setting("pertanyaan", "Pertanyaan kustom (satu per baris)", "teks", "", grup="aturan", cleaner=bersih_soal,
                jika={"sumber": ["kustom", "campur"]}, ket="5–80 huruf per baris, maksimal 100. Kurang dari 3 → bank bawaan ikut dipakai."),
        Setting("waktu_rapikan", "Waktu juri merapikan (detik per aksi)", "int", 45, 15, 120, grup="aturan"),
        Setting("ronde_maks", "Ronde maksimal", "int", 20, 5, 40, grup="aturan"),
    ]
    aturan = """
- Tiap ronde muncul satu pertanyaan, misalnya *Sebut buah yang paling enak*. Semua menjawab **bersamaan** (maksimal 30 huruf).
  Tujuannya **menjawab sama seperti kebanyakan orang**. Jawaban kosong = tidak ikut ronde itu.
- Jawaban dikelompokkan otomatis (huruf besar/kecil dan tanda baca diabaikan). Lalu **juri ronde** (bergiliran) boleh
  **menggabung** jawaban yang maknanya sama ("semangka" + "buah semangka") atau **memisahkan**, lalu menekan **Selesai**.
- **Kelompok terbesar** (harus satu-satunya yang terbesar, minimal 2 orang) → semua anggotanya **+1 poin**. Kalau seri, tidak
  ada yang dapat poin.
- 🐐 **Kambing Belang**: kalau tepat satu orang jawabannya beda sendiri, kambing pindah ke orang itu. Kalau tidak, kambing tetap.
- **Menang**: yang pertama mencapai **8 poin** (bisa diatur) **dan tidak sedang memegang kambing**, dicek di akhir ronde.
  Pengaman: maksimal 20 ronde, lalu peringkat dari poin.
"""
    format_aksi = """- Saat menjawab: `{"jawab": "semangka"}`.
- Juri saat merapikan: `{"gabung": [id_a, id_b]}` (gabungkan kelompok b ke a), `{"pisah": [id_kelompok, kursi]}`, `{"selesai": true}`."""

    # ------------------------------------------------------------ util
    def _soal_semua(self, cfg) -> list[str]:
        kustom = [b for b in str(cfg.get("pertanyaan") or "").splitlines() if b]
        if cfg["sumber"] == "kustom" and len(kustom) >= 3:
            return kustom
        if cfg["sumber"] in ("kustom", "campur"):
            return list(dict.fromkeys(kustom + bank_soal()))
        return bank_soal()

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n, "ronde": 0, "fase": "jawab",
                             "soal": "", "jawaban": {}, "kelompok": [], "juri": 0, "skor": [0] * n, "mayor": [0] * n,
                             "kambing": None, "riwayat": [], "selesai": False, "pemenang": None, "aksi_juri": 0, "id_baru": 0}
        semua = self._soal_semua(cfg)
        urut = list(range(len(semua)))
        rng(s, "soal").shuffle(urut)
        s["soal_semua"], s["urut"] = semua, urut
        self._ronde_baru(s, [])
        return s

    def _ronde_baru(self, s, ev):
        s["ronde"] += 1
        s["fase"], s["jawaban"], s["kelompok"], s["aksi_juri"] = "jawab", {}, [], 0
        s["juri"] = (s["ronde"] - 1) % s["n"]
        s["soal"] = s["soal_semua"][s["urut"][(s["ronde"] - 1) % len(s["urut"])]]
        ev.append({"jenis": "ia_ronde", "ronde": s["ronde"], "soal": s["soal"], "juri": s["names"][s["juri"]]})

    def _kelompokkan(self, s):
        grup: dict[str, dict[str, Any]] = {}
        for p in sorted(int(k) for k in s["jawaban"]):
            teks = s["jawaban"][str(p)]
            k = norm(teks)
            if k not in grup:
                s["id_baru"] += 1
                grup[k] = {"id": s["id_baru"], "label": teks, "anggota": []}
            grup[k]["anggota"].append(p)
        s["kelompok"] = list(grup.values())

    def _cari(self, s, gid):
        for g in s["kelompok"]:
            if g["id"] == gid:
                return g
        return None

    def _hasil(self, s, ev):
        n = s["n"]
        kel = [g for g in s["kelompok"] if g["anggota"]]
        ukuran = sorted((len(g["anggota"]) for g in kel), reverse=True)
        menang = None
        if ukuran and ukuran[0] >= 2 and (len(ukuran) == 1 or ukuran[1] < ukuran[0]):
            menang = next(g for g in kel if len(g["anggota"]) == ukuran[0])
            for p in menang["anggota"]:
                s["skor"][p] += 1
                s["mayor"][p] += 1
        sendiri = [g for g in kel if len(g["anggota"]) == 1]
        kambing_baru = None
        if s["cfg"]["kambing"] and len(sendiri) == 1 and len(kel) > 1:
            kambing_baru = sendiri[0]["anggota"][0]
            if kambing_baru != s["kambing"]:
                s["kambing"] = kambing_baru
                ev.append({"jenis": "ia_kambing", "nama": s["names"][kambing_baru]})
        s["riwayat"].append({"ronde": s["ronde"], "soal": s["soal"], "menang": menang["label"] if menang else None,
                             "poin": [s["names"][p] for p in (menang["anggota"] if menang else [])],
                             "kambing": s["names"][s["kambing"]] if s["kambing"] is not None else None})
        ev.append({"jenis": "ia_hasil", "ronde": s["ronde"], "menang": menang["label"] if menang else None,
                   "jumlah": len(menang["anggota"]) if menang else 0, "seri": menang is None and bool(ukuran) and ukuran[0] >= 2})
        s["fase"] = "hasil"
        layak = [p for p in range(n) if s["skor"][p] >= s["cfg"]["target"] and p != s["kambing"]]
        if layak:
            s["pemenang"] = max(layak, key=lambda p: (s["skor"][p], s["mayor"][p], -p))
            s["selesai"] = True
        elif s["ronde"] >= s["cfg"]["ronde_maks"]:
            s["selesai"] = True
        if s["selesai"]:
            ev.append({"jenis": "ia_akhir", "pemenang": s["names"][self.result(s)["pemenang"]]})
        else:
            self._ronde_baru(s, ev)

    # ------------------------------------------------------------ kontrak
    def pending(self, s):
        if s["selesai"]:
            return []
        if s["fase"] == "rapikan":
            return [s["juri"]]
        return list(range(s["n"]))

    def batas_waktu(self, s, p):
        return float(s["cfg"]["waktu_rapikan"]) if s["fase"] == "rapikan" else None

    def _view(self, s, saya):
        terbuka = s["fase"] != "jawab" or saya == "semua"
        v = {"ronde": s["ronde"], "soal": s["soal"], "fase": s["fase"], "juri": s["juri"], "target": s["cfg"]["target"],
             "skor": list(s["skor"]), "kambing": s["kambing"], "riwayat": [dict(r) for r in s["riwayat"][-8:]],
             "kelompok": [{"id": g["id"], "label": g["label"], "anggota": list(g["anggota"])} for g in s["kelompok"]] if terbuka else [],
             "jawaban": {k: v for k, v in s["jawaban"].items()} if terbuka else {},
             "kunci_giliran": f"{s['ronde']}:{s['fase']}:{s['aksi_juri']}"}
        if isinstance(saya, int) and not terbuka and str(saya) in s["jawaban"]:
            v["jawaban"] = {str(saya): s["jawaban"][str(saya)]}
        return v

    def public(self, s):
        return self._view(s, None)

    def full_view(self, s):
        return self._view(s, "semua")

    def observe(self, s, p):
        return {**self._view(s, p), "saya": p, "nama_saya": s["names"][p]}

    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Belum giliranmu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        if s["fase"] == "jawab":
            t = a.get("jawab", "")
            if not isinstance(t, str):
                raise ActionError("Jawaban harus berupa teks.")
            return {"jawab": " ".join(t.split())[:JAWAB_MAKS]}
        if a.get("selesai") is True:
            return {"selesai": True}
        if "gabung" in a:
            x = a["gabung"]
            if not isinstance(x, (list, tuple)) or len(x) != 2:
                raise ActionError('"gabung" berbentuk [id_a, id_b].')
            ga, gb = as_int(x[0], "id"), as_int(x[1], "id")
            if ga == gb or not self._cari(s, ga) or not self._cari(s, gb):
                raise ActionError("Pilih dua kelompok yang berbeda.")
            return {"gabung": [ga, gb]}
        if "pisah" in a:
            x = a["pisah"]
            if not isinstance(x, (list, tuple)) or len(x) != 2:
                raise ActionError('"pisah" berbentuk [id_kelompok, kursi].')
            gid, q = as_int(x[0], "id"), as_int(x[1], "kursi")
            g = self._cari(s, gid)
            if not g or q not in g["anggota"] or len(g["anggota"]) < 2:
                raise ActionError("Pemain itu tidak ada di kelompok tersebut (atau dia sendirian).")
            return {"pisah": [gid, q]}
        raise ActionError("Aksi juri: gabung, pisah, atau selesai.")

    def default(self, s, p):
        return {"jawab": ""} if s["fase"] == "jawab" else {"selesai": True}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        if s["fase"] == "jawab":
            for p in range(s["n"]):
                try:
                    a = self.validate(s, p, actions.get(p))
                except ActionError:
                    a = {"jawab": ""}
                if norm(a["jawab"]):
                    s["jawaban"][str(p)] = a["jawab"]
            self._kelompokkan(s)
            s["fase"] = "rapikan"
            ev.append({"jenis": "ia_rapikan", "juri": s["names"][s["juri"]], "kelompok": len(s["kelompok"])})
            if len(s["kelompok"]) <= 1:
                self._hasil(s, ev)
            return ev
        j = s["juri"]
        try:
            a = self.validate(s, j, actions.get(j))
        except ActionError:
            a = {"selesai": True}
        s["aksi_juri"] += 1
        if "gabung" in a:
            ga, gb = (self._cari(s, x) for x in a["gabung"])
            ga["anggota"] = sorted(ga["anggota"] + gb["anggota"])
            s["kelompok"].remove(gb)
            ev.append({"jenis": "ia_gabung", "juri": s["names"][j], "a": ga["label"], "b": gb["label"]})
        elif "pisah" in a:
            g = self._cari(s, a["pisah"][0])
            q = a["pisah"][1]
            g["anggota"].remove(q)
            s["id_baru"] += 1
            s["kelompok"].append({"id": s["id_baru"], "label": s["jawaban"][str(q)], "anggota": [q]})
            ev.append({"jenis": "ia_pisah", "juri": s["names"][j], "nama": s["names"][q]})
        if a.get("selesai") or s["aksi_juri"] >= RAPIKAN_MAKS:
            self._hasil(s, ev)
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    def tiebreak(self, s):
        return [s["mayor"][p] - (1000 if p == s["kambing"] else 0) for p in range(s["n"])]

    def result(self, s):
        r = super().result(s)
        if s.get("pemenang") is not None:
            w = s["pemenang"]
            r["ranking"] = [w] + [p for p in r["ranking"] if p != w]
            r["pemenang"] = w
        return r

    def reveal(self, s):
        return {"riwayat": [dict(x) for x in s["riwayat"]],
                "kambing": s["names"][s["kambing"]] if s["kambing"] is not None else None}
