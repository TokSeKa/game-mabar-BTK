"""Sehati (gaya The Mind): game kerja sama tanpa bicara. Taruh kartu 1–100 dari semua tangan dalam urutan naik, tanpa
memberi tahu angkamu. Real-time: tombol Taruh selalu menaruh kartu terkecilmu; urutan ditentukan siapa yang lebih dulu sampai
di server (mode mandiri). Salah urutan = nyawa −1. Selesaikan level target bersama-sama.
"""

from __future__ import annotations

from typing import Any

from .base import ActionError, Game, rng

TARGET = {2: 12, 3: 10, 4: 8}
BONUS_BINTANG = (2, 5, 8)
BONUS_NYAWA = (3, 6, 9)
MAKS_NYAWA, MAKS_BINTANG = 5, 3


class Sehati(Game):
    id = "sehati"
    nama = "Sehati"
    ringkas = "Kerja sama tanpa bicara: taruh kartu 1–100 dari semua tangan dalam urutan naik, hanya dengan rasa. Gaya The Mind, 2–4 orang."
    kategori = "simultan"
    mandiri = True
    sembunyi_timer = True
    koop = True
    min_pemain = 2
    max_pemain = 4
    bot = False
    timer = 300
    label_skor = "Level"
    hint_aksi = '{"siap": true}, {"taruh": true}, {"fokus": true}, {"bintang": true} / {"bintang": false}'
    aturan = """
- **Kerja sama**: semua menang atau kalah bersama. **Jangan bicara soal angka** (di Discord juga!). Isyarat, tunggu, rasakan.
- Kartu **1–100**. Di level *n* tiap pemain memegang *n* kartu. Target: 2 pemain level 12, 3 pemain level 10, 4 pemain level 8.
- Tekan **TARUH** untuk menaruh kartu **terkecilmu** ke meja. Semua kartu harus keluar dalam urutan naik, dari siapa pun.
  Tidak ada giliran: siapa yang lebih dulu menekan, dialah yang menaruh.
- **Salah urutan** (masih ada kartu lebih kecil di tangan orang lain): nyawa −1, dan semua kartu yang lebih kecil itu dibuang
  terbuka. Nyawa habis = kalah.
- **Bintang ⭐**: siapa saja boleh mengusulkan; kalau semua pemain yang masih memegang kartu setuju, tiap orang membuang kartu
  terkecilnya secara terbuka. Usulan batal kalau ada yang menolak atau menaruh kartu.
- **Fokus ✋**: menghentikan permainan sampai semua menekan Siap. Awal tiap level juga wajib Siap.
- Nyawa awal = jumlah pemain, bintang awal 1. Bonus: ⭐ setelah level 2, 5, 8; ❤️ setelah level 3, 6, 9 (maksimal 5 ❤️ dan 3 ⭐).
- Tidak ada waktu yang terlihat. Pengaman: kalau seseorang diam 5 menit, kartu terkecilnya ditaruh otomatis.
"""
    format_aksi = """- Fase `siap` (awal level) dan `jeda` (fokus): `{"siap": true}`.
- Fase `main`: `{"taruh": true}` (kartu terkecilmu), `{"fokus": true}`, `{"bintang": true}` (usul/setuju), `{"bintang": false}` (tolak)."""

    # ------------------------------------------------------------ mulai
    def init(self, cfg, names, seed):
        n = len(names)
        s: dict[str, Any] = {"seed": seed, "cfg": dict(cfg), "names": list(names), "n": n, "level": 0,
                             "target": TARGET.get(n, 8), "nyawa": n, "bintang": 1, "riwayat": [], "selesai": False,
                             "menang": None, "level_selesai": 0}
        self._level_baru(s, [])
        return s

    def _level_baru(self, s, ev):
        s["level"] += 1
        n, lv = s["n"], s["level"]
        kartu = rng(s, "level", lv).sample(range(1, 101), n * lv)
        s["tangan"] = [sorted(kartu[i * lv:(i + 1) * lv]) for i in range(n)]
        s.update(meja=None, ditaruh=[], dibuang=[], fase="siap", siap=[], usul=[], salah=0)
        ev.append({"jenis": "sh_mulai_level", "level": lv})

    # ------------------------------------------------------------ tampilan
    def pending(self, s):
        if s["selesai"]:
            return []
        if s["fase"] in ("siap", "jeda"):
            return [p for p in range(s["n"]) if p not in s["siap"]]
        return [p for p in range(s["n"]) if s["tangan"][p]]

    def _view(self, s):
        return {"level": s["level"], "target": s["target"], "nyawa": s["nyawa"], "bintang": s["bintang"], "fase": s["fase"],
                "meja": s["meja"], "ditaruh": [dict(x) for x in s["ditaruh"][-12:]], "dibuang": [dict(x) for x in s["dibuang"]],
                "jumlah_kartu": [len(t) for t in s["tangan"]], "siap": list(s["siap"]), "usul": list(s["usul"]),
                "riwayat": [dict(r) for r in s["riwayat"][-6:]], "menang": s["menang"], "selesai": s["selesai"],
                "kunci_giliran": f"{s['level']}:{s['fase']}"}

    def public(self, s):
        v = self._view(s)
        if s["selesai"]:
            v["semua_tangan"] = [list(t) for t in s["tangan"]]
        return v

    def full_view(self, s):
        return {**self._view(s), "semua_tangan": [list(t) for t in s["tangan"]]}

    def observe(self, s, p):
        return {**self.public(s), "saya": p, "nama_saya": s["names"][p], "tangan": list(s["tangan"][p])}

    # ------------------------------------------------------------ aksi
    def validate(self, s, p, a):
        if p not in self.pending(s):
            raise ActionError("Tunggu dulu.")
        if not isinstance(a, dict):
            raise ActionError("Aksi harus berupa dict.")
        if s["fase"] in ("siap", "jeda"):
            if a.get("siap") is not True:
                raise ActionError('Kirim {"siap": true}.')
            return {"siap": True}
        if a.get("taruh") is True:
            return {"taruh": True}
        if a.get("fokus") is True:
            return {"fokus": True}
        if a.get("bintang") is True:
            if s["bintang"] <= 0:
                raise ActionError("Bintang habis.")
            if p in s["usul"]:
                raise ActionError("Kamu sudah setuju; tunggu yang lain.")
            return {"bintang": True}
        if a.get("bintang") is False:
            if not s["usul"]:
                raise ActionError("Tidak ada usulan bintang.")
            return {"bintang": False}
        raise ActionError('Kirim {"taruh": true}, {"fokus": true}, atau {"bintang": true/false}.')

    def default(self, s, p):
        return {"siap": True} if s["fase"] in ("siap", "jeda") else {"taruh": True}

    def apply(self, s, actions):
        ev: list[dict[str, Any]] = []
        for p, a in sorted(actions.items()):
            if s["selesai"] or p not in self.pending(s):
                continue
            try:
                a = self.validate(s, p, a)
            except ActionError:
                a = self.default(s, p)
            self._satu(s, p, a, ev)
        return ev

    def _satu(self, s, p, a, ev):
        nm, n = s["names"], s["n"]
        if "siap" in a:
            s["siap"].append(p)
            if len(s["siap"]) >= n:
                s["fase"], s["siap"] = "main", []
                ev.append({"jenis": "sh_main", "level": s["level"]})
            return
        if "fokus" in a:
            s["fase"], s["siap"], s["usul"] = "jeda", [], []
            ev.append({"jenis": "sh_fokus", "p": nm[p]})
            return
        if "bintang" in a:
            if not a["bintang"]:
                s["usul"] = []
                ev.append({"jenis": "sh_tolak", "p": nm[p]})
                return
            s["usul"].append(p)
            punya = [q for q in range(n) if s["tangan"][q]]
            ev.append({"jenis": "sh_usul", "p": nm[p], "setuju": len(s["usul"]), "perlu": len(punya)})
            if all(q in s["usul"] for q in punya):
                buang = []
                for q in punya:
                    c = s["tangan"][q].pop(0)
                    buang.append({"p": q, "kartu": c, "sebab": "bintang"})
                s["dibuang"] += buang
                s["bintang"] -= 1
                s["usul"] = []
                ev.append({"jenis": "sh_bintang", "dibuang": [{"p": nm[x["p"]], "kartu": x["kartu"]} for x in buang]})
                self._cek_level(s, ev)
            return
        # taruh
        c = s["tangan"][p].pop(0)
        s["usul"] = []
        lebih_kecil = sorted(((x, q) for q in range(n) for x in s["tangan"][q] if x < c))
        s["meja"] = c
        s["ditaruh"].append({"p": p, "kartu": c, "salah": bool(lebih_kecil)})
        if lebih_kecil:
            buang = [{"p": q, "kartu": x, "sebab": "salah"} for x, q in lebih_kecil]
            for x, q in lebih_kecil:
                s["tangan"][q].remove(x)
            s["dibuang"] += buang
            s["nyawa"] -= 1
            s["salah"] += 1
            ev.append({"jenis": "sh_salah", "p": nm[p], "kartu": c,
                       "dibuang": [{"p": nm[q], "kartu": x} for x, q in lebih_kecil], "nyawa": s["nyawa"]})
            if s["nyawa"] <= 0:
                return self._akhir(s, False, ev)
        else:
            ev.append({"jenis": "sh_taruh", "p": nm[p], "kartu": c})
        self._cek_level(s, ev)

    def _cek_level(self, s, ev):
        if any(s["tangan"]):
            return
        lv = s["level"]
        bonus = None
        if lv in BONUS_BINTANG and s["bintang"] < MAKS_BINTANG:
            s["bintang"] += 1
            bonus = "bintang"
        if lv in BONUS_NYAWA and s["nyawa"] < MAKS_NYAWA:
            s["nyawa"] += 1
            bonus = "nyawa"
        s["level_selesai"] = lv
        s["riwayat"].append({"level": lv, "salah": s["salah"], "bonus": bonus})
        ev.append({"jenis": "sh_level", "level": lv, "bonus": bonus})
        if lv >= s["target"]:
            return self._akhir(s, True, ev)
        self._level_baru(s, ev)

    def _akhir(self, s, menang, ev):
        s["selesai"], s["menang"], s["fase"] = True, menang, "selesai"
        ev.append({"jenis": "sh_akhir", "menang": menang, "level": s["level_selesai"]})

    def over(self, s):
        return s["selesai"]

    def scores(self, s):
        return [float(s["level_selesai"])] * s["n"]

    def menang_tim(self, s):
        return bool(s["menang"])

    def skor_tim(self, s):
        return float(s["level_selesai"])
