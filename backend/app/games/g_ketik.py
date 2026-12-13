"""Adu Ketik (gaya TypeRacer): semua mengetik teks yang sama secepat dan setepat mungkin.

Mode kata acak (40 kata dari ±1.000 kata umum), kalimat (paragraf buatan sendiri), atau angka & simbol. Huruf salah harus dihapus
dulu sebelum bisa maju. Mode mandiri: tiap pemain mengirim progres sendiri; waktu diukur di browser sejak hitung mundur selesai.
Poin per ronde menurut urutan selesai 10/7/5/4/3/2/1. Teks dibangkitkan lewat rng(state).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from .base import ActionError, Game, Setting, as_int, rng

DATA = Path(__file__).parent / "data"
POIN = [10, 7, 5, 4, 3, 2, 1]
BATAS_MS = 90_000
MS_PER_HURUF_MIN = 50          # lebih cepat dari 20 huruf/detik dianggap tidak wajar


@lru_cache(maxsize=1)
def daftar_kata() -> list[str]:
    return [b.strip() for b in (DATA / "ketik_kata.txt").read_text(encoding="utf-8").splitlines() if b.strip()]


@lru_cache(maxsize=1)
def daftar_kalimat() -> list[str]:
    return [b.strip() for b in (DATA / "ketik_kalimat.txt").read_text(encoding="utf-8").splitlines() if b.strip()]


def teks_angka(r) -> str:
    pola = [
        lambda: str(r.randint(1, 999)),
        lambda: f"{r.randint(1, 99)}.{r.randint(0, 999):03d}",
        lambda: f"Rp{r.randint(1, 99)}.{r.randint(0, 9)}00",
        lambda: f"{r.randint(0, 23):02d}:{r.randint(0, 59):02d}",
        lambda: f"{r.randint(1, 100)}%",
        lambda: f"#{r.randint(1, 99)}",
        lambda: f"({r.randint(1, 9)}+{r.randint(1, 9)})",
        lambda: f"{r.randint(2, 9)}x{r.randint(2, 9)}={r.randint(4, 81)}",
        lambda: f"{r.randint(1, 31)}/{r.randint(1, 12)}/{r.randint(1990, 2030)}",
        lambda: f"@{r.choice(['kita', 'ayo', 'mabar', 'arena', 'teman'])}{r.randint(1, 99)}",
        lambda: f"{r.randint(1, 9)},{r.randint(0, 99):02d}",
        lambda: r.choice(["&", "*", "!", "?", "-", "_", "=", "+"]) * 2,
    ]
    return " ".join(r.choice(pola)() for _ in range(22))


def kecepatan(benar: int, ms: int) -> float:
    """Kata per menit bersih: (huruf benar / 5) per menit."""
    return round((benar / 5) / (max(ms, 1) / 60000), 1)


def ketepatan(benar: int, ketik: int) -> float:
    return round(100 * benar / ketik, 1) if ketik > 0 else 0.0


class AduKetik(Game):
    id = "ketik"
    nama = "Adu Ketik"
    ringkas = "Balapan mengetik: siapa paling cepat dan tepat menyelesaikan teks yang sama? Kata acak, kalimat, atau angka & simbol. 1–12 orang."
    kategori = "simultan"
    mandiri = True
    min_pemain = 1
    max_pemain = 12
    bot = False
    timer = 90
    label_skor = "Poin"
    jeda_pada, jeda_hasil = ("kt_hasil",), 6
    hint_aksi = '{"siap": true}, {"maju": n, "ms": t}, {"selesai": ms, "salah": k, "ketik": t}'
    settings = [
        Setting("mode", "Teks", "pilihan", "kata",
                pilihan=[["kata", "Kata acak (40 kata)"], ["kalimat", "Kalimat (paragraf)"], ["angka", "Angka & simbol"]]),
        Setting("ronde", "Jumlah ronde", "int", 3, 1, 5),
    ]
    aturan = """
- Semua pemain mengetik **teks yang sama**. Tiap ronde: semua menekan **Siap**, hitung mundur 3-2-1, lalu balapan dimulai.
- Gaya TypeRacer: huruf yang salah ditandai **merah** dan harus **dihapus dulu** sebelum bisa maju. Tempel (paste) diblokir.
- **Kecepatan bersih** = (huruf benar ÷ 5) per menit (KPM). **Ketepatan** = huruf benar ÷ semua ketikan.
- **Poin ronde** menurut urutan selesai: 10, 7, 5, 4, 3, 2, 1. Yang belum selesai saat waktu habis (90 detik) diurutkan dari
  progresnya. Bawaan 3 ronde; poin terbanyak menang (seri: kecepatan rata-rata).
- Teks: **kata acak** (40 kata umum bahasa Indonesia), **kalimat** (paragraf pendek), atau **angka & simbol**.
"""
    format_aksi = """- Fase `siap`: `{"siap": true}`.
