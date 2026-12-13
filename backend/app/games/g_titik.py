"""Tebak Titik Nusantara (gaya GeoGuessr teks): petunjuk nama tempat, semua pemain menaruh pin di peta Indonesia; makin dekat
makin banyak poin (5.000 × e^(−jarak/400 km)).

Data ±250 titik di data/titik.json (kota, gunung, wisata, kuliner), dibangkitkan skrip dari GeoNames, Wikipedia, dan Natural
Earth (lihat catatan vault). Satu langkah room = satu ronde; urutan soal dari rng(state).
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path
from typing import Any

from .base import ActionError, Game, Setting, rng

DATA = Path(__file__).parent / "data" / "titik.json"
BUJUR = (94.0, 141.5)
LINTANG = (-11.5, 6.5)
JENIS = {"kota": "Kota", "gunung": "Gunung", "wisata": "Tempat wisata", "kuliner": "Kuliner khas (titik = kota asal)"}
TINGKAT = ["mudah", "sedang", "sulit"]


@lru_cache(maxsize=1)
def bank_titik() -> list[dict[str, Any]]:
    return json.loads(DATA.read_text(encoding="utf-8"))


def jarak_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Jarak lingkaran besar (haversine), dalam km."""
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(min(1.0, math.sqrt(h)))


def poin_jarak(km: float) -> int:
    return int(round(5000 * math.exp(-km / 400)))


class TebakTitik(Game):
    id = "titik"
    nama = "Tebak Titik Nusantara"
    ringkas = "Tebak letak kota, gunung, tempat wisata, dan asal kuliner di peta Indonesia. Makin dekat pinmu, makin banyak poin. 1–12 orang."
    kategori = "simultan"
    min_pemain = 1
    max_pemain = 12
    bot = False
    timer = 30
    label_skor = "Poin"
    jeda_pada, jeda_hasil = ("tt_hasil",), 6
    hint_aksi = '{"titik": [lintang, bujur]} atau {"titik": null}'
    settings = [
        Setting("ronde", "Jumlah ronde", "int", 8, 5, 15),
        Setting("mode", "Jenis tempat", "pilihan", "campur",
                pilihan=[["campur", "Campur"], ["kota", "Kota"], ["wisata", "Tempat wisata"], ["gunung", "Gunung"],
                         ["kuliner", "Kuliner (kota asal)"]]),
        Setting("tingkat", "Tingkat", "pilihan", "sedang",
                pilihan=[["mudah", "Mudah (ibu kota provinsi & tempat terkenal)"], ["sedang", "Sedang"], ["sulit", "Sulit (semua)"]]),
    ]
    aturan = """
- Tiap ronde muncul satu **petunjuk teks**: nama kota, gunung, tempat wisata, atau kuliner khas (untuk kuliner, tebak **kota
  asalnya**). Semua pemain menaruh **pin** di peta Indonesia bersamaan (bawaan 30 detik), lalu tekan **Kunci**. Pin yang belum
  dikunci saat waktu habis tetap dihitung.
- **Poin** = 5.000 × e^(−jarak ÷ 400 km): meleset 50 km ≈ 4.400, 400 km ≈ 1.840, 1.000 km ≈ 410. Tidak menaruh pin = 0.
- Setelah ronde: lokasi yang benar, pin semua pemain, dan jaraknya. Bawaan 8 ronde; poin terbanyak menang (seri: total jarak
  terkecil).
- Tingkat **Mudah** = ibu kota provinsi dan tempat sangat terkenal; **Sedang** menambah kota besar dan tempat terkenal lain;
  **Sulit** = semua (±250 titik). Peta bisa diperbesar (roda mouse / cubit / tombol +−) dan digeser.
"""
    format_aksi = """`{"titik": [lintang, bujur]}` (desimal, dibulatkan 0,01°, harus di dalam kotak peta 94–141,5 BT, 11,5 LS–6,5 LU)
atau `{"titik": null}` (tidak menjawab)."""

    # ------------------------------------------------------------ mulai
    def _kumpulan(self, cfg) -> list[dict[str, Any]]:
        boleh = TINGKAT[: TINGKAT.index(cfg["tingkat"]) + 1]
        semua = [x for x in bank_titik() if cfg["mode"] == "campur" or x["jenis"] == cfg["mode"]]
        kum = [x for x in semua if x["tingkat"] in boleh]
        if len(kum) < cfg["ronde"]:                       # kurang soal: ambil dari tingkat berikutnya
            kum = semua
        return kum

    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n}
        kum = self._kumpulan(cfg)
        pilih = rng(s, "titik").sample(kum, min(cfg["ronde"], len(kum)))
        s.update(soal=[x["id"] for x in pilih], no=0, skor=[0] * n, total_km=[0.0] * n, hasil=None, riwayat=[], selesai=False)
        return s

    def _soal(self, s, i: int) -> dict[str, Any]:
        return bank_titik()[s["soal"][i]]

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        return [] if s["selesai"] else list(range(s["n"]))

    def _view(self, s, kunci: bool):
        v: dict[str, Any] = {"no": s["no"], "total": len(s["soal"]), "skor": list(s["skor"]),
                             "total_km": [round(x) for x in s["total_km"]], "hasil": dict(s["hasil"]) if s["hasil"] else None,
                             "riwayat": [dict(r) for r in s["riwayat"]], "selesai": s["selesai"], "kunci_giliran": f"tt{s['no']}",
                             "kotak": {"bujur": list(BUJUR), "lintang": list(LINTANG)}}
        if not s["selesai"]:
            x = self._soal(s, s["no"])
            v["soal"] = {"nama": x["nama"], "jenis": x["jenis"], "jenis_teks": JENIS[x["jenis"]], "ket": x["ket"]}
            if kunci:
                v["kunci"] = [x["lat"], x["lon"]]
        return v

    def public(self, s):
        return self._view(s, False)

    def full_view(self, s):
        return self._view(s, True)

    def observe(self, s, p):
        return {**self._view(s, False), "saya": p, "nama_saya": s["names"][p]}

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Permainan sudah selesai.")
        if not isinstance(a, dict) or "titik" not in a:
            raise ActionError('Kirim {"titik": [lintang, bujur]} atau {"titik": null}.')
        t = a["titik"]
        if t is None:
            return {"titik": None}
        if not isinstance(t, (list, tuple)) or len(t) != 2:
            raise ActionError("titik harus [lintang, bujur].")
        try:
            lat, lon = float(t[0]), float(t[1])
        except (TypeError, ValueError):
            raise ActionError("titik harus berisi dua angka.") from None
        if not (math.isfinite(lat) and math.isfinite(lon)):
            raise ActionError("titik harus berisi dua angka.")
        if not (LINTANG[0] <= lat <= LINTANG[1] and BUJUR[0] <= lon <= BUJUR[1]):
            raise ActionError("Pin harus di dalam peta Indonesia.")
        return {"titik": [round(lat, 2), round(lon, 2)]}

    def default(self, s, p):
        return {"titik": None}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        if s["selesai"]:
            return ev
        n, nm = s["n"], s["names"]
        x = self._soal(s, s["no"])
        benar = (x["lat"], x["lon"])
        jawab: list[list[float] | None] = [None] * n
        jarak: list[float | None] = [None] * n
        poin = [0] * n
        for p in range(n):
            try:
                a = self.validate(s, p, actions.get(p))
            except ActionError:
                a = self.default(s, p)
            if a["titik"] is not None:
                jawab[p] = a["titik"]
                d = jarak_km((a["titik"][0], a["titik"][1]), benar)
                jarak[p] = round(d, 1)
                poin[p] = poin_jarak(d)
                s["total_km"][p] += d
            else:
                s["total_km"][p] += 3000.0                 # tidak menjawab: dihitung meleset jauh untuk pemecah seri
            s["skor"][p] += poin[p]
        hasil = {"no": s["no"], "nama": x["nama"], "jenis": x["jenis"], "lokasi": [x["lat"], x["lon"]], "asal": x.get("asal"),
                 "jawaban": jawab, "jarak": jarak, "poin": poin}
        s["hasil"] = hasil
        s["riwayat"].append({"no": s["no"], "nama": x["nama"], "poin": poin})
        terdekat = min((p for p in range(n) if jarak[p] is not None), key=lambda p: (jarak[p], p), default=None)
        ev.append({"jenis": "tt_hasil", "no": s["no"] + 1, "nama": x["nama"], "asal": x.get("asal"),
                   "terdekat": nm[terdekat] if terdekat is not None else None,
                   "jarak": jarak[terdekat] if terdekat is not None else None})
        s["no"] += 1
        if s["no"] >= len(s["soal"]):
            s["selesai"] = True
            ev.append({"jenis": "tt_akhir"})
        else:
            nx = self._soal(s, s["no"])
            ev.append({"jenis": "tt_ronde", "no": s["no"] + 1, "petunjuk": nx["nama"], "jenis_tempat": nx["jenis"]})
        return ev

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(x) for x in s["skor"]]

    def tiebreak(self, s):
        return [-float(x) for x in s["total_km"]]