- Fase `jalan`: `{"maju": n, "ms": t}` (n = huruf benar sejauh ini, tidak boleh mundur), lalu
  `{"selesai": ms, "salah": k, "ketik": t}` saat teks selesai (atau waktu habis)."""

    # ------------------------------------------------------------ mulai
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n, "ronde": 0,
                             "poin": [0] * n, "kpm_total": [0.0] * n, "riwayat": [], "selesai": False,
                             "n_aksi": [0] * n}
        self._ronde_baru(s, [])
        return s

    def _teks(self, s) -> str:
        r = rng(s, "teks", s["ronde"])
        m = s["cfg"]["mode"]
        if m == "kalimat":
            return r.choice(daftar_kalimat())
        if m == "angka":
            return teks_angka(r)
        return " ".join(r.sample(daftar_kata(), 40))

    def _ronde_baru(self, s, ev):
        s["ronde"] += 1
        s.update(teks=self._teks(s), fase="siap", siap=[], progres=[0] * s["n"], hasil={}, urut=[])
        ev.append({"jenis": "kt_ronde", "ronde": s["ronde"]})

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        if s["selesai"]:
            return []
        if s["fase"] == "siap":
            return [p for p in range(s["n"]) if p not in s["siap"]]
        return [p for p in range(s["n"]) if str(p) not in s["hasil"]]

    def _view(self, s):
        return {"ronde": s["ronde"], "ronde_maks": s["cfg"]["ronde"], "mode": s["cfg"]["mode"], "fase": s["fase"],
                "teks": s["teks"], "siap": list(s["siap"]), "progres": list(s["progres"]),
                "hasil": {k: dict(v) for k, v in s["hasil"].items()}, "poin": list(s["poin"]),
                "riwayat": [dict(r) for r in s["riwayat"][-3:]], "selesai": s["selesai"], "batas_ms": BATAS_MS,
                "kunci_giliran": f"kt{s['ronde']}:{s['fase']}"}

    def public(self, s):
        return self._view(s)

    def full_view(self, s):
        return self._view(s)

    def observe(self, s, p):
        return {**self._view(s), "saya": p, "nama_saya": s["names"][p], "aksi_saya": s["n_aksi"][p]}

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Tunggu dulu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        L = len(s["teks"])
        if s["fase"] == "siap":
            if a.get("siap") is not True:
                raise ActionError('Kirim {"siap": true}.')
            return {"siap": True}
        if "maju" in a and "selesai" not in a:
            n = as_int(a["maju"], "progres")
            if n < s["progres"][p] or n > L:
                raise ActionError("Progres tidak sah (tidak boleh mundur atau melebihi teks).")
            ms = as_int(a.get("ms", 0), "waktu")
            return {"maju": n, "ms": max(0, ms)}
        if "selesai" in a:
            ms = as_int(a["selesai"], "waktu")
            salah = max(0, as_int(a.get("salah", 0), "salah"))
            ketik = max(0, as_int(a.get("ketik", 0), "ketikan"))
            maju = as_int(a.get("maju", L if ms < BATAS_MS else s["progres"][p]), "progres")
            maju = min(max(maju, s["progres"][p]), L)
            if maju >= L and ms < L * MS_PER_HURUF_MIN:
                raise ActionError("Terlalu cepat untuk manusia 😅")
            return {"selesai": min(max(ms, 0), BATAS_MS), "salah": salah, "ketik": max(ketik, maju), "maju": maju}
        raise ActionError('Kirim {"maju": n, "ms": t} atau {"selesai": ms, "salah": k, "ketik": t}.')

    def default(self, s, p):
        if s["fase"] == "siap":
            return {"siap": True}
        return {"selesai": BATAS_MS, "salah": 0, "ketik": s["progres"][p], "maju": s["progres"][p]}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        for p, a in sorted(actions.items()):
            if s["selesai"] or p not in self.pending(s):
                continue
            try:
                a = self.validate(s, p, a)
            except ActionError:
                a = self.default(s, p)
            s["n_aksi"][p] += 1
            self._satu(s, p, a, ev)
        return ev

    def _satu(self, s, p, a, ev):
        nm = s["names"]
        if "siap" in a:
            s["siap"].append(p)
            if len(s["siap"]) >= s["n"]:
                s["fase"] = "jalan"
                ev.append({"jenis": "kt_mulai", "ronde": s["ronde"]})
            return
        if "maju" in a and "selesai" not in a:
            s["progres"][p] = a["maju"]
            if a["ms"] >= BATAS_MS:         # waktu ronde habis (diukur di browser)
                self._catat_selesai(s, p, BATAS_MS, 0, a["maju"], a["maju"], ev)
            return
        self._catat_selesai(s, p, a["selesai"], a["salah"], a["ketik"], a["maju"], ev)

    def _catat_selesai(self, s, p, ms, salah, ketik, maju, ev):
        L = len(s["teks"])
        s["progres"][p] = maju
        tamat = maju >= L
        s["hasil"][str(p)] = {"ms": ms, "tamat": tamat, "maju": maju, "kpm": kecepatan(maju, ms),
                              "tepat": ketepatan(maju, max(ketik, maju)), "salah": salah}
        if tamat:
            ev.append({"jenis": "kt_finis", "p": s["names"][p], "kpm": kecepatan(maju, ms)})
        if len(s["hasil"]) >= s["n"]:
            self._akhir_ronde(s, ev)

    def _akhir_ronde(self, s, ev):
        h = s["hasil"]
        urut = sorted(range(s["n"]), key=lambda q: (0 if h[str(q)]["tamat"] else 1,
                                                    h[str(q)]["ms"] if h[str(q)]["tamat"] else -h[str(q)]["maju"], q))
        dapat = [0] * s["n"]
        for i, q in enumerate(urut):
            dapat[q] = POIN[i] if i < len(POIN) else 0
            s["poin"][q] += dapat[q]
            s["kpm_total"][q] += h[str(q)]["kpm"]
            h[str(q)]["poin"] = dapat[q]
            h[str(q)]["peringkat"] = i + 1
        s["riwayat"].append({"ronde": s["ronde"], "urut": urut, "hasil": {k: dict(v) for k, v in h.items()}})
        ev.append({"jenis": "kt_hasil", "ronde": s["ronde"], "juara": s["names"][urut[0]], "kpm": h[str(urut[0])]["kpm"]})
        if s["ronde"] >= s["cfg"]["ronde"]:
            s["selesai"] = True
            ev.append({"jenis": "kt_akhir"})
        else:
            self._ronde_baru(s, ev)

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["poin"]]

    def tiebreak(self, s):
        return list(s["kpm_total"])
